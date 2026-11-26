# Pangu 架构深度分析

> 本文基于阿里巴巴 FAST '23 论文 *More Than Capacity: Performance-oriented Evolution of Pangu in Alibaba*（李强等，Alibaba Group / 厦门大学）为主干，结合本仓库 `papers/pangu/` 下的配套论文，系统梳理 Pangu 分布式存储系统的整体架构、关键设计与演进脉络。
>
> 主来源文件：
> - [More_Than_Capacity...pdf](01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf)（英文原文）
> - [中文翻译 docx](01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.docx)

---

## 0. 一句话总览

Pangu 是阿里巴巴/阿里云自 2009 年起自研并运营至今的统一分布式存储平台，承载 EBS、OSS、NAS、PolarDB、MaxCompute 等几乎所有核心云存储服务，规模达 EB 级、管理万亿级文件。它的技术主线是：**从"以容量为中心"演进到"以性能为中心"，并通过文件系统重构、用户态存储操作系统（USSOS）以及对网络/内存/CPU 三大瓶颈的系统性突破，把 I/O 延迟压到 100µs 级别**。

---

## 1. 演进脉络：两代、三阶段

Pangu 的发展可以切成「一代 + 一代两阶段」共三个关键时期，每一次跃迁都由**硬件技术变革**和**业务模式转变**共同驱动。

| 时期 | 时间 | 硬件基线 | 核心目标 | 代表设计 |
|---|---|---|---|---|
| **Pangu 1.0** | 2009–2015 | 商用 CPU + HDD（ms 级）+ Gbps 网络 | 以**容量**为中心，提供海量空间 | 基于 Ext4 的内核态分布式文件系统 + 内核态 TCP；多种文件类型（TempFile/LogFile/随机访问文件） |
| **Pangu 2.0 阶段一** | 2015 起 | SSD + RDMA（25 Gbps） | 拥抱新硬件，达到 **100µs 级 I/O 延迟**、ms 级 P999 | 统一追加式持久层 FlatLogFile；用户态存储操作系统 USSOS；SLA 保障机制 |
| **Pangu 2.0 阶段二** | 2018 起 | 自研 Taishan 服务器（96 TB SSD）+ RDMA（100 Gbps） | 从**容量导向**转为**性能导向**，吃满硬件红利 | 突破网络/内存/CPU 瓶颈：EC+压缩降流量放大、RDCA、CPU 卸载 |

驱动力说明：
- **1.0 → 2.0 的技术动因**：SSD 在顺序操作上吞吐/IOPS 很高，但 1.0 的随机访问文件类型在 SSD 上表现差；内核态软件栈因数据拷贝和频繁中断跟不上 SSD/RDMA 的高 IOPS、低延迟；数据中心从"以服务器为中心"转向"资源解耦（disaggregated）"架构，给低延迟带来新挑战。
- **阶段一 → 阶段二的业务动因**：2018 年起企业大量上云，对存储性能和延迟提出严苛要求，2020 年疫情后进一步加速。继续用传统服务器 + Clos 拓扑（如 FatTree）扩容不经济（TCO 高、碳排放高），因此转向自研高密度存储服务器并升级网络带宽。

**最终成效**：阶段二把网络从 2×25 Gbps 升到 2×100 Gbps 并打通三大瓶颈后，单台 Taishan 存储服务器的归一化有效吞吐量提升 **6.1 倍**。

```mermaid
flowchart LR
    P1["Pangu 1.0<br/>2009–2015<br/>HDD + Gbps TCP<br/>容量导向 · ms 级延迟"]
    P2A["Pangu 2.0 阶段一<br/>2015 起<br/>SSD + RDMA 25G<br/>100µs 延迟 · ms P999"]
    P2B["Pangu 2.0 阶段二<br/>2018 起<br/>Taishan + RDMA 100G<br/>性能导向 · 单机吞吐 6.1×"]
    P1 -->|"SSD/RDMA 兴起<br/>内核栈跟不上<br/>数据中心资源解耦"| P2A
    P2A -->|"企业上云<br/>性能/延迟要求严苛<br/>疫情后加速"| P2B
    classDef v1 fill:#eceff1,stroke:#607d8b;
    classDef v2 fill:#e3f2fd,stroke:#1976d2;
    class P1 v1;
    class P2A,P2B v2;
```

---

## 2. 整体架构：三层结构

Pangu 由三大部分组成（论文 Figure 1）：**Pangu Core（核心层）、Pangu Service（服务层）、Pangu Monitoring System（监控层）**，三者之间通过高速网络互联。

```mermaid
graph TB
    subgraph SVC["Pangu Service（服务层）"]
        EBS[EBS] & OSS[OSS] & NAS[NAS] & PolarDB[PolarDB] & MaxC[MaxCompute]
        Fisc["Fisc（云原生文件系统）"]
    end

    subgraph CORE["Pangu Core（核心层）—— 统一追加式持久语义"]
        direction TB
        Client["Client（重型客户端 / SDK）<br/>副本与EC协议·SLA保障·一致性·重试探测"]
        subgraph MASTERS["Masters（分布式元数据，Raft 一致性）"]
            NS["Namespace Service<br/>目录树 / 文件 / 命名空间"]
            SM["Stream Meta Service<br/>文件→Chunk 映射（Chunk 位置）"]
        end
        subgraph CS["Chunkservers（存储节点）"]
            USSFS["USSFS 用户态存储文件系统<br/>（如 SMRSTORE for HM-SMR）"]
            Chunks["Chunks（自包含布局）"]
        end
    end

    subgraph MON["Pangu Monitoring System"]
        Perseus["Perseus（Fail-Slow 检测）<br/>细粒度监控 + AI 根因分析"]
    end

    SVC --> Client
    Client <-->|元数据| MASTERS
    Client <-->|数据| CS
    USSFS --- Chunks
    MON -.监控.-> CORE
    MON -.监控.-> SVC
```

