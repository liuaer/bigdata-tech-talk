# USSOS 用户级内存管理

- 会话 ID：`acd1f2f7-90d9-4cd4-baa7-6a4671db526a`
- 时间范围：2026-10-13T03:53:37.004Z ~ 2026-10-13T07:39:17.211Z

---

## 用户

3.2.1 用户级内存管理
Chunkserver USSOS 基于现有的用户空间技术构建（例如网络栈中的 RDMA 、存储栈中的 DPDK [27] 和 SPDK [28]）。但我们更进一步，将这两个栈统一起来，以进一步降低延迟并提升数据操作的性能。首先，我们采用了“运行至完成”线程模型。在传统流水线线程模型中，请求被分解为多个阶段，每个阶段由一个线程执行。相比之下，在 USSOS 中，请求从开始到结束都在同一个线程上运行，从而减少了上下文切换、线程间通信及线程间同步带来的开销。其次，线程申请一个大页内存空间，作为网络栈与存储栈之间的共享内存。具体而言，从网络接收到的数据可以使用 RDMA 协议存储在这个共享的大页内存中。随后，发送该数据的元数据时，


大页内存（例如其地址和大小）中的数据可以通过 SPDK 帧直接从大页内存写入存储介质。这样，在数据传输和存储过程中，网络与存储堆栈之间可以实现零拷贝。此外，通过用户级共享的大页内存用于 I/O 数据，不同角色（如块服务器和垃圾回收工作线程）之间的数据传输操作同样可以实现零拷贝。

详解

[Request interrupted by user]

3.2.1 用户级内存管理
Chunkserver USSOS 基于现有的用户空间技术构建（例如网络栈中的 RDMA 、存储栈中的 DPDK [27] 和 SPDK [28]）。但我们更进一步，将这两个栈统一起来，以进一步降低延迟并提升数据操作的性能。首先，我们采用了“运行至完成”线程模型。在传统流水线线程模型中，请求被分解为多个阶段，每个阶段由一个线程执行。相比之下，在 USSOS 中，请求从开始到结束都在同一个线程上运行，从而减少了上下文切换、线程间通信及线程间同步带来的开销。其次，线程申请一个大页内存空间，作为网络栈与存储栈之间的共享内存。具体而言，从网络接收到的数据可以使用 RDMA 协议存储在这个共享的大页内存中。随后，发送该数据的元数据时，


大页内存（例如其地址和大小）中的数据可以通过 SPDK 帧直接从大页内存写入存储介质。这样，在数据传输和存储过程中，网络与存储堆栈之间可以实现零拷贝。此外，通过用户级共享的大页内存用于 I/O 数据，不同角色（如块服务器和垃圾回收工作线程）之间的数据传输操作同样可以实现零拷贝。

结合相关论文详解

## Claude Code

这段内容出自阿里巴巴 Pangu 存储系统的论文（FAST '23 *More Than Capacity: Performance-oriented Evolution of Pangu in Alibaba*）里的 USSOS（用户态存储操作系统）部分。我先确认下你的论文库里有没有这篇以及相关的 DPDK/SPDK/RDMA 论文，这样可以结合原文更准确地讲。

> [调用工具 `Bash`] `{"command": "ls /Users/lyp/Dev/bigdata-tech-talk/papers/ 2>/dev/null | head -50; echo \"---total---\"; ls /Users/lyp/Dev/bigdata-tech-talk/papers/ 2>/dev/null | wc -l", "description": "列出论文库文件"}`

论文库里有 pangu 目录。我确认下这篇论文和相关引用是否都在。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bigdata-tech-talk/papers; echo \"=== pangu ===\"; ls pangu/; echo \"=== usenix (grep spdk/dpdk/rdma) ===\"; ls usenix/ | grep -iE 'spdk|dpdk|rdma|pangu|storage' | head; echo \"=== vendor ===\"; ls vendor/ | head", "description": "查看pangu和相关论文目录"}`

论文库里有 Pangu 相关论文。我先定位这篇 FAST '23 的 Pangu 论文和相关引用，然后结合原文给你详解。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bigdata-tech-talk/papers/pangu; echo \"=== 01 ===\"; ls \"01_直接Pangu与核心存储\"/ 2>/dev/null; echo \"=== 02 ===\"; ls \"02_阿里云存储产品与生产系统\"/ 2>/dev/null", "description": "查找Pangu相关论文文件"}`

这篇正是 [More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf](More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf)。我读一下 USSOS 这节的原文，确保讲解和论文一致。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bigdata-tech-talk/papers/pangu/01_直接Pangu与核心存储; python3 -c \"\nimport subprocess,sys\ntry:\n    from pypdf import PdfReader\nexcept Exception as e:\n    print('NOPYPDF',e); sys.exit()\nr=PdfReader('More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.p ...`

