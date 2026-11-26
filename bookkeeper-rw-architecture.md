# Apache BookKeeper 读写架构流程图

> 配色说明：全图统一使用一套低饱和的协调色板——
> 蓝色系=客户端/控制面，青灰=存储节点，琥珀=写路径（durability 关键），
> 绿色系=读/存储路径，暖红仅用于故障，灰色=物理磁盘。同类元素同色，避免杂色干扰阅读。

## 一、整体读写流程

```mermaid
flowchart TB
    APP["应用层<br/>Pulsar Broker / Pravega"]

    subgraph CLIENT["BookKeeper 客户端（每个 Ledger 单写者）"]
        direction TB
        W["写入：自己定序<br/>分配单调递增 entry ID"]
        LAC["LAC (Last Add Confirmed)<br/>已被 Qa 个副本确认的最后位置"]
        R["读取：最多读到 LAC<br/>追尾读用 long-poll 等新数据"]
    end

    META["元数据存储<br/>ZooKeeper / etcd / Oxia<br/>ensemble · Qw · Qa · 状态 · 封存位置"]

    subgraph ENS["Ensemble（存该 Ledger 的一组 Bookie · round-robin 条带化）"]
        direction LR
        B1["Bookie 1"]
        B2["Bookie 2"]
        B3["Bookie 3 ···"]
    end

    APP -->|"append / read entry"| CLIENT
    CLIENT <-->|"查 / 更新 Ledger 元数据"| META
    W -->|"① 并发写 Qw 个副本（条带化）"| ENS
    ENS -->|"② 收到 Qa 个 ack 即返回（不等最慢的）"| W
    W -.->|"③ 更新 LAC 并捎带传播"| LAC
    R -->|"④ 读请求（受 LAC 边界约束）"| ENS
    ENS -->|"返回 entry"| R

    classDef app fill:#dbeafe,stroke:#3b6fb0,stroke-width:1px,color:#1e3a5f;
    classDef client fill:#eef4fb,stroke:#5a84b8,stroke-width:1px,color:#1e3a5f;
    classDef meta fill:#e7edf3,stroke:#6b7f99,stroke-width:1px,color:#2b3a4a;
    classDef bk fill:#dfeef0,stroke:#4f8a90,stroke-width:1px,color:#1f4a4e;
    class APP app;
    class W,R,LAC client;
    class META meta;
    class B1,B2,B3 bk;
    style CLIENT fill:#f6f9fc,stroke:#5a84b8,color:#1e3a5f;
    style ENS fill:#eef6f7,stroke:#4f8a90,color:#1f4a4e;
```

## 二、单台 Bookie 内部：写路径与读路径物理隔离

```mermaid
flowchart TB
    IN["客户端写入的 entry"]

    subgraph BK["单台 Bookie 内部"]
        direction TB

        subgraph WRITE["写路径 · 决定写延迟"]
            direction TB
            J["Journal (WAL)<br/>顺序追加 + fsync<br/>保证 durability"]
            WC["Write Cache / memtable<br/>内存 · 多 Ledger 共用"]
        end

        subgraph STORE["存储 / 读路径 · 决定容量与读"]
            direction TB
            EL["Entry Log<br/>多 Ledger 的 entry 聚合后顺序落盘"]
            IDX["Index (DbLedgerStorage / RocksDB)<br/>(ledgerId, entryId) → 物理位置"]
            RC["Read Cache"]
        end
    end

    DISK1[("专用快盘 NVMe/SSD<br/>只承担 Journal 顺序写")]
    DISK2[("数据盘<br/>Entry Log + Index 的读")]

    ACK["写入 ack 返回客户端"]
    OUT["读请求返回 entry"]
    READREQ["读请求"]

    IN -->|"1 先写 Journal"| J
    J -->|"fsync 完成即 ack"| ACK
    IN -->|"2 同时进写缓存"| WC
    WC -.->|"3 后台批量刷盘"| EL
    WC -.->|"建立索引"| IDX
    J --> DISK1
    EL --> DISK2
    IDX --> DISK2

    READREQ -->|"① 查索引定位"| IDX
    IDX -->|"② 命中位置"| EL
    EL -->|"③ 读数据"| RC
    RC --> OUT

    classDef neutral fill:#eef4fb,stroke:#5a84b8,stroke-width:1px,color:#1e3a5f;
    classDef wr fill:#fdeccd,stroke:#c88a2e,stroke-width:1px,color:#7a4e12;
    classDef st fill:#dfeadf,stroke:#5a9067,stroke-width:1px,color:#2b4d35;
    classDef disk fill:#e7eaee,stroke:#6b7f99,stroke-width:1px,color:#2b3a4a;
    class IN,ACK,OUT,READREQ neutral;
    class J,WC wr;
    class EL,IDX,RC st;
    class DISK1,DISK2 disk;
    style WRITE fill:#fef7ea,stroke:#c88a2e,color:#7a4e12;
    style STORE fill:#eef5ef,stroke:#5a9067,color:#2b4d35;
    style BK fill:#fafbfc,stroke:#9aa7b5,color:#2b3a4a;
```

## 三、关键故障处理机制

```mermaid
flowchart LR
    F1["写者崩溃"] -->|"Fencing 围栏"| M1["bookie 拒绝原写者写入<br/>读各副本 LAC 定准最后 entry<br/>封存 Ledger 为 closed"]
    F2["写入途中<br/>某 Bookie 挂掉"] -->|"Ensemble Change"| M2["换新 Bookie<br/>元数据记'从第 N 条起换 ensemble'<br/>写入不中断"]
    F3["Bookie 永久下线<br/>副本数不足"] -->|"AutoRecovery"| M3["Auditor 检测 under-replicated<br/>Replication Worker<br/>重新补齐副本到 Qw"]

    classDef fail fill:#f8dcdc,stroke:#b5565a,stroke-width:1px,color:#6e2429;
    classDef fix fill:#dfeadf,stroke:#5a9067,stroke-width:1px,color:#2b4d35;
    class F1,F2,F3 fail;
    class M1,M2,M3 fix;
```

## 核心要点

- **一致性靠单写者 + 仅追加**：每个 Ledger 只有一个写者，自己给 entry 定序，不必为每条写做分布式共识。
- **低写延迟靠 Qa < Qw 提前确认**：并发写 `Qw` 个副本，收到 `Qa` 个 ack 就返回，不等最慢的（约束 `E ≥ Qw ≥ Qa`）。
- **读写互不干扰靠 Journal / Entry Log 物理分盘**：Journal 盘只做顺序写（扛 durability 和写延迟），Entry Log + Index 盘承担读，追尾读/补读不抢写 I/O。
- **可读边界靠 LAC**：读者只能读到 `LAC`（已被 `Qa` 个副本确认的位置），永不读到可能在故障中丢失的数据。