### 2.1 Pangu Core 的三个角色

**Client（客户端）—— 重型（heavyweight）**
- 向上层云服务提供 SDK，接收文件请求，分别与 Masters（元数据）和 Chunkservers（数据）通信。
- 承担关键职责：**副本管理、EC 协议、SLA 保障、数据一致性管理**。从 Master 拿到 chunk 信息后，由 client 负责对应的复制/EC 协议。
- 内置**重试机制**（如 §3.3 的 backup read）应对网络抖动/丢包；内置**探测机制**周期性从 Master 获取 chunkserver 最新状态并评估其服务质量。
- 与 Facebook Tectonic 的客户端类似，能根据不同服务（EBS/OSS 等）选择合适的读写参数。设计思路上同属 Tectonic / Colossus 这一类"胖客户端"分布式文件系统。

**Masters（元数据服务）—— 分布式、Raft 一致性**
- 用基于 Raft 的协议维护元数据一致性。
- 为了水平扩展（支撑数百亿~万亿文件），把单体元数据服务**拆成两个独立服务**：
  - **Namespace Service**：目录树、文件、命名空间信息。
  - **Stream Meta Service**：文件→Chunk 的映射（即 chunk 位置）。**Stream 是一组 chunk 的抽象，同一 stream 内的 chunk 属于同一个文件。**
- 两个服务都先**按目录树分区**（保证元数据局部性），再用**哈希进一步分区**（保证负载均衡）。并行化处理借鉴了 InfiniFS。

**Chunkservers（存储节点）**
- 以 chunk 为单位存储数据，配备定制的**用户态存储文件系统 USSFS**，为不同硬件提供高性能、追加式存储引擎（例如面向 HM-SMR 叠瓦盘的 SMRSTORE）。
- **副本/EC 的演进**：阶段一每个文件先存 3 副本，再由 GCWorker 做垃圾回收并转为 EC 存储；阶段二在 EBS 等关键业务中逐步用 EC 替换 3 副本，以降低流量放大。

### 2.2 Pangu Service 与 Monitoring

- **Service 层**：在 Core 之上提供传统云存储（EBS/OSS/NAS）和基于云原生文件系统 **Fisc** 的云原生存储服务。
- **Monitoring 层**：以 **Perseus** 为代表，提供实时监控与 AI 辅助根因分析，服务于 Core 和 Service 两层。

### 2.3 Pangu 2.0 的设计目标

1. **低延迟**：在计算-存储解耦架构下达到平均 100µs 级 I/O 延迟；即便在网络抖动、服务器故障等动态环境下仍保证 ms 级 P999 SLA。
2. **高吞吐**：存储服务器有效吞吐接近其硬件容量上限。
3. **统一高性能**：对其上所有服务（在线搜索、流式分析、EBS、OSS、数据库等）提供统一的高性能支持。

---

## 3. 阶段一：拥抱 SSD 与 RDMA

这一阶段的三条主线：**文件系统关键组件重构（§3.1）**、**用户态存储操作系统 USSOS（§3.2）**、**动态环境下的 SLA 保障（§3.3）**。

### 3.1 统一追加式文件系统

#### 3.1.1 统一持久层 FlatLogFile

**问题**：早期持久层为不同服务提供不同接口（如低延迟 NAS 用 LogFile、高吞吐 MaxCompute 用 TempFile），导致每新增一种服务就要设计一套新接口——复杂、费人力、易出错。

**方案**：借鉴计算机网络的分层思想，引入统一文件类型 **FlatLogFile**（论文 Figure 2）：
- **追加式（append-only）语义**；上层服务（如 OSS）可自行叠加类 KV 映射来更新数据、叠加 GC 机制来压缩历史数据。
- 为存储服务提供简洁、统一的数据操作接口；Pangu 开发者只需确保 FlatLogFile 上的操作（尤其是写）在存储介质上高效可靠执行。
- **收益**：上层服务的升级/变更对 Pangu 开发者透明，极大简化开发与管理。
- **为何契合 SSD**：SSD 因存储单元和闪存事务层特性，在顺序操作上吞吐/IOPS 高；FlatLogFile 把操作对齐为顺序写，充分发挥 SSD。

#### 3.1.2 重型客户端

见 §2.1。要点：客户端承担副本/EC 协议、重试、探测、按服务选参，是 SLA 和一致性的关键执行者。

#### 3.1.3 自包含 Chunk 布局（self-contained chunk layout）

**问题**：传统文件系统（如 Ext4）按 block 存文件，文件和元数据分两次 SSD 写入——既增加写延迟，又缩短 SSD 寿命。

**方案**：文件以 chunk 形式（基于 FlatLogFile 的追加语义）存在 chunkserver 上，**每个 chunk 自带自己的元数据**（Figure 3）：

```mermaid
flowchart TB
    subgraph Chunk["Chunk（一次写入落盘）"]
        direction LR
        SU1["Sector Unit 1<br/>Data · Padding · Footer"]
        SU2["Sector Unit 2<br/>Data · Padding · Footer"]
        DOTS["……"]
        SUN["Sector Unit N<br/>Data · Padding · Footer"]
        SU1 --- SU2 --- DOTS --- SUN
    end
    Footer["Footer（自带元数据）<br/>Chunk ID · Length · CRC · …"]
    SUN -.每个 Sector Unit 的 Footer.-> Footer
    classDef data fill:#e8f5e9,stroke:#43a047;
    classDef meta fill:#fff3e0,stroke:#fb8c00;
    class SU1,SU2,SUN data;
    class Footer meta;
```

- **一次写入**即可把数据 + 元数据落盘（而非两次），显著降低写延迟、延长介质寿命。
- **自愈能力**：client 连续写入自包含 chunk 时，chunkserver 在内存里保留一份这些 chunk 的元数据，并周期性 checkpoint 到介质。发生故障导致写未完成时，chunkserver 从 checkpoint 加载元数据与 chunk 内元数据比对，若有差异则用 chunk 的 CRC 校验恢复到最新正确状态。