我读一下 USSOS 相关页面的原文（第 5 页和 11-12 页）。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bigdata-tech-talk/papers/pangu/01_直接Pangu与核心存储; python3 -c \"\nfrom pypdf import PdfReader\nr=PdfReader('More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf')\nfor i in [4,5]:\n    print('==== PAGE',i,'====')\n    print((r.pages[i].extract_text()  ...`

这段讲的是阿里云 Pangu 2.0 存储系统里 Chunkserver 的用户态存储操作系统 USSOS（User-Space Storage Operating System）中的**用户级内存管理**。我已经核对了论文原文（[More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf](More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf) 第 3.2.1 节），下面结合背景逐层拆开讲。

## 先说大背景：为什么要做 USSOS

Pangu 的 Chunkserver 负责所有实际的数据读写。当网络进入 100Gbps RDMA、存储介质进入 NVMe SSD 时代后，瓶颈从"磁盘慢"变成了"软件栈慢"。传统做法把数据操作放在**内核态**处理，带来两个硬伤：

- **频繁的系统中断**：每次 I/O 完成都触发中断，中断处理抢占 CPU，吞吐越高中断越密集。
- **用户态和内核态之间的数据拷贝**：数据从网卡进内核缓冲区，再 copy 到用户态；写盘时又从用户态 copy 回内核。这些 memcpy 在高速场景下非常昂贵。

所以 Pangu 走了 **kernel-bypassing（内核旁路）** 路线：把网络栈和存储栈整个搬到用户态，绕开内核。3.2.1 讲的就是这套方案里内存怎么管,核心目标是**零拷贝（zero copy）**。

## 这段用到的三个底层技术（论文引用 [27][28] 和 RDMA）

你贴的中文里出现的 RDMA、DPDK、SPDK 是整个设计的地基，先理解它们各自解决什么：

- **RDMA（Remote Direct Memory Access）**：网卡直接读写远端主机的内存，不经过远端 CPU 和内核协议栈。数据从网络过来可以被网卡直接 DMA 写到应用指定的那块内存里。
- **DPDK**：用户态网络数据平面开发套件,让应用在用户态直接收发网络包，绕开内核网络栈。
- **SPDK**：用户态的 NVMe 驱动框架，让应用在用户态用轮询（polling）方式直接驱动 SSD 读写，绕开内核块设备层和文件系统。

关键认知：这三者单独用，各自在自己的"栈"里绕开内核。Pangu 的创新点在于 **把网络栈和存储栈统一起来**，让它们共享同一块内存，这样数据在"网络→存储"的整条链路上一次都不用拷贝。

## 逐句详解原文

### 第一点：run-to-completion（运行至完成）线程模型

原文对比了两种模型：

- **传统流水线模型（pipeline）**：一个请求被切成多个阶段（比如 收网络包 → 解析 → 校验 → 写盘 → 回复），每个阶段由不同线程负责，请求在线程之间传递。问题是每次跨阶段都要**上下文切换、线程间通信、线程间同步（加锁）**，这些开销在微秒级的 NVMe/RDMA 时代占比变得非常大。
- **run-to-completion**：一个请求从头到尾都在**同一个线程**上跑完。没有跨线程交接，就没有上下文切换、没有线程间通信、也不需要同步。

这跟 SPDK/DPDK 的典型设计是一脉相承的——每个 CPU 核绑定一个线程，这个线程轮询式地独占处理分配给它的请求，一路跑到底。它为什么是内存管理这一节的前提？因为**既然一个请求全程在一个线程里，这个线程就可以独占一块内存全程使用，不需要和别的线程共享/交接这块内存**，零拷贝才成立。

### 第二点：大页内存作为网络栈与存储栈的共享内存

这是整段的核心机制。拆成几步看：

**为什么用大页（huge page）？** 普通内存页 4KB，一次大 I/O 要跨很多页，CPU 的地址翻译缓存（TLB）会频繁 miss。大页通常 2MB，一个页就能覆盖很大一块数据，大幅减少 TLB miss。而且 RDMA/SPDK 做 DMA 时需要内存**物理地址连续且被 pin 住（不被换出）**，大页天然满足这个需求。

**零拷贝的完整数据流**（这是精髓，论文原文描述的流程）：

1. 线程启动时申请一块大页内存，这块内存同时对网络栈和存储栈可见（shared memory）。
2. **写入阶段**：客户端的数据通过 RDMA 协议从网络直接落到这块大页内存里。注意——网卡 DMA 直接写，没有"内核缓冲区→用户态"这次拷贝。
3. **落盘阶段**：数据已经在大页里了，此时**只需要把这块内存的元数据（地址 + 大小）传给 SPDK**，SPDK 就能让 SSD 直接从这块大页内存把数据 DMA 到存储介质。又一次没有拷贝。

所以从"数据到达网卡"到"数据写进 SSD"，数据只在物理内存里待过一份，网络栈和存储栈都在操作**同一块内存**。传统路径里那两次 memcpy（网络→用户态、用户态→存储）彻底消失了。这就是原文说的 "zero copy between the network and the storage stacks"。

### 第三点：角色之间也零拷贝