#### 3.1.4 元数据操作优化

一组围绕"降低元数据访问延迟 / 减少请求次数"的技术：

- **并行元数据处理**：Namespace 与 Stream 服务都并行化（借鉴 InfiniFS）；用哈希把高内聚元数据映射到不同元数据服务器；用支持**可预测目录 ID** 的新数据结构，让客户端能高效并行解析路径。
- **可变长大 Chunk**：选用大 chunk（减少元数据数量、减少频繁取 chunk 的 I/O 延迟、延长 SSD 寿命），但为避免碎片化，采用**可变长度**（1 MB ~ 2 GB）。例如 EBS 的 chunk 大小 P95 为 64 MB、P99 为 286.4 MB。既降碎片概率，又兼容 Pangu 1.0。
- **客户端缓存 chunk 信息**：每个 client 维护本地元数据缓存池（LRU）。缓存未命中、或命中但 chunkserver 通知其缓存已过期（如副本迁移）时，才向 Master 发新请求。
- **请求批处理（batching）**：client 把短时间内多个 chunk 信息请求聚合成一批发给 Master；Master 并行处理、聚合结果回传，client 再拆分分发给各应用。
- **推测性预取（speculative prefetching）**：贪心+概率式预取。读请求时 Master 额外返回相关及其它 chunk 的元数据；写请求时返回比请求更多的可用 chunk，使 client 遇到写异常时无需再请求即可切换 chunk。
- **数据捎带（data piggybacking）省 1 个 RTT**：借鉴 QUIC/HTTP3，client 从 Master 拿到 chunk 地址后，把"chunk 创建请求 + 待写数据"合并成一个请求发给 chunkserver，省掉一个 RTT 的写延迟。

### 3.2 Chunkserver 用户态存储操作系统（USSOS）

**动机**：高速网络 + 新介质下，把数据操作放在内核态低效——频繁系统中断耗 CPU，且用户态/内核态间有不必要的数据拷贝。因此采用 **kernel-bypass**，为 chunkserver 开发统一的用户态存储软件平台 USSOS（基于 RDMA + DPDK + SPDK）。

#### 3.2.1 用户态内存管理 + 零拷贝

- **Run-to-completion 线程模型**：传统流水线模型把请求拆成多阶段、每阶段一个线程；USSOS 让请求**从头到尾在一个线程上跑完**，消除上下文切换、线程间通信与同步开销。
- **大页共享内存实现零拷贝**：线程申请 huge-page 内存作为**网络栈与存储栈的共享内存**。网络侧用 RDMA 把数据收进这块共享大页；发送该内存的元数据（地址、大小）后，数据经 SPDK 直接从大页写入存储介质——**网络↔存储全程零拷贝**。不同角色（如 chunkserver 与 GCWorker）之间也借此零拷贝。

#### 3.2.2 用户态调度机制

针对生产中的调度性能毛刺，三项关键设计：

- **防止一个任务阻塞后续任务**：每个 chunkserver 工作线程数固定，请求按文件哈希分配到线程，同线程内 FIFO 执行。若某任务耗时过长（表查找/遍历/内存分配/监控统计等）会独占资源饿死后续请求。对策：重任务用**心跳机制**监控执行时间并告警，超时则移到后台线程、移出关键路径；系统开销类用 **TCMalloc 缓存**让高频操作在缓存内完成。
- **优先级调度保 QoS**：不同请求有不同 QoS 目标（用户请求高优、GC 请求低优）。为避免低优请求阻塞后到的高优请求，USSOS 建立**优先级队列**，任务按 QoS 目标入对应队列。
- **轮询 / 事件驱动切换（NAPI）**：默认事件驱动，收到 NIC 的 fd 事件通知后进入轮询模式；一段时间无 I/O 则切回事件驱动并通知 NIC。兼顾低中断开销与低 CPU 占用。

#### 3.2.3 追加式用户态存储文件系统 USSFS

针对 FlatLogFile + SSD 定制的紧凑高性能用户态文件系统：

- 提供基于 chunk 的语义（open/close/seal/format/read/append），**不走标准 POSIX**；支持追加式顺序写（契合 SSD）+ 已写数据的随机读。
- 充分利用自包含 chunk 布局，**不用 page cache 和 journal**即可大幅减少数据操作次数。
- **不建立 inode 与目录的层级关系**；所有文件操作记录到日志，挂载时回放日志重建元数据。
- 用**轮询模式**替代中断通知，榨干 SSD 性能。
- 考虑单 SSD 节点可达数十~数百 TB、chunk 通常 64 MB，**最小空间分配粒度设为 1 MB**，在空间管理元数据内存占用与 SSD 空间利用率间取平衡。

> 延伸：针对 HM-SMR 叠瓦盘的追加式引擎即 **SMRSTORE**（FAST '23），是 USSFS 面向特定硬件的一个具体实现。

### 3.3 高性能 SLA 保障（动态环境下的 ms 级 P999）

四大机制，分别应对不同故障/抖动场景：

**① Chasing（追赶）—— 应对异常抖动，降写尾延迟**
- 当 MaxCopy 个副本中有 MinCopy 个成功写入（要求 `2 × MinCopy > MaxCopy`），client 即向应用返回成功。
- 以 MaxCopy=3、MinCopy=2 为例（Figure 4）：T 时刻 CS1、CS2 成功、CS3 未完成，client 先返回成功，但把该 chunk 留在内存并等待经验阈值 t（ms 级）：
  - 若 CS3 在 T+t 前成功 → 释放内存中的 chunk；
  - 若未完成部分 < 阈值 k → 对 CS3 重试；
  - 若未完成部分 > k → 在 CS3 上 **seal** 该 chunk（不再追加），并通知 Master 从 CS1/CS2 复制数据到另一 chunk，最终保证 3 副本。
- **安全性论证**：在 [T, T+t] 内，仅当两个已写副本的 SSD 同时损坏且 client 内存副本也失败/集群断电才会丢数据；鉴于 SSD 年故障率（~1.5%）与服务器年停机率（<2%）相近，其丢数据概率≈三副本全写成功时的概率。**Pangu 部署 chasing 十余年未因它丢过数据。**

```mermaid
sequenceDiagram
    participant App as 应用
    participant C as Pangu Client
    participant CS1 as Chunkserver1
    participant CS2 as Chunkserver2
    participant CS3 as Chunkserver3
    participant M as Master
    App->>C: 写 [1,2,3]（MaxCopy=3, MinCopy=2）
    par 并行写 3 副本
        C->>CS1: 写
        C->>CS2: 写
        C->>CS3: 写
    end
    CS1-->>C: T 时刻成功
    CS2-->>C: T 时刻成功
    Note over C: 已达 MinCopy=2，chunk 留在内存
    C-->>App: 返回成功（提前确认）
    Note over C,CS3: 等待经验阈值 t（ms 级）
    alt T+t 前 CS3 成功
        CS3-->>C: 成功
        Note over C: 释放内存中的 chunk
    else 未完成部分 < k
        C->>CS3: 重试
    else 未完成部分 > k
        C->>CS3: seal 该 chunk（不再追加）
        C->>M: 通知补副本
        M->>CS1: 从 CS1/CS2 复制到新 chunk
        Note over M: 最终保证 3 副本
    end
```

**② Non-stop write（不停写）—— 应对 chunk 写失败**
- 写失败时 client **seal** 该 chunk、把已成功长度上报 Master，用**新 chunk 继续写**未完成数据。若已 seal 的 chunk 数据损坏，用其它副本在后台流量中补一份到新 chunk；若无可用副本，则重写该数据到新 chunk。

**③ Backup read（备份读）—— 降读延迟**
- 在收到首个读响应前，client 预先向其它 chunkserver 发额外读请求。两个关键参数：发送个数、等待时间。Pangu 根据不同盘型和 I/O 大小算延迟，**动态调整**发送 backup read 的时机，并限制数量以控负载。

**④ Blacklisting（黑名单）—— 隔离劣质/故障节点**
- **确定性黑名单**：判定不可服务（如 SSD 损坏）直接拉黑。
- **非确定性黑名单**：仍能服务但延迟超阈值，按延迟值以**递增概率**拉黑；延迟超全体中位数数倍则以概率 1 拉黑。
- **释放**：client 周期性（如每秒）发 I/O 探针；确定性黑名单返回成功即移出，非确定性按响应时间决定。
- **稳定性**：限制黑名单服务器总数保可用性；加/移设宽限期保稳定；**TCP 与 RDMA 链路各维护独立黑名单**（两链路故障节点可能不同），并在两条链路上各自探测。

### 3.4 阶段一实测效果

- **2018 双 11**：数据库访问峰值 55 万 TPS（比平日高至少一个数量级）下，访问延迟 **< 280µs**（Figure 5）。
- **OTS**：同样 SSD + 25 Gbps 网络下，从 1.0 升到 2.0 查询延迟降低近**一个数量级**（Figure 6），得益于读写低延迟和单线程处理能力提升。
- **在线 EBS**（写密集，读写≈1:10）：一个月内写长尾延迟 **< 1 ms**（Figure 7）。
- **在线搜索**（读密集）：一个月内读长尾延迟 **< 5 ms**（Figure 8）。

> 注：摘要中提到读密集型 P999 < 11 ms，正文 Figure 8 为 < 5 ms，口径/时段不同，以正文图为准。

---

## 4. 阶段二：面向性能的业务模式演进

### 4.1 自研存储服务器 Taishan（泰山）

继续用原服务器 + Clos 拓扑扩容不经济（机架、电力、冷却、人力、碳排放成本高），于是自研 **Taishan**：

- 2 × 24 核 Skylake CPU
- 12 × 8 TB 商用 SSD
- 128 GB DDR 内存
- 2 × 双端口 100 Gbps 网卡

**刻意不堆更大容量**：为维持高 **写 IOPS/GB** 以匹配性能导向业务。配合 SSD 厂商优化（缓存、通道），单台 Taishan 的 SSD 吞吐可达 **> 20 GB/s**。

有了高性能存储节点后，**网络、内存、CPU 依次成为新瓶颈**。阶段二就是围绕这三者逐一突破。

### 4.2 网络瓶颈（§4.1）

#### 4.2.1 带宽扩展：25 → 100 Gbps，并转向 lossy RDMA

- 硬件：高性能 NIC/RNIC、光模块（QSFP28 DAC/AOC）、单/多模光纤、高性能交换机。
- 软件栈先用**无损 RDMA（lossless）** + 大规模部署机制（如 pause frame 过多时关闭 NIC 端口、或短时从 RDMA 切 TCP，详见 *When Cloud Storage Meets RDMA*）。
- 但基于 pause frame 的流控有死锁、队头阻塞（HoL）等问题，故**升级到有损 RDMA（lossy，禁用 pause frame）**规避这些问题并提升性能。

#### 4.2.2 流量优化：降低流量放大比

**流量放大比 = 网络传输数据量 / 实际文件大小。** 以 EBS 写为例（Figure 9），一个文件完整生命周期：

```mermaid
flowchart LR
    BC["业务客户端"] -->|"(a) 发送 1x"| PC["Pangu 客户端"]
    PC -->|"(b1) 写 3 副本 3x"| CS["Chunkserver"]
    CS -->|"(c1) 读取 1x"| GC["GCWorker 做 GC"]
    GC -->|"(d1) EC(8,3) 写回 1.375x"| CS2["Chunkserver"]
    SUM["合计流量放大比<br/>1x + 3x + 1x + 1.375x ≈ 6.375x<br/>⇒ 100G 网络下 EBS 可用带宽 < 16 Gbps"]
    CS2 -.-> SUM
    classDef front fill:#e3f2fd,stroke:#1976d2;
    classDef back fill:#fff3e0,stroke:#fb8c00;
    classDef sum fill:#ffebee,stroke:#e53935;
    class BC,PC front;
    class CS,GC,CS2 back;
    class SUM sum;
```