原文最后一句提到，这块用户级共享大页内存不只服务于"网络↔存储",还服务于 **Chunkserver 和垃圾回收 worker（GC worker）之间**的数据传递。

背景：Pangu 底层用的是 append-only（只追加）的 FlatLogFile 和 self-contained chunk 布局（见论文 3.1.3），这种只追加的写入方式必然产生需要回收的垃圾空间，所以有专门的 GC worker 搬运/压缩数据。如果 Chunkserver 和 GC worker 之间传数据还要 copy，又是一笔开销。因为大页内存是**用户级共享**的，不同角色都能映射到同一块内存，所以它们之间传数据也只传"地址+大小"这个元数据，数据本身不动——同样零拷贝。

## 一句话总结

USSOS 的用户级内存管理 = **run-to-completion 保证一个请求全程单线程独占** + **一块对网络栈(RDMA)和存储栈(SPDK)都可见的共享大页内存** + **全程只传内存的地址和大小、从不搬运数据本身**，从而在"网络接收 → 落盘"以及"Chunkserver ↔ GC worker"两条链路上都做到零拷贝，省掉传统内核路径里昂贵的 memcpy 和用户态/内核态切换。

如果你想深入某一块，论文库里有直接相关的扩展阅读：[When_Cloud_Storage_Meets_RDMA.pdf](When_Cloud_Storage_Meets_RDMA.pdf)（Pangu 团队专门讲 RDMA 落地的论文，可以补齐这里 RDMA 部分的工程细节）。要我继续讲 3.2.2 的用户态调度机制，或者展开 RDMA 那篇吗？

## 用户

3.3 高性能 SLA 保障
Pangu 引入了多种机制，在故障场景中提供高性能及毫秒级 P999 SLA 保障[31]。其核心机制包括：应对异常抖动（例如由网络内播引发的网络闪烁及数据包重传）；在集群运行环境中出现异常时，系统仍可在短时间内自动恢复至正常状态；针对不可用数据块实施不间断写入；当读取请求在限定时间内无法返回时，通过备份读取降低延迟；以及将服务性能不佳或已故障的数据块服务器列入黑名单。其中，“应对抖动”机制旨在减轻系统抖动对写入延迟的影响——当 MinCopy 副本中的 MaxCopy 副本已在数据块服务器成功写入后，客户端即可向应用程序返回成功响应。


当 2 × MinCopy > MaxCopy 时，图 4 展示了在 MaxCopy = 3 且 MinCopy = 2 的情况下“追踪”机制的工作原理。假设应用程序要求客户端将数据 [1,2,3] 写入 3 个分片副本。在时间 T 时，分片服务器 1 和 2 向客户端的写入操作返回成功响应，但分片服务器 3 尚未返回。客户端向应用程序返回成功响应，但将该分片保留在内存中，并等待另一个时间间隔 t——这是一个基于经验确定的毫秒级阈值。若分片服务器 3 在 T + t 之前向客户端返回成功响应，客户端则从内存中释放该分片；若分片服务器 3 未完成写入操作，但未完成部分小于经验阈值 k，客户端则对分片服务器 3 发起重试请求；若未完成部分大于 k，客户端则对该分片在分片服务器 3 上执行“封存”操作，以确保该分片不再接受后续追加操作。随后，客户端通知主节点，主节点将从分片服务器 1 或 2 上复制该数据至另一分片，从而最终确保共有 3 个副本。
我们的分析表明，只要审慎选择 t 与 k 的参数，采用“追赶”机制即可显著降低写入尾延迟，且不会增加数据丢失风险。具体而言，以 MaxCopy = 3 为例：当两个副本成功写入分片服务器后，系统中已存在三个副本，而第三个副本仍驻留在客户端内存中。在时间区间 [T，T + t] 内，仅当两个分片服务器副本的 SSD 发生故障，且客户端内存中的最后一个副本亦发生故障，或整个集群停止运行时，才可能发生数据丢失。鉴于 SSD 的年故障率（约 1.5% [32–37]）与服务器年停机率（< 2% [38,39]）相近，当两个副本成功写入且第三个副本处于追赶状态时，数据丢失的概率与三个副本均成功写入时的概率基本相当。Pangu 已部署该“追赶”机制逾十年，期间未发生任何由该机制引发数据丢失的案例。近期亦有研究开始探讨这一早期写入确认机制 [40–42]。
持续写入机制。我们设计该机制旨在降低分块写入失败时的写入延迟。当发生故障时，客户端会对该分块进行密封，并将已成功写入的数据长度上报至主节点，随后使用新分块继续写入未完成的数据。若已密封分块中的数据出现损坏，客户端将在后台流量中利用其他副本节点将该数据副本复制到新分块；若无可用的副本节点，客户端则会将该数据重新写入新分块。
备份读取机制。为降低动态环境下的读取延迟，客户端在接收先前发送的读取请求响应前，会向其他块服务器发送额外的备份读取请求。该机制包含两个关键参数：备份读取请求的发送次数及等待时间。为此，Pangu 系统会测算不同磁盘类型及不同 I/O 规模下的延迟值，并基于这些参数动态调整备份读取请求的发送时长；同时，系统还会限制备份读取请求的发送次数，以控制系统负载。
黑名单机制。为避免向服务质量不佳的分片服务器发送 I/O 请求，Pangu 引入了两种黑名单：确定性黑名单与非确定性黑名单。当 Pangu 判定某分片服务器无法提供服务时（例如该服务器的 SSD 损坏），该服务器将被加入确定性黑名单。若某分片服务器仍可提供服务，但其延迟超过特定阈值，则根据服务延迟值按递增概率将其加入非确定性黑名单；若该服务器的延迟超过所有服务器延迟中位值的数倍，则直接以概率 1 将其加入非确定性黑名单。为将服务器从上述黑名单中移除，客户端需定期向这些服务器发送 I/O 探测请求（例如每秒一次）。若处于确定性黑名单中的服务器成功返回该请求的响应，则该服务器将被移出该黑名单；对于处于非确定性黑名单中的服务器，Pangu 将根据接收该请求响应所需的时间，决定是否将其移出黑名单。
Pangu 限制黑名单上的服务器总数，以确保系统可用性。对于每个服务器，它都设置了一个过渡期，允许将该服务器加入或移出黑名单，以维持系统稳定性。此外，由于 TCP 链路和 RDMA 链路中的故障服务器可能不同，Pangu 分别为 TCP 链路和 RDMA 链路维护独立的黑名单，并在这两条链路上进行 I/O 探测以更新这些黑名单。


详解

## Claude Code

这节讲的是 Pangu 2.0 怎么在故障抖动的现实环境里保住**毫秒级 P999 SLA**。我先把论文 3.3 节原文读出来核对，再逐机制拆解。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bigdata-tech-talk/papers/pangu/01_直接Pangu与核心存储; python3 -c \"\nfrom pypdf import PdfReader\nr=PdfReader('More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf')\nfor i in [5,6]:\n    t=r.pages[i].extract_text() or ''\n    print('==== PAGE',i,'====') ...`

这节讲的是 Pangu 2.0 怎样在**真实故障和抖动不断发生**的环境里，依然保证毫秒级的 P999 写延迟 SLA。我已核对论文原文（[More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf](More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf) 第 3.3 节），下面逐机制拆开讲。

## 先理解问题：为什么需要这些机制

P999 的意思是**第 99.9 百分位延迟**——1000 个请求里最慢的那 1 个也要达标。在一个几千上万台机器的集群里，任何一个时刻总有盘在变慢、有网络在丢包、有机器在故障。普通请求快不难，难的是**让那 0.1% 撞上故障的请求也依然快**。SLA 的本质就是对付长尾（tail latency）。Pangu 的思路很统一：**不等故障恢复，而是提前冗余 + 快速绕开坏节点**。五个机制分成写、读、隔离三类来看。

## 一、Chasing（追赶）——核心写入机制

这是整节最精巧的设计，解决**写入抖动**（网络闪断、incast 导致的丢包重传）。

**前提参数**：数据写 `MaxCopy` 个副本（例子里 3 个），但只要 `MinCopy` 个（例子里 2 个）写成功，客户端就向应用返回成功。约束条件是 `2 × MinCopy > MaxCopy`（2×2 > 3），这个不等式很关键，后面解释它为什么保证了数据安全。

**工作流程**（MaxCopy=3, MinCopy=2，写数据 [1,2,3]）：

1. 时刻 T：chunkserver 1 和 2 返回写成功，chunkserver 3 还没返回（可能它那块盘正好抖动）。
2. 客户端**立即向应用返回成功**——这就是省掉长尾的关键，不被最慢的那个副本拖住。
3. 但客户端**把这个 chunk 继续留在自己内存里**，再等一个经验值 `t`（毫秒级阈值）。
4. 等待期内分三种结局：
   - chunkserver 3 在 T+t 前写成功 → 客户端从内存释放该 chunk，皆大欢喜。
   - chunkserver 3 没写完，但**没写完的部分 < 阈值 k**（量很小）→ 客户端对 chunkserver 3 发**重试**，让它补上。
   - 没写完的部分 **> k**（量较大，重试不划算）→ 客户端对 chunkserver 3 上这个 chunk 执行 **seal（封存）**，让它不再接收后续追加，然后通知 master，由 master 从 chunkserver 1 或 2 把数据**复制**到另一个 chunk，最终凑满 3 副本。

**为什么安全（这段推理值得理解）**：论文论证了"提前确认"不会增加丢数据风险。当 2 个副本已落盘、第 3 个还在"追赶"时，系统里实际上有 **3 份数据**——2 份在 SSD 上，第 3 份还在客户端内存里。在 [T, T+t] 这段窗口内要丢数据，必须是**两块 SSD 副本同时损坏，且客户端内存里那份也丢（或整个集群断电）**三件事同时发生。由于 SSD 年故障率(~1.5%)和服务器年宕机率(<2%)量级相近，"2 副本落盘 + 第 3 份在内存追赶"的丢数据概率，和"3 副本全部落盘"几乎相同。所以 Pangu 用 chasing 换来了尾延迟的大幅下降，却没有牺牲可靠性。论文强调该机制已上线超过十年，没出过一次因它导致的丢数据。