6.375x 意味着 100 Gbps 网络下 EBS 最大数据访问带宽 < 16 Gbps。两项优化：

- **用 EC 替换 3 副本**：把 (b1) 的 3 副本改为 EC(4,2)，放大比从 6.375x → **4.875x**。
  - 挑战 1：小文件做 EC 需大量零填充、代价高 → 用**小写请求聚合** + **EC 与 3 副本动态切换**应对。
  - 挑战 2：EC 计算有延迟 → 用 **Intel ISA-L**，比 Jerasure 快 2.5~3 倍。
- **压缩 FlatLogFile**：FlatLogFile 高度冗余，Pangu client 与 GCWorker 写前用 **LZ4** 压缩，平均压缩率约 **50%**。使 (b2)(c2)(d2) 各减半，放大比从 4.875x → **2.9375x**。
- **前后台带宽动态分配**：动态调整后台流量（如 GC）可用带宽阈值。例如淘宝场景：白天到午夜调低阈值、让前端流量多用带宽；午夜后前端流量下降再调高。

### 4.3 内存瓶颈（§4.2）

**根因**：接收端主机上，网络进程（NIC 做 DMA）与应用进程（数据拷贝、复制、GC）**高度争抢内存带宽**。NIC 拿不到足够带宽 → PCIe 反压 → NIC 缓冲区被在途包填满 → 丢包 → 触发拥塞控制 → 整体性能下降（单机网络吞吐 ↓30%、延迟 ↑5~10%、IOPS ↓10%）。Google 也报告过同类问题。

三步破局：

- **① 加小容量 DRAM**（§4.2.1）：瓶颈是**带宽不是容量**，故加若干小容量（如 16 GB）DRAM 填满内存通道、提升单机可用内存带宽；并启用 NUMA 避免跨 socket 访问受 UPI 限制。
- **② 后台流量 TCP → RDMA**（§4.2.2）：25 Gbps 时后台走 TCP（因 25 Gbps 交换机 RDMA 只有一个硬件队列，为保前端 QoS）。升到 100 Gbps 后后台改走 RDMA——TCP 比 RDMA 至少多 4 次内存拷贝，切换后后台流量内存带宽占用降约 **75%**。并设计类 Linux tc 的**主机限速**控制后台注入速率以保前端 QoS。
- **③ 远程直接缓存访问 RDCA（Remote Direct Cache Access）**（§4.2.3）：**让发送端绕过接收端内存、直接访问其 cache（LLC）**。
  - 关键观察：数据离开 NIC 后在内存驻留时间极短（平均几百 µs）。假设平均 200µs，双端口 100 Gbps NIC 只需 ~5 MB 就能暂存离开 NIC 的数据。
  - 与 DCA/DDIO 相比，RDCA 解决了它们的 **leaky DMA**（新消息频繁触发 cache 驱逐）问题，用一小块 LLC 就能让 NIC 线速运行。三大组件：
    1. **Cache-resident buffer pool**：小消息用共享接收队列 SRQ，大消息用带窗口限速的 READ buffer，使 RDMA 所需缓冲恰好装进 cache。
    2. **Swift cache recycle**：通过流水线并行处理 + 硬件卸载和轻量级(反)序列化，缩短数据的 post-NIC 驻留时间。
    3. **Cache-pressure-aware escape**：监控预留 LLC 使用，必要时（a）替换 straggler 数据的缓存 buffer；（b）替换过多时主动把慢应用数据拷回内存；（c）仍不行则让 NIC 打 ECN 标记触发拥塞控制。
  - 基于 Intel DDIO 在商用硬件上实现。实测：每机占用 **12 MB LLC（约总量 20%）**，平均内存带宽消耗 **↓~89%**、网络吞吐 **↑9%**；对非存储负载也有效（延迟敏感 HPC 集合通信平均延迟最多 ↓35.1%）。**2022 年底在 Pangu 全量上线。**

```mermaid
flowchart LR
    subgraph OLD["传统路径：数据过主机内存"]
        direction LR
        N1["发送端"] -->|RDMA| NIC1["接收端 NIC"]
        NIC1 -->|DMA 写内存| MEM1["主机内存<br/>（与应用争抢带宽）"]
        MEM1 --> APP1["应用处理"]
    end
    subgraph NEW["RDCA：直达 LLC，绕过内存"]
        direction LR
        N2["发送端"] -->|RDMA| NIC2["接收端 NIC"]
        NIC2 -->|直写| LLC["LLC 缓存驻留缓冲池<br/>~12MB · SRQ + READ buffer"]
        LLC --> APP2["应用线速处理<br/>（Swift recycle）"]
        LLC -.缓存压力大时.-> ESC["Escape：拷回内存 / 打 ECN"]
    end
    OLD ~~~ NEW
    classDef bad fill:#ffebee,stroke:#e53935;
    classDef good fill:#e8f5e9,stroke:#43a047;
    class MEM1 bad;
    class LLC good;
```

### 4.4 CPU 瓶颈（§4.3）

即便打通网络和内存，100 Gbps 下吞吐仍只能到理论值的 **80%**——序列化/反序列化、压缩、CRC 计算吃掉大量 CPU。三项优化：