> 这里 `2 × MinCopy > MaxCopy` 的作用：它保证已成功的副本数（MinCopy）超过半数，任意两次成功写入必然有重叠的多数派,避免出现"两批成功副本不相交导致数据版本分裂"的情况,是提前确认能安全的前提。

## 二、Non-stop write（持续/不间断写入）

解决**写某个 chunk 失败时**的延迟。传统做法是失败后原地重试，会卡住。Pangu 的做法是"不停下来"：

1. 发生故障时，客户端把当前 chunk **seal 封存**，并把**已成功写入的长度**上报给 master。
2. 立刻**换一个新 chunk** 继续写剩下没写完的数据——写入不中断，延迟不被卡死。
3. 善后：如果被封存 chunk 里的数据损坏了，就用**其他副本**在后台流量里把这份数据复制到新 chunk；如果没有可用副本，客户端就把这份数据**重新写一遍**到新 chunk。

核心思想和 chasing 一致：**遇到坏节点别等它，换个地方继续**，善后放到后台做,不占用户请求的关键路径。

## 三、Backup read（备份读取）

对付**读延迟**长尾。客户端发出一个读请求后，**不傻等**它返回——在收到响应之前，就向**其他持有副本的 chunkserver** 发额外的备份读请求，谁先返回用谁的。

两个关键参数需要调：**发几个备份请求**、**等多久才发**。发太早/太多会放大系统负载（读放大），发太晚又救不了长尾。Pangu 的做法是**动态调参**：实测不同盘型(HDD/SSD)、不同 I/O 大小的延迟分布，据此动态决定发备份读的时机；同时限制备份读的数量来控制整体负载。本质是用一点冗余读流量换尾延迟的确定性。

## 四、Blacklisting（黑名单）——隔离坏节点

前面几个机制是"遇到坏节点绕开"，黑名单则是**提前记住哪些节点坏，根本不往上发请求**。两种黑名单：

- **确定性黑名单（deterministic）**：Pangu 判定该 chunkserver **彻底无法服务**（比如 SSD 坏了）时拉黑。
- **非确定性黑名单（non-deterministic）**：节点**还能服务但变慢**。按延迟值**以递增概率**拉黑——越慢越可能被拉黑；如果延迟超过"所有服务器延迟中位数的数倍"，则**以概率 1 直接拉黑**。用概率而非硬阈值，是为了避免大量节点因瞬时抖动被一刀切拉黑。

**移出黑名单**：客户端定期（如每秒一次）向黑名单里的节点发 I/O 探测。确定性黑名单里的节点只要探测成功就移出；非确定性的则看**响应耗时**决定是否移出(恢复到够快才放回)。

**两个工程细节**：
1. **限制黑名单总数**——拉黑太多会让系统本身没有足够节点可用，所以有上限保可用性；每个节点还有**过渡期**，平滑地加入/移出，避免反复横跳抖动。
2. **TCP 和 RDMA 各自独立维护黑名单**——因为同一台机器可能 RDMA 链路坏了但 TCP 正常（或反之），所以两条链路分别探测、分别拉黑，不互相误伤。

## 一句话总结

Pangu 的 SLA 保障是一套"**不等待故障、用冗余和快速切换消灭长尾**"的组合拳：写路径上 **chasing** 让多数副本成功即返回、**non-stop write** 换 chunk 不停写；读路径上 **backup read** 用备份请求抢最快响应；再用 **blacklisting** 把慢/坏节点提前隔离。所有善后(补副本、复制数据)都挪到后台，不占用户请求的关键路径——这就是它能在故障频发的大集群里稳住毫秒级 P999 的根本原因。

论文库里有一篇延伸阅读值得一看：[Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf](Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf)，专门讲阿里云块存储怎么对付尾延迟，和这节是同一主题的深入版。需要我继续讲 3.2.2 的用户态调度（heartbeat / 优先级队列 / NAPI 轮询切换），还是展开这篇尾延迟论文？

## 用户

一、Chasing（追赶）——核心写入机制
这是整节最精巧的设计，解决写入抖动（网络闪断、incast 导致的丢包重传）。
前提参数：数据写 `MaxCopy` 个副本（例子里 3 个），但只要 `MinCopy` 个（例子里 2 个）写成功，客户端就向应用返回成功。约束条件是 `2 × MinCopy > MaxCopy`（2×2 > 3），这个不等式很关键，后面解释它为什么保证了数据安全。
工作流程（MaxCopy=3, MinCopy=2，写数据 [1,2,3]）：

1. 时刻 T：chunkserver 1 和 2 返回写成功，chunkserver 3 还没返回（可能它那块盘正好抖动）。
2. 客户端立即向应用返回成功——这就是省掉长尾的关键，不被最慢的那个副本拖住。
3. 但客户端把这个 chunk 继续留在自己内存里，再等一个经验值 `t`（毫秒级阈值）。
4. 等待期内分三种结局：
   * chunkserver 3 在 T+t 前写成功 → 客户端从内存释放该 chunk，皆大欢喜。
   * chunkserver 3 没写完，但没写完的部分 < 阈值 k（量很小）→ 客户端对 chunkserver 3 发重试，让它补上。
   * 没写完的部分 > k（量较大，重试不划算）→ 客户端对 chunkserver 3 上这个 chunk 执行 seal（封存），让它不再接收后续追加，然后通知 master，由 master 从 chunkserver 1 或 2 把数据复制到另一个 chunk，最终凑满 3 副本。


对比 hdfs 中的写入机制，有什么不同 /Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3

## Claude Code

你要对比的是 Pangu 的 chasing 和 HDFS 的写入机制，HDFS 代码在 `/Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3`。我先拿到这个目录的访问权，再读实际的写入路径代码来对照（尤其看看 bilibili 这个 fork 有没有改动写入/确认逻辑）。

> [调用工具 `mcp__ccd_directory__request_directory`] `{"path": "/Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3"}`

你要对比 Pangu 的 chasing 和 HDFS 的写入确认/恢复机制。HDFS 的写入核心在客户端的 `DataStreamer`/`DFSOutputStream` 和 DataNode 的 `BlockReceiver`，还有 pipeline 恢复逻辑。我先定位这个 bilibili fork 里的实际代码，顺便看看是否有本地改动。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3; for f in DataStreamer.java DFSOutputStream.java BlockReceiver.java PacketResponder; do echo \"=== $f ===\"; find . -name \"${f%.*}*.java\" -path '*hdfs*' 2>/dev/null | grep -iE 'main' | head -3; done", "description": "定位HDFS写入路径核心类"}`

我来读 HDFS 写入路径的核心代码，重点看客户端的 ack 确认逻辑和 pipeline 恢复机制，并留意 bilibili fork 是否有改动。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3; echo \"=== dfs.namenode.replication.min 相关 ===\"; grep -rn \"replication.min\\|getMinReplication\\|minReplication\" hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/blockmanagement/ 2>/dev/null | grep -iE 'min' ...`

我读一下 HDFS 的 ack 确认和 block 完成逻辑，重点是 pipeline 写入模型、何时向应用返回成功、以及 min-replication 的作用。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3; echo \"=== commitBlock / completeBlock / minReplication 判定 ===\"; grep -rn \"commitOrCompleteLastBlock\\|completeBlock\\|minReplication\\|COMMITTED\\|COMPLETE\" hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/ ...`

我已经掌握了 HDFS 写入路径的关键代码位置。再确认两处核心逻辑——block 完成时的 min-replication 判定、和 pipeline 写入的 ack 模型,然后给出完整对比。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bili-v3-w2/bilibili-hadoop-3.3/hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/blockmanagement/BlockManager.java", "limit": 40, "offset": 1270}`

HDFS 的写入确认和 Pangu 的 chasing 走的是两种不同哲学。我已核对了 bilibili fork 里的关键代码——客户端 ack 模型在 [DataStreamer.java](hadoop-hdfs-project/hadoop-hdfs-client/src/main/java/org/apache/hadoop/hdfs/DataStreamer.java)，block 完成判定在 [BlockManager.java:1272](hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/blockmanagement/BlockManager.java:1272)（`hasMinStorage` + `COMMITTED` 双重校验）。下面逐层对比。

## 一句话结论

Pangu chasing 是**写入过程中就按 MinCopy 多数派提前确认、把掉队副本留在客户端内存里异步补齐**；HDFS 的写入过程**每个 packet 都要等 pipeline 里所有活着的 DataNode 全部 ack**，不存在"多数派提前返回"，只有在 **close 文件**那一刻才用 `dfs.namenode.replication.min`（默认 1）这个阈值放行、剩余副本交给 NameNode 后台补。两者唯一神似的地方是"close 可以不等全部副本、后台补齐"，但写入途中的确认模型完全相反。

## HDFS 的写入机制（pipeline + 全员 ack）

HDFS 客户端写一个 block 的流程是**串行流水线（pipeline）**，不是并行发给 N 个副本：

1. 客户端从 NameNode 拿到 3 个 DataNode，组成管道 `client → DN1 → DN2 → DN3`。
2. 数据切成 packet 沿管道**逐跳转发**：DN1 收到转给 DN2，DN2 转给 DN3。
3. ack 从管道末端**逆向回流**：DN3 ack 给 DN2，DN2 ack 给 DN1，DN1 ack 给客户端。关键在于——客户端的 `ResponseProcessor` 只有在**管道里每一个 DataNode 都对这个 packet 回了 SUCCESS**，才把它从 `ackQueue` 移除，视为已确认。
4. 这是**全员确认（all-of-N）**，不是多数派。只要有一个 DN 卡住，这个 packet 的 ack 就回不来，客户端的 `hflush`/`hsync` 就会阻塞——这正是 Pangu 要用 chasing 消灭的那种长尾。