- **① Hybrid RPC**（§4.3.1）：Protobuf 序列化/反序列化约占 30% CPU，且集中在少数几类数据路径 RPC。对策：**数据路径改用类 FlatBuffer 的裸结构**（免序列化直接收发），**控制路径仍用 Protobuf**（保留灵活性）。单核网络吞吐 **↑~59%**。
- **② CPU Wait 指令支持超线程（HT）**（§4.3.2）：HT 下两线程切上下文、互相干扰（例：空闲轮询线程与压缩线程同核时，4 KB LZ4 压缩延迟 ↑25%）。引入 **monitor + mwait** 指令（调用 < 5ms）：空闲轮询线程 mwait 在被监控内存地址上，进入除 C0 外的 C-State 空闲睡眠，不干扰另一 HT，被写时才唤醒。本例网络吞吐 **↑31.6%**。
- **③ 软硬件协同卸载**（§4.3.3）：
  - **压缩卸载到 FPGA 计算存储盘**：3 GB/s 吞吐下，硬件 FPGA 压缩可省约 10 个物理核（Intel Xeon Platinum 2.5 GHz）。
  - **CRC 卸载到 RDMA 网卡**：网卡算每块 CRC，CPU 聚合并做轻量校验（详见 Luna→Solar / *When Cloud Storage Meets RDMA*）。同吞吐下比软件省 **30% CPU** 开销，兼顾低开销与高数据完整性。

### 4.5 阶段二整体演进：NETPSN 从 1 到 6.1x

**归一化单存储节点有效吞吐（NETPSN）** 的六阶段演进（Figure 10，基于 EBS / 高性能 ESSD）：

| 阶段 | 关键动作 | NETPSN | 瓶颈/原因 |
|---|---|---|---|
| ① | 2×25 Gbps + 4 TB SSD（基线） | **1.0** | 基线 |
| ② | SSD 升 8 TB，网络升 100 Gbps（PCIe gen3） | **1.7** | 带宽翻倍但未翻番——读写内存带宽达 90 GB/s，接近单机上限 105 GB/s |
| ③ | 内存带宽优化（§4.2） | **2.0** | 解决 NIC 丢包 |
| ④ | PCIe gen4，网络升 2×100 Gbps | **3.3** | 未翻番——流量放大（~6x）拖累 |
| ⑤ | EC(4,2) + 压缩等（§4.1） | **5.0** | 放大比减半但未到 6.6——压缩等吃 CPU |
| ⑥ | CPU 卸载（压缩/CRC 到硬件，§4.3） | **6.1** | 突破 CPU 瓶颈 |

```mermaid
flowchart LR
    S1["① 基线<br/>2×25G + 4T SSD<br/>NETPSN 1.0"]
    S2["② 100G 网络<br/>PCIe gen3 + 8T SSD<br/>NETPSN 1.7"]
    S3["③ 内存带宽优化<br/>§4.2<br/>NETPSN 2.0"]
    S4["④ PCIe gen4<br/>2×100G<br/>NETPSN 3.3"]
    S5["⑤ EC(4,2)+压缩<br/>§4.1<br/>NETPSN 5.0"]
    S6["⑥ CPU 卸载<br/>§4.3<br/>NETPSN 6.1"]
    S1 -->|"内存带宽近上限"| S2
    S2 -->|"NIC 丢包"| S3
    S3 -->|"流量放大 ~6x"| S4
    S4 -->|"压缩吃 CPU"| S5
    S5 -->|"突破 CPU 瓶颈"| S6
    classDef stage fill:#e3f2fd,stroke:#1976d2;
    classDef final fill:#e8f5e9,stroke:#43a047;
    class S1,S2,S3,S4,S5 stage;
    class S6 final;
```

这条曲线清晰展示了"**每打通一个瓶颈，下一个瓶颈就浮现**"的系统工程规律。

---

## 5. 运维经验与案例研究（§5）

### 5.1 运行周期

五阶段：**规划 → 开发 → 测试 → 部署 → 监控**。

- 规划阶段做可行性、效益/成本、社会与法规分析。
- 开发到部署间做大量场景化测试；用**自研的基于模板的准入测试**解决不同厂商异构硬件的互操作性问题。
- 新方案**逐集群灰度**上线；上线后由监控系统细粒度监控、根因分析、快速响应、事后复盘。

### 5.2 细粒度监控 + AI 诊断

为匹配 100µs 级延迟要求，监控系统两项升级：

- **时间粒度从 15 秒提到 1 秒**，扩展 Log Service 做按需 tracing，支持**按单次文件操作**追踪细粒度异常（内存分配异常、日志打印超时等）。
- **引入 AI** 捕捉异常事件与根因的因果关系；推断出的根因由运维团队评级并反馈模型，持续提升准确率、减少人力。

> 对应论文即 **Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems**（FAST '23）。

### 5.3 典型案例

- **全面数据完整性校验**：广泛用 CRC——端到端 CRC、所有副本月度 CRC、随机抽样副本 CRC、EC 构建时对额外一副本 CRC。遇到的代表性问题是 **CPU 静默错误（silent error）**：某些 CPU 导致端到端 CRC 错误。对策：与 Intel 合作，在整体负载低时于生产环境跑静默错误检测工具。
- **USSOS 的 SLA 抖动处理**：
  - **内存分配**：TCMalloc 进入全局分配（新线程要内存）或内存整理（大量 RDMA QP 预留高级内存）时耗时过长 → 引入**用户态内存分配池** + 优化 RDMA 驱动用匿名页。
  - **周期性重任务**（如日志打印）→ 移到异步线程，不影响数据操作 SLA。
  - **内存回收致 CPU 飙升**：高内存占用触发 USSOS 回收时 CPU 利用率明显上升 → 调整回收阈值降低进入回收的概率，并在后台回收 buffer/cache 内存。