**那 HDFS 怎么应对一个 DN 挂掉？** 不是靠"多数派提前返回"，而是靠 **pipeline recovery**（见 [DataStreamer.java:1675](hadoop-hdfs-project/hadoop-hdfs-client/src/main/java/org/apache/hadoop/hdfs/DataStreamer.java:1675) 的 `setupPipelineForAppendOrRecovery`）：客户端把故障 DN 从管道里摘掉，根据 replace-datanode 策略可能加一个新 DN（[DataStreamer.java:1526](hadoop-hdfs-project/hadoop-hdfs-client/src/main/java/org/apache/hadoop/hdfs/DataStreamer.java:1526) 的 `addDatanode2ExistingPipeline`），**提升 generation stamp**，然后用缩短后的管道继续写。注意：这个过程客户端是**要停下来重建管道的**，恢复期间写入是卡住的。

**close 文件时的"最小副本"放行**：文件 close 时，NameNode 的 `completeBlock` 要求最后一个 block 满足 `hasMinStorage`（[BlockManager.java:1272](hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/blockmanagement/BlockManager.java:1272)），阈值是 `dfs.namenode.replication.min`，**默认只有 1**。也就是说：只要 1 个副本持久化成功，文件就能成功 close，剩下的 2 个副本由 NameNode 的**副本监控线程在后台异步补齐**。

## 核心差异对照

| 维度 | Pangu Chasing | HDFS |
|---|---|---|
| 副本写入拓扑 | 并行发往 MaxCopy 个 chunkserver | 串行 pipeline，逐跳转发 |
| 写入途中的确认 | MinCopy 多数派成功即返回应用 | 每个 packet 等**管道全员** ack |
| 掉队副本去哪 | 留在**客户端内存**，等 t 再定夺 | 不存在"掉队"概念，卡住就触发管道恢复 |
| 故障时是否阻塞用户 | 否，已返回成功，后台处理 | 是，重建 pipeline 期间写入暂停 |
| "提前返回"发生在 | 每次写入途中（毫秒级 t 窗口） | 仅文件 close 一次，阈值默认 1 |
| 补副本的发起方 | 客户端通知 master，master 复制 | NameNode 后台副本监控自动补 |
| 安全性论证 | 2×MinCopy>MaxCopy + 内存第三份 | 多数派无关，靠 min.replication 兜底 |

## 几个值得强调的本质区别

**1. "等多数派" vs "等全员"是最根本的分歧。** Pangu 在写入进行中就只等 MinCopy，掉队的那个副本的延迟被彻底挡在用户视线之外。HDFS 在写入进行中坚持全员 ack——它靠 pipeline 的流水线转发让吞吐不差，但只要管道里有一个慢盘，`hflush` 的尾延迟就会被它拖住，没有机制让你"先返回、慢的那个慢慢来"。

**2. 掉队副本的归宿不同。** Pangu 把第三份数据**留在客户端内存**作为临时冗余，这是它敢提前返回的底气——内存里那份加上已落盘的两份，物理上仍是 3 份。HDFS 没有这个概念，缺的副本在 NameNode 侧的元数据里被标记为 under-replicated，数据来源是**已落盘的其他副本**，补齐期间真实副本数就是实打实地少（close 时可能只有 1 份），依赖后台复制的速度。

**3. 安全模型不同。** Pangu 用 `2×MinCopy > MaxCopy` 保证成功副本构成多数派、避免写入分裂，并用概率论证"内存第三份"让提前确认不增加丢数据风险。HDFS 的 min.replication 默认 1 其实是个相当激进的"提前放行"——理论上 close 后若那唯一副本的盘在后台复制完成前就坏了，数据就丢了。生产中通常把 `dfs.namenode.replication.min` 调到 2 来缓解，但它仍然只在 close 时生效，管不到写入途中的尾延迟。

**4. chasing 的 seal + retry 分级 vs HDFS 的粗粒度恢复。** Pangu 按"没写完的量和阈值 k 比较"决定是重试还是封存换副本，是细粒度的。HDFS 的 pipeline recovery 相对粗——摘节点、提 generation stamp、重建管道，没有"差一点就重试、差太多就换地方"这种分级,而且恢复动作本身在用户关键路径上。

## 为什么会有这种差异（根因）

HDFS 诞生于 HDD + 普通以太网时代，设计目标是**大吞吐、顺序写、容忍较高延迟**，pipeline 全员 ack 在那个场景下副作用不明显。Pangu 2.0 面对的是 **NVMe SSD + RDMA** 的微秒级世界，要保毫秒级 P999，长尾里任何一个慢副本都致命，所以它必须把"等最慢副本"从关键路径上彻底拿掉——chasing、backup read、blacklisting 都是同一个思路的产物。这也呼应了你之前问的 USSOS：Pangu 整条链路都在为"消灭长尾"重新设计，而 HDFS 的写入模型是另一个时代的产物。

需要我进一步看这个 bilibili fork 对 pipeline recovery 或 min.replication 有没有做定制改动（比如调整默认值、加 chasing-like 的提前返回），还是继续讲 Pangu 的其他机制？

## 用户

目前那些主流的存储使用的是这种等多数派

## Claude Code

主流存储里"等多数派"其实分成好几种不同流派,它们都满足"不等全部、只等一个法定数(quorum)就返回",但机制和定位差别很大。下面按流派梳理,并指出哪些和 Pangu chasing 最像。注意这些是我依据知识回答的架构常识,非时效性信息。

## 一、共识协议的多数派(Raft / Paxos / Zab)

这是最严格意义的"等多数派"——写入要被 **N 个副本里的 ⌊N/2⌋+1 个**持久化(或写进日志)才算提交,正好对应 Pangu 的 `2×MinCopy > MaxCopy`(多数派条件)。

- **ZooKeeper**(Zab)、**etcd / Consul**(Raft):协调和元数据服务,写要过半节点。
- **Spanner、CockroachDB、TiKV/TiDB、YugabyteDB**:NewSQL,数据按 range/tablet 分片,每片一个 Raft/Paxos 组,写过半 replica 提交。
- **MongoDB**:`writeConcern: "majority"` 就是显式要求多数派确认。
- **Kafka(KRaft 模式)**:控制器元数据用 Raft。

这类系统的多数派是为了**强一致 + 自动选主容错**,代价是必须有过半存活。它和 Pangu 的区别在于:Pangu 的 MinCopy 多数派只是"提前返回"的触发条件,掉队副本留在客户端内存里异步追,而不是靠共识日志。

## 二、Dynamo 风格的可调 quorum(R + W > N)

这是 NoSQL 的经典模型,W(写法定数)和 R(读法定数)可配,只要 `R + W > N` 就能读到最新写。

- **Amazon DynamoDB**(及其鼻祖 Dynamo 论文)
- **Apache Cassandra**:一致性级别 `QUORUM`/`LOCAL_QUORUM` 就是写过半。
- **Riak、Voldemort**:同源设计。

它和严格共识的差别是允许 **sloppy quorum**(临时副本顶替故障节点)和最终一致,灵活性高,一致性可按业务调。

## 三、存储层的 M-of-N quorum —— 和 Pangu 最神似的

- **Amazon Aurora**:日志写 **6 个副本(跨 3 AZ),4/6 成功即确认写**,读 3/6。这是"存储服务内部的多数派",思路和 Pangu 高度一致——用冗余副本数挡住最慢的那一两个。
- **Apache Kafka(ISR 模型)**:`acks=all` + `min.insync.replicas=2`、副本数=3,等价于 **MinCopy=2 / MaxCopy=3**。这几乎就是 Pangu chasing 参数的 Kafka 版——只要 ISR 里够 min 个副本确认就返回,落后的 follower 后台追(但 Kafka 没有"留在 producer 内存里"这一手,落后 follower 直接被踢出 ISR)。

这一档和 Pangu chasing 的内核思想最接近:**用副本冗余度换尾延迟,不等最慢副本**。

## 对照:坚持"等全员"的一派

和你上一轮看的 HDFS 同属此类,写入途中要等**所有活着的副本**确认,没有多数派提前返回:

- **HDFS**:pipeline 全员 ack,`dfs.namenode.replication.min` 只在 close 时生效(我们已对过代码 [BlockManager.java:1272](hadoop-hdfs-project/hadoop-hdfs/src/main/java/org/apache/hadoop/hdfs/server/blockmanagement/BlockManager.java:1272))。
- **GFS**:primary 推给所有 replica,全部 ack 才返回。
- **Ceph(RADOS)**:主副本写全部 replica 后才 ack,`min_size` 只是能继续服务的副本数下限,不是"写够 min 就返回"。

## 小结

严格意义的多数派(Raft/Paxos)在**元数据和 NewSQL** 里是主流;Dynamo 风格 quorum 在 **NoSQL**(Cassandra/Dynamo)里是主流;而和 Pangu chasing 真正同款的"**M-of-N 早确认 + 落后副本后台补齐**",最典型的是 **Aurora(4/6)和 Kafka ISR(min.insync.replicas)**。至于 HDFS、GFS、Ceph 这类大吞吐文件/块存储,反而坚持写入途中等全员——因为它们诞生于对尾延迟不敏感的 HDD 时代,这也正是 Pangu 2.0 要用 chasing 改掉的东西。

有一点值得点明:Pangu chasing 严格说不只是"等多数派",它比纯 quorum 多了"**把第三份数据扣在客户端内存里当临时冗余**"这步,所以它敢在只落盘 2 份时就返回却不降低可靠性——这是上面所有 quorum 系统都没有的独特设计。