- **处理可纠正 MCE（Machine Check Exception）提升可用性**：USSOS 原能监控硬件故障，但感知不到内核为隔离异常而迁移物理内存，导致 USSOS 按过时的虚拟-物理映射访问已迁移内存出错。对策：在 USSOS 的 MCE 监控守护进程里加 handler，可纠正 MCE 超阈值时暂停相关用户态进程、通知内核迁移内存、迁移完更新映射后恢复。实测：2300 台服务器集群 22 天内检出可纠正 MCE < 330 个，性能损失极小。
- **异构厂商内存带宽**：三家厂商各 128 GB 内存在 1:1 读写下实测带宽为 94 / 84 / 60 GB/s（**差异达 57%**）。这提醒"**关注内存性能而非只看容量**"，也是接收端数据路径拥塞的最早证据、直接催生了 RDCA（§4.3）。
- **双 11 尾延迟激增**：
  - 2019 年：基于 Pangu 的 RDS 读尾延迟激增，根因是两个数据分区同时 rebalance 迁移 + 存未迁移分区的 chunkserver 故障，导致 client 依次尝试三副本 IP。对策：client 周期性从 Master 取异常 chunkserver 的 chunk 信息、及时请求最新元数据。
  - 2020 年：同机制反而因大量 chunkserver 被判异常、client 收到海量异常信息、耗资源处理（反序列化、地址解析）导致长时间 I/O 挂起。节前临时禁用，节后升级：为异常服务器操作**分配独立线程** + **限制每请求异常服务器数量**。

---

## 6. 经验教训（Lessons，§6）

**关于用户态系统**
1. **更易开发运维**：内核态文件系统修 bug 约 2 个月，USSFS 只需几周；用户态开发新功能（如分区命名空间）所需人更少、周期更短；行为监控、追踪、调参都更方便。
2. **应借鉴内核态设计经验**：构建高性能 USSOS 不仅要统一存储与网络栈，还要自己做内存管理、CPU 调度、硬件故障处理这些内核本来擅长的模块。
3. **用户态加速不限于 SSD**：USSFS 对 HDD 也有一系列加速（用自包含 chunk 布局减少元数据操作、利用磁盘内外磁道差异提升 HDD 写效率）。

**关于性能与成本权衡**
- 面对新业务，Pangu 通常**先堆硬件**（25→100 Gbps、加小容量 DRAM 补通道、换更强 CPU）求快见效，但因成本高不可持续，**再投入大量优化**（流量优化、提升资源利用率与运行效率）。

**关于持久内存 PMem**
- PMem 优点多（快速持久化、兼容 RDMA、低读延迟 6µs vs SSD 80µs、低尾延迟、cache 友好），Pangu 曾基于它做出 **30µs 的 EBS 服务**。但 Intel 终止 PMem 业务迫使重新审视——教训是开发新服务要更全面规划（可替代性、可持续性、成本权衡）；仍看好新型存储级内存（SCM）。

**关于硬件卸载**
- 成本-效益权衡是核心。压缩硬件卸载整个开发耗时 **2 年、20 人团队**，解决了 FPGA 成本、压缩数据完整性、与其它硬件功能共存等问题。最终收益远超成本：显著降压缩平均/尾延迟、低延迟下减网络流量，基础设施服务能力提升约 **50%**。2020 年起缓慢灰度（先内部服务如日志/监控，再核心外部服务如 EBS），硬件端做解压+CRC、软件端定期随机 CRC 防硬件故障损坏完整性。**2022 年起所有 200 Gbps 集群默认开启硬件压缩**，相关事件率持续下降。

---

## 7. 关键数据速查

| 指标 | 数值 |
|---|---|
| 目标 I/O 延迟 | 平均 100µs 级，ms 级 P999 |
| 2018 双 11 数据库延迟 | < 280µs @ 55 万 TPS |
| 在线 EBS 写长尾 | < 1 ms（读写≈1:10） |
| 在线搜索读长尾 | < 5 ms（正文图） |
| Taishan 单机 SSD 吞吐 | > 20 GB/s |
| EBS chunk 大小 | P95 64 MB / P99 286.4 MB；可变长 1 MB~2 GB |
| LZ4 平均压缩率 | ~50% |
| EBS 流量放大比 | 6.375x → EC 后 4.875x → +压缩 2.9375x |
| ISA-L vs Jerasure | EC 计算快 2.5~3x |
| 后台 TCP→RDMA | 内存带宽占用 ↓~75% |
| RDCA | 占 12 MB LLC（~20%），内存带宽 ↓~89%，吞吐 ↑9% |
| Hybrid RPC | 单核网络吞吐 ↑~59% |
| CPU Wait | 网络吞吐 ↑31.6% |
| 硬件 CRC 卸载 | 省 30% CPU |
| 单机 NETPSN 演进 | 1.0 → 6.1x |
| 内存带宽上限（单机） | ~105 GB/s |
| 异构内存带宽差异 | 94 / 84 / 60 GB/s（57%） |
| 可纠正 MCE | 2300 机 22 天 < 330 个 |

---

## 8. 延伸阅读映射：本仓库论文如何对应 Pangu 架构

主论文多处引用了阿里团队在各子系统上的专门工作，本仓库 `papers/pangu/` 大多收录。按架构层面归位如下：

### 核心存储与文件系统
| 论文 | 对应 Pangu 子系统 | 位置 |
|---|---|---|
| When Cloud Storage Meets RDMA（NSDI '21，[17]） | 大规模 RDMA 部署、网络栈、CRC 卸载 | [01_...](01_直接Pangu与核心存储/When_Cloud_Storage_Meets_RDMA.pdf) |
| SMRSTORE（FAST '23，[14]） | USSFS 面向 HM-SMR 叠瓦盘的存储引擎 | [01_...](01_直接Pangu与核心存储/SMRSTORE_A_Storage_Engine_for_Cloud_Object_Storage_on_HM_SMR_Drives.pdf) |
| Fisc（FAST '23，[15]） | Service 层云原生文件系统 | [01_...](01_直接Pangu与核心存储/Fisc_A_Large_scale_Cloud_native_oriented_File_System.pdf) |
| POLARDB Meets Computational Storage（FAST '20，[66]） | 计算存储/FPGA 卸载思路 | [01_...](01_直接Pangu与核心存储/POLARDB_Meets_Computational_Storage.pdf) |
| Buffer Controlled Writes to HDDs | HDD 写优化（USSFS 对 HDD 的加速延伸） | [01_...](01_直接Pangu与核心存储/Buffer_Controlled_Writes_to_HDDs.pdf) |

### 云块存储（EBS）生态
| 论文 | 主题 | 位置 |
|---|---|---|
| What's the Story in EBS Glory | EBS 云块存储演进与经验 | [01_...](01_直接Pangu与核心存储/Whats_the_Story_in_EBS_Glory_Evolutions_and_Lessons_in_Building_Cloud_Block_Store.pdf) |
| Come Hell or Still Water | 云块存储尾延迟治理 | [01_...](01_直接Pangu与核心存储/Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf) |
| RASK | 云块存储索引（紧凑/快速） | [01_...](01_直接Pangu与核心存储/RASK_Fast_and_Compact_Cloud_Block_Store_Index.pdf) |
| ThinkAhead | 虚拟磁盘镜像预加载 | [01_...](01_直接Pangu与核心存储/ThinkAhead_Preloading_Images_for_Virtual_Disks.pdf) |
| Burstable Cloud Block Storage with DPU | DPU + 突发块存储 | [02_...](02_阿里云存储产品与生产系统/Burstable_Cloud_Block_Storage_with_Data_Processing_Units.pdf) |

### 元数据服务
| 论文 | 主题 | 位置 |
|---|---|---|
| InfiniFS（FAST '22，[13]） | 大规模分布式文件系统的高效元数据服务（并行路径解析/可预测目录 ID） | [02_...](02_阿里云存储产品与生产系统/InfiniFS_An_Efficient_Metadata_Service_for_Large_Scale_Distributed_Filesystems.pdf) |
| GoGetaFS | 合并式元数据管理 | [02_...](02_阿里云存储产品与生产系统/GoGetaFS_Merged_Metadata_Management.pdf) |

### 可靠性、运维与故障
| 论文 | 主题 | 位置 |
|---|---|---|
| Perseus（FAST '23，[16]） | 云存储 Fail-Slow 检测框架（对应 §5.2 监控诊断） | [02_...](02_阿里云存储产品与生产系统/Perseus_A_Fail_Slow_Detection_Framework_for_Cloud_Storage_Systems.pdf) |
| Correlated Failures in Production SSD DC | 生产 SSD 数据中心相关性故障 | [02_...](02_阿里云存储产品与生产系统/An_In_Depth_Study_of_Correlated_Failures_in_Production_SSD_Based_Data_Centers.pdf) |
| NVMe SSD Failures in the Field | 现场 NVMe SSD 故障分析 | [03_...](03_外围生态与运维可靠性/NVMe_SSD_Failures_in_the_Field.pdf) |
| Separating Data via Block Invalidation Time | 按失效时间分离数据（SSD 寿命/GC） | [02_...](02_阿里云存储产品与生产系统/Separating_Data_via_Block_Invalidation_Time_Inference.pdf) |
| Parser-based Log Compression | 大规模云系统日志压缩（对应 Log Service/监控） | [03_...](03_外围生态与运维可靠性/Parser_based_Log_Compression_in_Large_Scale_Cloud_Systems.pdf) |

### 性能与数据处理
| 论文 | 主题 | 位置 |
|---|---|---|
| ParaSync | 细粒度并行同步 | [02_...](02_阿里云存储产品与生产系统/ParaSync_Exploiting_Fine_Grained_Parallelism.pdf) |
| PolarStore High Performance Data Compression | 高性能数据压缩（对应 §4.1.2 压缩） | [02_...](02_阿里云存储产品与生产系统/PolarStore_High_Performance_Data_Compression.pdf) |
| Here, There and Everywhere | 云中本地存储 | [02_...](02_阿里云存储产品与生产系统/Here_There_and_Everywhere_Local_Storage_in_Cloud.pdf) |
| SkySync | 文件同步加速 | [02_...](02_阿里云存储产品与生产系统/SkySync_Accelerating_File_Synchronization.pdf) |

---

## 9. 架构设计思想小结

把 Pangu 2.0 的设计哲学浓缩成几条，便于横向对比其它系统（GFS/Colossus/Tectonic/HDFS/Ceph）：

1. **追加式 + 统一接口**：用 FlatLogFile 把"多接口的复杂性"收敛成"一个追加式接口 + 上层自建 KV/GC"，既简化开发又契合 SSD 顺序写。
2. **胖客户端**：把副本/EC、SLA、一致性、重试、探测都放到 client（与 Tectonic/Colossus 同一流派），Master 只管元数据、Chunkserver 只管存储，职责清晰。
3. **元数据分治**：Namespace 与 Stream 两服务拆分 + 目录树分区 + 哈希分区 + 并行路径解析，支撑万亿文件。
4. **用户态一切**：kernel-bypass + run-to-completion + 大页零拷贝 + USSFS，把软件栈开销降到最低，并自建内存/调度/故障处理。
5. **用确定性冗余换尾延迟**：chasing / backup read / non-stop write / blacklisting 用"概率可控的提前确认和冗余请求"把 P999 压进 ms 级。
6. **瓶颈逐层突破**：性能导向阶段按"网络→内存→CPU"的顺序，每打通一层就暴露下一层，用 EC+压缩、RDCA、Hybrid RPC/CPU Wait/硬件卸载逐一攻克，最终单机有效吞吐提升 6.1 倍。
7. **成本意识贯穿始终**：自研 Taishan、刻意不堆容量以保 IOPS/GB、TCO 与碳排放纳入规划、硬件卸载严格做成本-效益权衡。

---

*文档生成基于 FAST '23 论文原文与中文译文，交叉核对英文 PDF 与译文；配套论文映射依据主论文引用关系与仓库文件名。如需对某个子系统（如 RDCA、USSOS、EC 流量优化）展开更深入的单篇分析，可基于对应配套论文进一步撰写。*
