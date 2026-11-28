# 超越容量：阿里巴巴 Pangu 面向性能的演进

> **完整中文翻译**  
> 会议：21st USENIX Conference on File and Storage Technologies（FAST 2023）  
> 原文 PDF：[FAST_2023_070_More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf](<../papers/usenix/FAST/2023/FAST_2023_070_More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf>)  
> 说明：按原文章节完整翻译，保留图表、实验数据和参考文献。

Qiang Li⋄, Qiao Xiang†, Yuxin Wang†⋄, Haohao Song†⋄, Ridi Wen†⋄,
Wenhui Yao⋄, Yuanyuan Dong⋄, Shuqi Zhao⋄, Shuo Huang⋄, Zhaosheng Zhu⋄,
Huayong Wang⋄, Shanyang Liu⋄, Lulu Chen⋄, Zhiwu Wu⋄, Haonan Qiu⋄, Derui Liu⋄,
Gexiao Tian⋄, Chao Han⋄, Shaozong Liu⋄, Yaohui Wu⋄, Zicheng Luo⋄,
Yuchao Shao⋄, Junping Wu⋄, Zheng Cao⋄, Zhongjie Wu⋄, Jiaji Zhu⋄, Jinbo Wu⋄,
Jiwu Shu†, Jiesheng Wu⋄

⋄阿里巴巴集团，†厦门大学

## 摘要

本文介绍 Pangu 存储系统如何随着硬件技术和业务模式持续演进，以 100 微秒级的 I/O 延迟提供高性能、高可靠的存储服务。Pangu 的演进包含两个阶段。在第一阶段，Pangu 顺应固态硬盘（SSD）存储和远程直接内存访问（RDMA）网络技术的出现，通过革新文件系统并设计用户态存储操作系统，显著降低了 I/O 延迟，同时提供高吞吐和高 IOPS。在第二阶段，Pangu 从面向容量的存储提供者演进为面向性能的存储提供者。为适应这一业务模式变化，Pangu 将基础设施升级为具有更大 SSD 容量和从 25 Gbps 提升到 100 Gbps 的 RDMA 带宽的存储服务器。它引入了一系列关键设计，包括降低流量放大、远程直接缓存访问以及 CPU 计算卸载，以确保 Pangu 充分获取硬件升级带来的性能提升。除技术创新外，我们还分享了 Pangu 演进过程中的运维经验，并讨论了由此得到的重要教训。

## 1 引言

自阿里巴巴于 2009 年开始开发和部署 Pangu 存储系统以来，Pangu 一直作为阿里巴巴集团和阿里云的统一存储平台。它为阿里巴巴的核心业务（例如淘宝、天猫、蚂蚁金服和阿里妈妈）提供可扩展、高性能且可靠的存储服务。许多云服务，例如弹性块存储（EBS）[1]、对象存储服务（OSS）[2]、网络附加存储（NAS）[3]、PolarDB [4] 和 MaxCompute [5]，都构建在 Pangu 之上。经过十余年发展，Pangu 已成为容量达到艾字节（exabytes）规模、管理数万亿文件的全球性存储系统。

**Pangu 1.0：面向容量的存储服务供给。** Pangu 的开发和部署经历了两代。Pangu 1.0 的时间跨度为 2009 年至 2015 年。它设计在由配备商用 CPU 和硬盘驱动器（HDD，具有毫秒级 I/O 延迟）的服务器以及 Gbps 级数据中心网络组成的基础设施之上。Pangu 1.0 设计了基于 Linux Ext4 [6] 和内核态 TCP [7] 的分布式内核态文件系统，并根据不同存储服务的需要逐步增加了对多种文件类型（例如 TempFile、LogFile 和随机访问文件）的支持。这一时期与云计算的早期阶段重叠。尽管 Pangu 1.0 的性能（即吞吐和 I/O 延迟）已经达到 HDD 和 Gbps 级网络的极限，但客户主要关注的是获得大容量空间来存储数据，而不是高性能。

**新的硬件技术需要新的设计。** 自 2015 年起，我们开始设计和开发 Pangu 2.0，以顺应新兴的 SSD 和 RDMA 技术。Pangu 2.0 的目标是以 100 微秒级的 I/O 延迟提供高性能存储服务。尽管 SSD 和 RDMA 可以在存储和网络中实现高性能、低延迟的 I/O，但我们观察到：(1) Pangu 1.0 中使用的多种文件类型，特别是允许随机访问的文件类型，在 SSD 上表现不佳，而 SSD 在顺序操作上可以实现高吞吐和高 IOPS；(2) 由于数据拷贝和频繁中断，内核态软件栈无法跟上 SSD 和 RDMA 的高 IOPS 和低 I/O 延迟；(3) 从以服务器为中心的数据中心架构向资源解耦的数据中心架构转变，为实现低 I/O 延迟带来了额外挑战。

**Pangu 2.0 第一阶段：通过文件系统重构和用户态存储操作系统拥抱 SSD 与 RDMA。** 为实现高性能和低延迟 I/O，在这一阶段，Pangu 2.0 首先在其文件系统的关键组件中提出了新设计。为简化整体系统的开发和管理，它设计了一个统一的、仅追加的持久化层。它还引入了自包含的数据块布局，以降低文件写操作的 I/O 延迟。其次，Pangu 2.0 设计了用户态存储操作系统（USSOS）。USSOS 使用运行至完成（run-to-completion）线程模型，实现用户态存储栈与用户态网络栈之间的高效协作。它还提出了一种用户态调度机制，用于高效的 CPU 和内存资源分配。第三，Pangu 2.0 部署了在动态环境下提供 SLA 保证的机制。借助这些创新，Pangu 2.0 在第一阶段实现了毫秒级的 P999 I/O 延迟。

**Pangu 2.0 第二阶段：通过基础设施升级以及突破网络/内存/CPU 瓶颈，适应面向性能的业务模式。** 自 2018 年起，Pangu 逐步将业务模式从面向容量转变为面向性能。这是因为企业越来越多地将业务迁移到阿里云，并且对存储性能和延迟有着严格要求。2020 年新冠疫情爆发后，这一转变进一步加快。为适应业务模式变化和客户群的快速扩张，Pangu 2.0 需要持续升级基础设施。

沿着基于 Clos 的拓扑（例如 FatTree [8]）使用原有服务器和交换机扩展基础设施，在许多方面都不经济，包括更高的总拥有成本（例如机架空间、电力、制冷和人力）以及更高的环境成本（例如更高的碳排放率）。因此，Pangu 开发了自研的高容量存储服务器（每台服务器 96 TB SSD），并将网络带宽从 25 Gbps 升级到 100 Gbps。

为充分获取这些升级带来的性能提升，Pangu 2.0 提出了一系列技术，以应对网络、内存和 CPU 的性能瓶颈，并充分利用其海量资源。具体而言，Pangu 2.0 通过降低网络流量放大比并动态调整不同流量的优先级来优化网络带宽。它通过提出远程直接缓存访问（RDCA）来应对内存瓶颈。它通过消除数据（反）序列化的数据税，并引入 CPU 等待指令来同步超线程，从而解决 CPU 瓶颈。

**生产环境中的高性能。** 到第一阶段结束时，Pangu 2.0 已成功支持具有 100 微秒级 I/O 延迟和 1M IOPS 的弹性 SSD 块存储服务。在 2018 年阿里巴巴双 11 期间，Pangu 2.0 以 280 微秒的延迟支持阿里巴巴数据库服务。对于 OTS 存储服务 [9]，在相同硬件下，Pangu 2.0 中的 I/O 延迟比 Pangu 1.0 低一个数量级。对于写密集型服务（例如 EBS 云盘），P999 I/O 延迟低于 1 ms。对于读密集型服务（例如在线搜索），P999 I/O 延迟低于 11 ms。

在第二阶段，通过将网络从 2×25 Gbps 升级到 2×100 Gbps，并突破网络、内存和 CPU 的瓶颈，每台泰山存储服务器的归一化有效吞吐提高了 6.1 倍。

## 2 背景

### 2.1 Pangu 概述

Pangu 是一个大规模分布式存储系统。它由 Pangu Core、Pangu Service 和 Pangu Monitoring System 组成（图 1）。Pangu Core 由客户端、master 和数据块服务器组成，并提供仅追加的持久化语义。客户端向 Pangu 云存储服务（例如 EBS 和 OSS）提供 SDK，负责接收来自这些服务的文件请求，并与 master 和数据块服务器通信以完成这些请求。与其他分布式文件系统（例如 Tectonic [10] 和 Colossus [11]）类似，Pangu 中的客户端是重量级的，并在副本管理、SLA 保证和数据一致性管理中发挥关键作用。

![图 1](assets/PanguMoreThanCapacity/figure-01.png)

**图 1：** Pangu 的架构。

master 管理 Pangu 中的所有元数据，并使用基于 Raft 的协议维护元数据一致性 [12]。为实现更好的水平可扩展性和可扩展能力（例如数千亿个文件），Pangu master 将单体元数据服务分解为两个独立服务：命名空间服务和流元数据服务，其中流（stream）是一组数据块的抽象。这两个服务首先按目录树对元数据进行分区以实现元数据局部性，然后使用哈希进一步划分这些分组以实现良好的负载均衡 [13]。命名空间服务提供文件信息（例如目录树和命名空间），而流元数据服务提供从文件到数据块的映射（即数据块的位置）。

数据块服务器以数据块为单位存储数据，并配备定制的用户态存储文件系统（USSFS）。USSFS 为不同硬件提供高性能的仅追加存储引擎（例如用于 HM-SMR 驱动器的 SMRSTORE [14]）。在早期（即 Pangu 2.0 第一阶段），每个文件以三副本形式存储在数据块服务器中，之后由垃圾回收 worker（GCWorker）执行垃圾回收，并使用纠删码（EC）存储文件。在 Pangu 2.0 第二阶段，我们在关键业务（例如 EBS）中逐步用 EC 替代三副本，以减少 Pangu 中的流量放大（§4.1.2）。

在 Pangu Core 之上，Pangu Service 通过面向云原生场景的文件系统（即 Fisc [15]）提供传统云存储服务（例如 EBS、OSS 和 NAS）以及云原生存储服务。Pangu Monitoring System（例如 Perseus [16]）向 Pangu Core 和 Pangu Service 提供实时监控和 AI 辅助的根因分析服务。Pangu Core、Pangu Service 和 Pangu Monitoring System 的基础设施通过高速网络互连 [17,18]。

### 2.2 Pangu 2.0 的设计目标

为应对硬件技术的出现和业务模式的转变，Pangu 2.0 旨在实现以下目标：

- **低延迟**：Pangu 2.0 旨在利用 SSD 和 RDMA 的低延迟特性，在计算存储分离架构中达到平均 100 微秒级的 I/O 延迟，并在网络流量抖动和服务器故障等环境动态变化下仍提供毫秒级的 P999 SLA。
- **高吞吐**：Pangu 2.0 旨在使存储服务器上的有效吞吐接近其容量。
- **对所有服务提供统一的高性能支持**：Pangu 2.0 旨在为运行在其上的所有服务（例如在线搜索、数据流分析、EBS、OSS 和数据库）提供统一的高性能支持。

### 2.3 相关工作

已经设计并部署了许多分布式存储系统 [10, 19–21]。其中一些是开源系统（例如 HDFS [20] 和 Ceph [22]），另一些是不同行业组织使用的专有系统（例如 GFS [19]、Tectonic [10] 和 AWS [23]）。

Pangu 是阿里巴巴集团的专有存储系统。它为阿里巴巴的核心业务和阿里云提供存储基础设施支持。过去几年中，我们分享了在 Pangu 不同方面的经验，例如 RDMA 的大规模部署 [17]、面向横向扩展云存储服务的键值引擎 [24]、面向 EBS 存储服务的网络与存储软件栈协同设计 [18]，以及命名空间元数据服务的一些关键设计 [13]。本文重点介绍我们在以下方面的经验：为应对硬件技术的出现和 Pangu 业务模式的转变，演进 Pangu 以提供统一的低延迟、高吞吐存储服务，支持阿里巴巴的所有业务和阿里云。

## 3 第一阶段：拥抱 SSD 与 RDMA

本节介绍 Pangu 如何拥抱 SSD 和 RDMA 的出现，以低 I/O 延迟提供高性能、高可靠的存储服务。与 HDD 和 TCP 相比，SSD 和 RDMA 技术分别显著降低了存储和网络中的 I/O 延迟。然而，将这两种技术集成到 Pangu 这样一个具有成熟架构的大型分布式存储系统中并非没有挑战。为此，Pangu 在其文件系统的关键组件中引入了一系列新设计（§3.1），并开发了用户态存储操作系统（§3.2），以 100 微秒级的 I/O 延迟实现高吞吐、高 IOPS 的性能。它还部署了新颖的机制，在动态环境（例如慢节点以及瞬时/永久故障）下提供此类 SLA 保证（§3.3）。

![图 2](assets/PanguMoreThanCapacity/figure-02.png)

**图 2：** 各类业务基于统一的持久化层。

### 3.1 仅追加文件系统

如图 1 所示，Pangu 的核心基础层由 master、数据块服务器和客户端组成。Pangu 首先引入了一个统一的、仅追加的持久化层，并提供名为 FlatLogFile 的仅追加接口，以简化其架构（§3.1.1）。FlatLogFile 对具有高吞吐和低延迟的 SSD 很友好。随后，Pangu 采用多种设计来提升其性能。具体而言，Pangu 客户端是重量级的，以满足不同存储服务的需求（§3.1.2）。基于 FlatLogFile，Pangu 采用仅追加的数据块，并使用自包含的数据块布局在数据块服务器上管理数据块（§3.1.3）。Pangu 在 master 上实现分布式元数据管理，以实现高效的元数据操作（§3.1.4）。

#### 3.1.1 统一的、仅追加的持久化层

Pangu 的持久化层向所有 Pangu 存储服务（例如 EBS、OSS 和 NAS）提供接口。在 Pangu 的早期开发中，持久化层向不同存储服务提供不同接口。例如，它向低延迟 NAS 服务提供 LogFile 接口，向高吞吐 MaxCompute 数据分析服务提供 TempFile 接口。然而，这种设计带来了大量的开发和管理复杂性。具体而言，对于每个存储服务，Pangu 开发者都必须设计和实现一个新接口。这是一个复杂、劳动密集且容易出错的过程。

为简化 Pangu 的开发和管理，并确保所有存储服务都能在 SSD 上实现高性能、低延迟的 I/O，受计算机网络分层架构的启发，Pangu 引入了一种名为 FlatLogFile 的统一文件类型（图 2）。具体而言，FlatLogFile 具有仅追加语义，上层服务（例如 OSS）可以配备类似键值（key-value）的映射来更新其数据，并配备垃圾回收机制来压缩其历史数据。FlatLogFile 为存储服务执行数据操作提供了一个简单、统一的接口。此外，Pangu 开发者必须确保通过 FlatLogFile 执行的数据操作，尤其是写操作，能够在存储介质上高效、可靠地执行。因此，存储服务的所有升级和变更对 Pangu 开发者都是透明的，从而大幅简化了 Pangu 的开发和管理。

![图 3](assets/PanguMoreThanCapacity/figure-03.png)

**图 3：** 自包含的数据块布局。

在底层，我们观察到，由于存储单元和闪存事务层的固有特性，SSD 在顺序操作上可以实现高吞吐和高 IOPS。为确保通过 FlatLogFile 执行的数据操作能够在 SSD 上高效执行，我们将 FlatLogFile 上的顺序操作进行对齐，以实现高性能。

#### 3.1.2 重量级客户端

我们将 Pangu 客户端设计为重量级客户端。它负责与数据块服务器进行数据操作，以及与 master 进行元数据信息检索和更新。在从 master 获取数据块信息后，Pangu 客户端负责相应的复制协议和 EC 协议。客户端配备了重试机制（例如 §3.3 中的备份读），以应对 Pangu 中的偶发抖动（例如网络丢包），从而改善 I/O SLA。它还部署了探测机制，定期从 master 获取最新的数据块服务器状态，并评估数据块服务器的服务质量。与 Facebook Tectonic 文件系统 [10] 的客户端类似，Pangu 客户端可以选择合适的写或读参数，以满足不同存储服务（例如 EBS 和 OSS）的特定需求。

#### 3.1.3 仅追加的数据块管理

典型文件系统（例如 Ext4 [6]）以块为单位存储文件。文件及其元数据会分别通过两次 SSD 写操作写入存储介质。这不仅增加了文件写延迟，还缩短了 SSD 的寿命。因此，在 Pangu 2.0 中采用这种设计会导致文件访问的高延迟，并带来高昂的硬件更换成本。

为解决这一问题，Pangu 选择在数据块服务器上以数据块为单位存储文件，这些数据块基于 FlatLogFile 具有仅追加语义，并设计了自包含的数据块布局，其中每个数据块同时存储数据及其自身元数据。因此，一个数据块可以通过一次操作而不是两次操作写入存储介质，从而大幅降低写延迟并延长存储介质的寿命。图 3 展示了数据块的布局。一个数据块包含多个扇区单元，其中每个扇区单元包含 3 个元素：数据、填充和页脚。页脚存储数据块元数据，例如数据块 ID、数据块长度和 CRC 校验和。

自包含的数据块布局还使数据块服务器能够自行从故障中恢复。具体而言，当客户端向存储介质写入连续的自包含数据块时，数据块服务器在内存中存储这些数据块元数据的副本，并定期将该信息的检查点写入存储介质。当发生故障并导致一些未完成的写操作时，数据块服务器从检查点加载元数据，并将其与数据块中的元数据进行比较。如果出现差异，数据块服务器检查数据块的 CRC，以恢复到最新的正确状态。

#### 3.1.4 元数据操作优化

Pangu master 提供两种元数据服务：命名空间服务负责目录树和文件管理，流服务负责数据块信息。流是一组数据块的抽象。同一流中的数据块属于同一文件。这两种服务都采用分布式架构以获得更好的可扩展性。它们在划分元数据时同时考虑元数据局部性和负载均衡（即先按目录树分区，再按哈希分区）。我们设计了多种机制来优化元数据操作的效率。

**并行元数据处理。** 命名空间服务和流服务都采用并行化处理（例如 InfiniFS [13]），以满足元数据访问的低延迟要求。具体而言，Pangu 使用哈希算法将高度内聚的元数据映射到不同的元数据服务器。它还使用一种新的数据结构，支持可预测的目录 ID，并允许客户端高效地并行执行路径解析。

我们还引入了若干技术来加速客户端从流服务获取数据块信息。

**变长的大数据块。** Pangu 2.0 选择使用大数据块。这一决定有三个好处。它减少了元数据数量。它避免了客户端频繁请求数据块所造成的不必要 I/O 延迟。它还有助于延长 SSD 的寿命。然而，简单地增大块大小会增加碎片化风险。因此，我们引入变长数据块（例如大小范围为 1 MB 到 2 GB）。例如，EBS 服务的数据块大小 95% 分位数为 64 MB，99% 分位数为 286.4 MB。变长数据块降低了碎片化概率，并保持了与 Pangu 1.0 的兼容性。

**在客户端缓存数据块信息。** 每个客户端维护一个本地元数据缓存池，以减少元数据查询请求的数量。该缓存池使用基于 LRU 的机制进行更新。当应用想要访问数据时，客户端首先查询其元数据缓存。在以下情况下，它会向 master 发出新请求以获取最新元数据：(1) 缓存未命中；或 (2) 缓存命中，但响应请求时相应数据块服务器通知客户端其缓存元数据已过期（例如由于副本迁移）。

**数据块信息请求批处理。** 我们让每个客户端在短时间间隔内聚合多个数据块信息请求，并将它们批量发送给 master，以提高查询效率。master 并行处理批量请求，聚合结果并将其发送回客户端。客户端将结果拆分，并分派给相应的应用。

**推测式数据块信息预取。** 我们设计了一种贪心的概率预取机制，以减少数据块信息请求的数量。当 master 收到读请求时，它们向客户端返回相关数据块的元数据以及其他数据块的元数据。当 master 收到写请求时，它们返回比客户端请求更多的可用数据块。这样，如果客户端遇到写异常，就可以切换数据块而无需请求新的数据块。

**数据捎带以减少一次 RTT。** 受 QUIC [25] 和 HTTP3 [26] 启发，我们使用数据捎带来改善写延迟。具体而言，客户端从 master 检索到数据块地址后，将数据块创建请求和要写入的数据合并为一个请求，并发送给数据块服务器。因此，我们能够将写延迟减少一个 RTT。

### 3.2 数据块服务器 USSOS

在 Pangu 中，数据块服务器负责执行所有数据操作。因此，必须仔细设计运行时操作系统，以确保数据操作能够以低延迟和高吞吐完成。随着高速网络技术和存储介质的兴起，坚持让数据操作经过内核态的传统设计是低效的。特别是，这不仅会带来消耗 CPU 资源的频繁系统中断，还会造成用户空间与内核空间之间不必要的数据复制。

为应对这些问题，我们采用内核旁路设计，为数据块服务器开发高性能用户态存储操作系统 [17]，提供统一的用户态存储软件平台。除了在 USSOS 中实现设备管理和运行至完成线程模型 [17, 18] 外，Pangu 还实现了用户级内存管理（§3.2.1）、轻量级用户态调度策略（§3.2.2），以及面向 SSD 的定制高性能仅追加用户态存储文件系统（USSFS）（§3.2.3）。

#### 3.2.1 用户级内存管理

数据块服务器 USSOS 构建在现有用户态技术之上（例如网络栈中的 RDMA、存储栈中的 DPDK [27] 和 SPDK [28]）。但我们更进一步，统一了这两个栈，以进一步降低延迟并提升数据操作的性能。首先，我们利用运行至完成线程模型。在传统的流水线线程模型中，请求被分解为各个阶段，每个阶段运行在一个线程上。相比之下，在 USSOS 中，请求在运行至完成模型下从头到尾在一个线程上运行，从而减少了上下文切换、线程间通信和线程间同步带来的开销。其次，线程申请大页（huge-page）内存空间，作为网络栈和存储栈之间的共享内存。具体而言，从网络接收的数据可以使用 RDMA 协议存储在该共享大页内存中。在发送大页内存的元数据（例如其地址和大小）之后，数据可以通过 SPDK 帧直接从大页内存写入存储介质。这样，我们在数据传输和存储过程中实现了网络栈与存储栈之间的零拷贝。此外，通过用于 I/O 数据的用户级共享大页内存，不同角色（例如数据块服务器和垃圾回收 worker）之间的数据传输操作也可以实现零拷贝。

#### 3.2.2 用户态调度机制

在真实生产环境中，我们遇到过任务调度等问题带来的性能故障。这里，我们介绍 USSOS 中优化 CPU 调度的三个关键设计，以提升 Pangu 的性能。

**防止一个任务阻塞后续任务。** 如 §3.2.1 所述，运行至完成线程模型通过使用共享大页内存，帮助实现用户态网络栈与存储栈之间的零拷贝。然而，每台数据块服务器的工作线程数量是固定的。新请求会根据请求中文件的哈希值被分派到某个工作线程。分配到同一工作线程的请求按先来先服务顺序执行。因此，对于一个请求，如果其中一个任务耗时过长（例如表查找、表搜索、遍历、内存分配、监控和统计），它就会占用资源并阻塞后续任务。这一问题会降低该请求的性能，并使其他请求处于饥饿状态。为解决这个问题，我们针对不同场景采取不同措施。对于重任务，Pangu 引入心跳机制来监控任务执行时间并设置告警。如果一个任务耗尽时间片，它会被放入后台线程，从而从关键路径中移除。对于系统开销，Pangu 使用 TCMalloc 的缓存 [29]，使高频操作可以在缓存中完成。

**优先级调度以保证高 QoS。** Pangu 为不同请求分配不同的 QoS 目标（例如用户请求被分配高优先级目标，而 GC 请求被分配低优先级目标）。然而，一个具有低优先级目标的请求可能会阻塞一个稍后到达并被分配到同一工作线程的高优先级请求。因此，很难保证具有更高 QoS 目标的请求总能获得更高优先级。为解决这个问题，USSOS 创建优先级队列。然后，任务可以根据其 QoS 目标放入相应的优先级队列。

**轮询与事件驱动切换（NAPI）。** USSOS 采用轮询模式与事件驱动模式之间的切换机制，以低 CPU 利用率降低海量中断处理的开销 [30]。具体而言，网卡提供一个由应用监控的 fd，并通过 fd 事件通知应用数据到达。应用默认处于事件驱动模式。当它们收到来自网卡的通知时，进入轮询模式。如果一段时间内没有收到任何 I/O 请求，它们会切回事件驱动模式并通知网卡。

#### 3.2.3 仅追加 USSFS

以前的文件系统（例如 Ext4）无法充分利用仅追加的 FlatLogFile（§3.1.1）以及具有高吞吐和低延迟的 SSD。因此，Pangu 更进一步，定制了 USSFS，这是一个紧凑且高性能的用户态存储文件系统。

借助 FlatLogFile 的仅追加语义，USSFS 支持仅追加写，并提供一组基于数据块的语义，例如 open、close、seal、format、read 和 append，而不是像 Ext4 那样的标准 POSIX 语义。在此基础上，它支持仅追加顺序写，充分利用 SSD 对顺序写友好的特性，并支持对已成功写入数据的随机读。同时，USSFS 采用不同机制来最大化 SSD 的性能。首先，它可以充分利用自包含数据块布局（§3.1.3），在不使用页缓存和日志等机制的情况下显著减少数据操作次数。其次，它不像 Ext4 那样在 inode 与文件目录之间建立层次关系。对文件的所有操作都记录到日志文件中。挂载文件系统时，可以通过重放日志重建相应元数据。第三，我们使用轮询模式而不是像 Ext4 那样的中断通知机制，以最大化 SSD 的性能。此外，考虑到单个 SSD 节点的容量可达数十甚至数百 TB，而数据块大小通常为 64 MB，我们将 USSFS 中的最小空间分配粒度设置为 1 MB。这一选择同时考虑了空间管理元数据所用内存的大小和 SSD 空间利用率。

### 3.3 高性能 SLA 保证

Pangu 引入多种机制，在故障场景下提供高性能和毫秒级 P999 SLA 保证 [31]。Chasing 应对异常抖动（例如网络闪断和网络 incast 导致的数据包重传）。在这些场景中，集群运行环境出现异常，但系统可以在短时间内自动恢复到正常状态。不停写（non-stop write）针对不可用的数据块。备份读在读取请求无法在限定时间内返回时降低延迟。黑名单隔离提供劣质服务或发生故障的数据块服务器。

**Chasing。** 我们设计该机制以降低系统抖动对写延迟的影响。它允许客户端在 MaxCopy 个副本中有 MinCopy 个成功写入数据块服务器时向应用返回成功，其中 2 × MinCopy > MaxCopy。图 4 说明了 MaxCopy = 3、MinCopy = 2 时 chasing 的工作方式。假设应用要求客户端将数据 [1,2,3] 写入 3 个数据块副本。在时刻 T，数据块服务器 1 和 2 向客户端的写操作返回成功，但数据块服务器 3 尚未返回。客户端向应用返回成功。但它将该数据块保留在内存中，并再等待一段时间 t，这是一个经验性的毫秒级阈值。如果数据块服务器 3 在 T + t 之前向客户端返回成功，客户端就从内存中释放该数据块。如果数据块服务器 3 未完成写入，但未完成部分小于经验阈值 k，客户端就向数据块服务器 3 发起重试。如果未完成部分大于 k，客户端将在数据块服务器 3 上封存（seal）该数据块，使该数据块不再有后续追加操作。随后，客户端通知 master，master 将从数据块服务器 1 或 2 上的不同数据块复制数据，以确保最终总共有 3 个副本。

![图 4](assets/PanguMoreThanCapacity/figure-04.png)

**图 4：** MaxCopy = 3、MinCopy = 2 时 chasing 的示例。

我们的分析表明，在仔细选择 t 和 k 的情况下，chasing 可以显著降低写尾延迟，而不会增加数据丢失风险。具体而言，以 MaxCopy = 3 为例，在两个副本成功写入数据块服务器后，系统中共有三个副本，其中第三个副本位于客户端内存中。在 [T, T + t] 期间，只有当两个数据块服务器副本的 SSD 损坏，并且客户端内存中的最后一个副本也失效或集群断电时，才会发生数据丢失。由于 SSD 的年故障率（即约 1.5% [32–37]）和服务器的年停机率（即低于 2% [38,39]）接近，因此在两个副本成功写入且第三个副本处于 chasing 状态时发生数据丢失的概率，与三个副本全部成功写入时大致相同。Pangu 部署 chasing 已超过十年，从未经历过由 chasing 导致的数据丢失。近期研究也开始研究这种提前写确认机制 [40–42]。

**不停写。** 我们设计该机制以在数据块写入失败时降低写延迟。当故障发生时，客户端封存该数据块，并向 master 报告成功写入的数据长度。然后，它使用新的数据块继续写入未完成的数据。如果写入已封存数据块的数据损坏，我们使用其他副本在后台流量中复制一份该数据到新数据块。如果没有可用副本，客户端会将该数据再次写入新数据块。

**备份读。** 为降低动态环境下的读延迟，客户端在收到先前发送的读请求响应之前，会向其他数据块服务器发送额外的备份读请求。该机制有两个关键参数：发送备份读请求的数量和等待时间。为此，Pangu 计算不同磁盘类型和 I/O 大小的延迟，并利用该信息动态调整发送备份读请求的时间。它还限制备份读请求的数量，以控制系统负载。

**黑名单。** 为避免向服务质量差的数据块服务器发送 I/O 请求，Pangu 引入两种黑名单：确定性黑名单和非确定性黑名单。当 Pangu 判定某台数据块服务器不可服务（例如某台数据块服务器的 SSD 损坏）时，该服务器将被加入确定性黑名单。如果某台数据块服务器可以提供正常服务，但其延迟超过某个阈值，则它将以随服务延迟增加而增大的概率被加入非确定性黑名单。如果该服务器的延迟超过所有服务器延迟中位数的数倍，则它以概率 1 被直接加入非确定性黑名单。为将服务器从这些黑名单中释放，客户端会定期（例如每秒）向这些服务器发送 I/O 探测。如果确定性黑名单中的某台服务器成功返回该请求的响应，它将被移出该黑名单。对于非确定性黑名单中的服务器，Pangu 根据收到该请求响应所花费的时间决定是否将该服务器从黑名单中移除。

Pangu 限制黑名单中服务器的总数，以确保系统可用性。对于每台服务器，它引入一个加入/移出黑名单的宽限期，以维持系统稳定性。此外，由于 TCP 和 RDMA 链路中发生故障的服务器可能不同，Pangu 分别为 TCP 和 RDMA 链路维护独立的黑名单，并在两条链路上进行 I/O 探测以更新它们。

### 3.4 评估

图 5 展示了 2018 年双 11 期间，在每秒 550,000 笔交易的峰值下，数据库（DB）访问 Pangu 的延迟。这一峰值至少比非节日期间大一个数量级。该数据库由数百万个数据库（例如淘宝商家的数据库）组成，每个数据库包含数百万电商用户的数据。在此过程中，数据库需要为这些用户查询订单并记录交易。在这样的峰值交易率下，访问延迟低于 280 µs，这证明了 Pangu 2.0 的高性能。

![图 5](assets/PanguMoreThanCapacity/figure-05.png)

**图 5：** 2018 年双 11 期间数据库访问 Pangu 的平均延迟。

![图 6](assets/PanguMoreThanCapacity/figure-06.png)

**图 6：** 相同压力测试下，OTS 查询 Pangu 1.0 和 Pangu 2.0 的平均延迟。

图 6 展示了云产品 OTS [9] 在相同 SSD 和 25 Gbps 网络下查询的延迟。在相同查询压力下，从 Pangu 1.0 升级到 Pangu 2.0 后，查询延迟降低了近一个数量级。这主要归因于 Pangu 2.0 中读写操作的低延迟以及单线程处理能力的提升。

图 7 和图 8 展示了两类集群（在线 EBS 和在线搜索业务）在一个月内的平均延迟和长尾延迟。在线 EBS 是写密集型业务，其在线读写比接近 1:10，期望在写上实现高吞吐。如图 7 所示，其长尾延迟低于 1 ms。在线搜索业务主要服务于阿里巴巴电商的查询和推荐（例如在淘宝和天猫上搜索商品），期望在读上实现高吞吐。如图 8 所示，在一个月内读的长尾延迟低于 5 ms。结果表明，Pangu 2.0 对延迟 SLA 有良好的保证。

![图 7](assets/PanguMoreThanCapacity/figure-07.png)

**图 7：** EBS 业务的写延迟。

![图 8](assets/PanguMoreThanCapacity/figure-08.png)

**图 8：** 在线搜索业务的读延迟。

## 4 第二阶段：适应面向性能的业务模式

自 2018 年起，Pangu 逐步将其角色从面向容量的存储提供者转变为面向性能的提供者。这种业务模式的变化以及 Pangu 客户群的快速扩张，要求 Pangu 持续升级基础设施。然而，沿着基于 Clos 的拓扑使用原有服务器和交换机扩展基础设施，在许多方面都不经济，包括更高的财务和环境成本（例如更高的碳排放率）。因此，Pangu 开发了自研存储服务器泰山（Taishan）。一台泰山服务器配备 2×24 核 Skylake CPU、12×8 TB 商用 SSD、128 GB DDR 内存，以及 2 个双端口 100 Gbps 网卡。尽管我们目前可以继续增加其存储容量，但我们选择不这样做，以维持较高的写 IOPS/GB，从而满足面向性能的业务模式需求。借助 SSD 制造商所做的优化（例如缓存和通道），单台泰山服务器的 SSD 吞吐可以达到 20 GB/s 以上。


在上述如此高性能的存储服务器之上，很自然会观察到其他资源（例如网络、内存和 CPU）成为 Pangu 的性能瓶颈。因此，我们将 Pangu 的网络从 25 Gbps RDMA 升级到 100 Gbps。然而，与通常的认知相反，在这样升级后的基础设施中提供高性能、低延迟的 I/O 并非易事。这是因为新硬件在大规模部署时也会带来新的技术挑战。为此，我们提出并部署了一系列新颖技术，用以优化 Pangu 海量网络（§4.1）、内存（§4.2）和 CPU 资源（§4.3）的运作。

### 4.1 网络瓶颈

Pangu 从两个方面优化网络：网络带宽扩展（§4.1.1）与流量优化（§4.1.2）。

#### 4.1.1 带宽扩展

为了匹配单个存储节点上所有 SSD 的吞吐量，Pangu 将网络带宽从 25 Gbps 升级到 100 Gbps，以提升其网络能力。网络带宽扩展能否成功，取决于软件与硬件的改进。在硬件方面，Pangu 采用高性能的 NIC/RNIC、光模块（QSFP28 DAC、QSFP28 AOC、QSFP28 [43]）、单模/多模光纤以及高性能交换机。在网络软件栈方面，Pangu 首先采用无损 RDMA，并提出多种机制以实现大规模 RDMA 部署，例如当 RDMA 网络上出现过多暂停帧（pause frame）时，关闭 NIC 端口，或在短时间（例如数秒）内临时从 RDMA 切换到 TCP [17]。然而，这些机制无法处理基于暂停帧的流控所带来的其他问题（例如死锁 [44] 与队头阻塞 [45,46]）。因此，Pangu 升级到有损 RDMA，即禁用暂停帧，以规避这些问题并提升性能。关于这一带宽扩展的更多细节（例如我们如何解决异构网络硬件与软件之间的互操作性问题）可参见我们早期的论文 [17]。

#### 4.1.2 流量优化

除了提升网络能力，我们还通过降低流量放大比来应对网络瓶颈。具体而言，流量放大比定义为通过网络传输的数据量除以实际文件大小。以 EBS 服务的工作流为例（图 9）。首先，EBS 客户端向 Pangu 客户端发送一个文件（1x，步骤 (a)）。其次，Pangu 客户端将该文件传输到 3 个存储节点以写入 3 份副本（3x）。第三，垃圾回收工作线程（GCWorker）读取该文件（1x）并对其进行 GC。为便于阐述，我们忽略 GC 前后文件大小的变化。最后，该文件以 EC(8,3)（1.375x）的形式写回存储节点，这至少提供与 3 副本相同级别的容错能力，但占用更少的存储空间。因此，一次文件写入的流量放大比最高可达 6.375x（1x+3x+1x+1.375x）。换言之，在 100 Gbps 网络下，EBS 的最大数据访问带宽不足 16 Gbps。为应对高流量放大比限制 Pangu 服务能力的问题，我们引入两项优化：EC 与数据压缩。

![图 9](assets/PanguMoreThanCapacity/figure-09.png)

**图 9：** Pangu 通过 3 项技术优化网络流量：EC、压缩，以及后台流量与前台流量之间的平衡。我们所定义的文件完整生命周期如下。首先，业务客户端向 Pangu 客户端发送一个文件（步骤 a）。其次，Pangu 客户端以方式 b1 将文件写入 chunkserver（压缩后为 b2）。第三，GCWorker 以方式 c1 从 chunkserver 读取文件（客户端压缩后为 c2）并执行垃圾回收。最后，GCWorker 以方式 d1 写入文件（GCWorker 压缩后为 d2）。

图内标注：(a) 发送 1x；(b1) 1.5x；(b2) 0.5×1.5x（压缩后）；写 EC (4,2)；(c1) 1x；(c2) 0.5×1x（压缩后）；(d1)；(d2) 0.5×1.375x（压缩后）；写 EC (8,3) 1.375x。图中区分前台流量与后台流量，涉及业务客户端、Pangu 客户端、Chunkserver、GCWorker 与 SSD，并包含压缩、读取与 GC 操作。

**用 EC 替换 3 副本。** 用 EC 替换 3 副本机制，可以在保持良好容错水平的同时大幅降低网络流量放大比。仍以图 9 为例。若我们用 EC (4,2)（步骤 (b1)）替换 3 副本步骤，则网络流量放大比可从 6.375x 降至 4.875x，即步骤 (a)、(b1)、(c1) 与 (d1) 之和。

这一替换过程中出现了两个挑战。第一，用 EC 存储小文件代价高昂，因为对固定长度的数据执行 EC 需要大量零填充。我们引入多种机制来应对这种空间浪费，包括小写请求聚合，以及在 EC 与 3 副本之间动态切换。第二，计算 EC 会引入不可忽略的延迟。为此，Pangu 采用 Intel ISA-L [47]，相比 Jerasure [48]，它将计算 EC 的延迟降低了 2.5 到 3 倍。

**压缩 FlatLogFile。** 我们观察到 FlatLogFile 具有很高的冗余性。因此，Pangu 客户端与 GCWorker 都会在写入前压缩文件，以进一步减少流量（例如图 9 中的步骤 (b2) 与 (d2)）。我们选择 LZ4 算法 [49] 以实现高效的（解）压缩。Pangu 中的经验数据表明，平均压缩率可达 50%。因此，在上述示例中，步骤 (b2)、(c2) 与 (d2) 的流量放大比均可减半。其结果是，流量放大比可从 4.875x 进一步降至 2.9375x，即步骤 (a)、(b2)、(c2) 与 (d2) 之和。

**前台与后台流量之间的动态带宽分配。** 我们动态调整后台流量可用的网络带宽阈值。例如，如果整个存储集群中有足够的空闲空间，我们会临时降低该阈值，以限制后台流量（例如 GC 流量）的带宽，让前台流量使用更多带宽。对于淘宝，Pangu 在从白天到午夜的时间段设置较低的阈值，以应对大量前台访问请求。午夜之后，由于前台流量减少，Pangu 会提高该阈值。

### 4.2 内存瓶颈

Pangu 中根本的内存瓶颈，在于接收端主机中网络进程（即执行 DMA 操作的 NIC）与应用进程（例如数据拷贝、数据复制与垃圾回收）之间对内存带宽的高竞争。由于 NIC 无法获得足够的内存带宽，便会对 NIC 产生严重的 PCIe 背压。结果，NIC 缓冲区被在途数据包填满，最终丢弃溢出的数据包，触发网络中的拥塞控制机制，导致整体性能下降（即每台服务器网络吞吐下降 30%、延迟增加 5%–10%、IOPS 下降 10%）。这一现象并非 Pangu 独有。Google 最近也报告了该问题 [50]。

我们分三步应对这一内存带宽瓶颈。第一，我们向服务器增加更多小容量 DRAM，以充分利用内存通道。第二，我们将后台流量从 TCP 切换为 RDMA，以减少服务器的内存带宽消耗（§4.2.2）。第三，我们设计远程直接缓存访问（RDCA），将内存移出接收端主机的数据通路，让发送方直接访问接收方的缓存（§4.2.3）。

#### 4.2.1 增加小容量 DRAM

由于瓶颈在于内存带宽而非内存容量，我们向服务器增加更多小容量 DRAM（例如 16 GB），以充分利用内存通道并提升每台服务器的可用内存带宽。我们还启用非统一内存访问（NUMA），以避免跨 socket 的内存访问受限于超路径互连（ultra path interconnect）[51]。

#### 4.2.2 将后台流量从 TCP 迁移到 RDMA

在 25 Gbps 网络中，Pangu 的后台流量使用 TCP 传输。这是为了保证前台流量的 QoS，因为 25 Gbps 交换机上只有一个用于 RDMA 传输的硬件队列。

随着网络升级到 100 Gbps，Pangu 开始使用 RDMA 传输后台流量，以降低网络进程的内存带宽消耗。这是因为 TCP 所需的内存拷贝至少比 RDMA 多四次。切换到 RDMA 后，后台流量消耗的内存带宽降低了约 75%。为保证前台流量的 QoS，我们设计了类似 Linux tc [52,53] 的主机速率控制机制，以控制注入网络的后台流量速率。

#### 4.2.3 远程直接缓存访问

除了增加可用内存带宽和减少不必要的内存带宽消耗，我们还提出远程直接缓存访问（RDCA）架构，使发送方绕过接收方的内存，直接访问其缓存。这一设计得益于 Pangu 生产负载中的一个重要观察：数据离开 NIC 后在内存中停留的时间非常短（平均为数百 µs）。假设离开 NIC 后的平均停留时间为 200 µs，对于双端口 100 Gbps NIC，我们仅需 5 MB 即可临时存储离开 NIC 的数据。尽管已有其他缓存访问技术（例如 DCA [54,55] 与 DDIO [56]），但它们都存在泄漏 DMA（leaky DMA）问题（即新到达的消息触发频繁的缓存逐出 [57,58]）。相比之下，RDCA 更进一步，表明我们可以回收一小块 LLC 来支撑 NIC 以线速运行，这依赖三个组件：

**缓存驻留缓冲区池（Cache-resident buffer pool）。** 该池使用共享接收队列（SRQ）接收小消息，并使用配备基于窗口的速率控制机制的 READ 缓冲区接收大消息，从而使得 RDMA 操作所需的内存缓冲区能够容纳于缓存之中。

**快速缓存回收（Swift cache recycle）。** 为了以尽可能少的 LLC 支撑 100 Gbps NIC 以线速运行，我们设计了快速缓存回收机制来缩短数据离开 NIC 后的停留时间，其做法是：(1) 沿流水线并行处理数据；(2) 利用硬件卸载与轻量级（反）序列化来优化处理。

**缓存压力感知的逃生机制（Cache-pressure-aware escape mechanism）。** 为应对偶发抖动（例如 SSD 写入缓慢与应用异常），该逃生机制监控预留 LLC 的使用情况并采取相应动作，包括：(1) 通过向缓存驻留缓冲区池新增缓冲区来替换掉队数据的缓存缓冲区，从而保持 RDCA 中可用于容纳新到请求的缓存大小不变；(2) 如果发生了过多替换，则将运行缓慢的应用的数据主动拷贝到内存，使其他应用可以使用 RDCA 缓冲区池，且该池不会占用过多缓存；(3) 如果拷贝到内存失败或不足以释放缓存压力，则让 NIC 在拥塞通知包中标记显式拥塞通知（ECN）以指示拥塞。

我们借助 Intel 的 DDIO [56] 在商用硬件上实现 RDCA。在 Pangu 部分集群中进行的大量评测结果表明，对于典型存储负载，RDCA 每台服务器消耗 12 MB LLC 缓存（约占总缓存的 20%），将平均内存带宽消耗降低约 89%，并将网络吞吐提升 9%。我们发现 RDCA 在非存储负载中同样有效，例如，它将对延迟敏感的 HPC 应用中集合通信的平均延迟最多降低 35.1%。RDCA 于 2022 年底在 Pangu 中上线。

### 4.3 CPU 瓶颈

即使通过优化打破了网络与内存瓶颈，Pangu 在 100 Gbps 网络中的吞吐量仍只能达到理论值的 80%。这是因为数据序列化与反序列化、数据压缩与数据 CRC 计算等操作消耗大量 CPU 资源，使 CPU 成为 Pangu 的另一瓶颈。为此，Pangu 引入了降低（反）序列化操作的混合设计（§4.3.1）、一种充分利用 CPU 的特殊硬件指令 CPU Wait（§4.3.2），以及一种将 CRC 计算与数据压缩卸载到硬件的软硬件协同设计 [59]（§4.3.3）。

#### 4.3.1 混合 RPC

在 Pangu 中，使用 Protobuf [60] 序列化与反序列化 RPC 请求约占 30% 的 CPU 开销。我们观察到，这一开销主要发生在少数 RPC 类型的数据通路上。因此，我们采用混合设计来处理该问题。我们将数据通路操作切换为使用类似 FlatBuffer [61] 的原始结构，以直接收发数据而无需序列化。由于控制操作具有灵活性与复杂性，Pangu 继续对控制操作使用 Protobuf。其结果是，每个 CPU 核的网络吞吐提升了约 59%。

#### 4.3.2 使用 CPU Wait 支持超线程

Pangu 最初并未使用超线程（HT）[62]，但随着 CPU 核资源变得稀缺，开始采用它。然而，HT 有两个主要性能问题。第一，一个物理核上的两个 HT 需要切换上下文。第二，当一个 HT 上的任务与另一个 HT 上的任务同时执行时，一个 HT 会影响另一个 HT 的执行，导致两个任务的延迟都增加。例如，当一个网络空闲轮询线程运行在一个 HT 上，而同一物理核另一个 HT 上的压缩线程同时使用 LZ4 算法 [49] 与 lzbeach [63] 压缩 4 KB 数据时，数据压缩的延迟相比压缩线程独占该物理核的情况增加了 25%。

为解决这两个问题，Pangu 引入了 CPU wait 指令，它由 monitor 与 mwait 组成。Pangu 调用它们所需的时间小于 5 ms。重新审视上述示例。引入 CPU wait 后，网络空闲轮询线程会在被监控的内存地址处执行 mwait，直到该内存地址被其他线程写入才被唤醒。在 mwait 过程中，其所在的 HT 进入空闲睡眠状态，即除 C0 之外的 C-State [64,65]，而不会干扰另一个 HT。此外，通过系统调用唤醒 HT 的时间是毫秒级的。因此，Pangu 能够以高性能充分利用 CPU 核。在该示例中，与未使用 CPU wait 的情况相比，网络吞吐提升了 31.6%。

#### 4.3.3 软硬件协同设计

为获得高性能，Pangu 将部分任务从 CPU 卸载到可编程硬件。首先，数据压缩被卸载到基于 FPGA 的计算存储盘 [66]。在 3 GB/s 吞吐下，基于硬件的 FPGA 压缩可节省约 10 个物理核（Intel(R) Xeon(R) Platinum 2.5 GHz）。第二，CRC 计算被卸载到支持 RDMA 的 NIC，由 NIC 计算每个数据块的 CRC。随后 CPU 聚合这些 CRC 并执行轻量级校验 [18]。该设计确保了低 CPU 开销与高应用级数据完整性。在相同吞吐下，与使用软件相比，使用硬件进行 CRC 计算可节省 30% 的 CPU 开销。

![图 10](assets/PanguMoreThanCapacity/figure-10.png)

**图 10：** Pangu 演进过程中每个存储节点的归一化有效吞吐量。

图内标注：① 1.00；② 1.70；③ 2.00；④ 3.30；⑤ 5.00；⑥ 6.10。演进要素包括 2×25 Gbps、PCIe 3.0、100 Gbps、内存带宽优化、PCIe 4.0、200 Gbps、流量优化与 CPU 优化。

### 4.4 评测

图 10 展示了在 EBS 与高性能 ESSD [67] 的存储节点演进路线图上，每个存储节点的归一化有效吞吐量（NETPSN）。

**阶段 1。** 为更好地说明 Pangu 2.0 的性能发展，我们将 Pangu 引入 2×25 Gbps 网络与 4 TB SSD 时的 NETPSN 初始化为 1。

**阶段 2。** 随着 SSD 容量增至 8 TB 且性能更高，Pangu 引入 100 Gbps 网络。网络带宽取 100 Gbps 是因为服务器支持 PCIe Gen3。尽管网络带宽翻倍，NETPSN 却从 1 增至 1.7，而非 2。这是因为读写的内存带宽达到 90 GB/s，接近服务器的最大内存带宽（105 GB/s）。

**阶段 3。** 内存带宽不足导致 NIC 处丢包，造成吞吐量大幅下降。借助 §4.2 中的内存带宽优化，我们成功将 NETPSN 提升至 2。

**阶段 4。** 引入 PCIe Gen4 后，网络吞吐增至 2×100 Gbps。网络带宽翻倍，但 NETPSN 并未随之翻倍，即只增至 3.3 而非 4，原因是流量放大问题（约 6x）。

**阶段 5。** 在 Pangu 客户端采用 EC(4,2)、数据压缩及其他优化后，流量放大比减半（约 3x）（§4.1）。然而，NETPSN 只增至 5 而非 6.6。主要原因是数据压缩及其他操作消耗了大量 CPU 资源。

**阶段 6。** 为解决 CPU 瓶颈，Pangu 将任务（例如数据压缩与 CRC）从 CPU 卸载到硬件（§4.3），最终将 NETPSN 提升至 6.1。

这些结果表明，通过打破网络、内存与 CPU 的瓶颈，Pangu 实现了高性能，并适应了新的面向性能的业务模式。

## 5 运营经验

在介绍了 Pangu 2.0 的设计创新之后，我们接下来介绍 Pangu 的基本运营周期，重点介绍 Pangu 监控系统，并分享我们在 Pangu 运营过程中解决若干重要问题的经验。

### 5.1 Pangu 的运营周期

Pangu 的基本运营周期由五个阶段组成：规划、开发、测试、部署与监控。在进入开发之前，新的硬件与软件方案会经过严格的规划阶段（即可行性分析、收益/成本分析以及社会与监管研究）。在开发与部署之间，我们会在各种场景下对方案进行大量测试。特别是，Pangu 使用一套内部基于模板的准入测试来处理来自不同厂商的异构硬件之间的互操作性问题。新方案以集群为单位逐步在 Pangu 生产环境中上线。上线后，Pangu 监控系统通过细粒度监控、彻底的根因分析、快速响应与事后文档记录，密切观察它们的行为。

**细粒度监控与智能诊断。** 在 Pangu 2.0 中，我们通过两项关键设计改进 Pangu 监控系统，以跟上高性能需求（即 100 µs 级 I/O 延迟）。第一，我们将监控的时间粒度从 15 秒提升到 1 秒，并扩展日志服务（Log Service）[68] 以设计按需追踪系统。与 Pangu 1.0 中的粗粒度监控相比，这使我们能够以单次文件操作为单位执行追踪，从而准确捕获细粒度异常事件（例如内存分配异常与日志打印超时）。第二，我们拥抱 AI，以更好地捕获异常事件与其根因之间的因果关系。推断出的根因由运维团队评分，并反馈给已训练的模型以提升其准确性。该设计大幅提升了诊断准确性并减少了所需的人力。

### 5.2 案例研究

**全面的数据完整性校验。** Pangu 广泛使用 CRC 来确保数据完整性，例如沿数据通路的端到端 CRC、对所有副本的月度 CRC、对随机抽样副本的 CRC，以及在构建 EC 期间对一份额外副本的 CRC。在我们遇到的所有数据完整性问题中，CPU 静默错误（silent error）是一个典型代表。具体而言，我们发现了一些端到端 CRC 错误，并将其根因定位为某些 CPU 上的静默错误。为防止此类错误，我们与 Intel 合作部署了静默错误测试工具，在整体负载较低时于生产环境中运行，并取得了一定成效。

**处理 USSOS 中的 SLA 抖动。** 在 Pangu 运营期间，我们遇到并解决了若干导致 USSOS（§3.2）中 SLA 抖动的问题，例如内存分配、周期性重量级任务以及 USSOS CPU 利用率上升。第一，我们发现现有内存分配机制（例如 TCMalloc [29]）如果进入全局内存分配阶段（例如当新线程需要内存时）或内存整理阶段（例如当过多 RDMA 队列对试图预留高阶内存空间时），会变得非常耗时。为此，我们引入了用户空间内存分配池，并优化 RDMA 驱动以使用匿名页。第二，对于周期性重量级任务（例如日志打印），我们将其移至异步线程，以避免影响数据操作的 SLA。第三，我们发现当内存占用较高且 USSOS 需要执行内存回收时，USSOS 的 CPU 利用率会显著上升。因此，我们调整了内存回收的阈值，以降低 USSOS 进入内存回收的概率。我们还会在后台回收分配给缓冲区与缓存的内存。

**在 USSOS 中处理可纠正的机器检查异常（MCE）以提升可用性。** 最初，USSOS（§3.2）可以监控此类硬件故障，但无法感知内核如何迁移物理内存以隔离异常。因此，当 USSOS 基于其过时的虚拟—物理内存地址映射去访问已被迁移的物理内存时，就会出错。

为此，我们在 USSOS 的 MCE 监控守护进程中添加了一个处理器。一旦发现的可纠正 MCE 数量超过阈值，相关用户空间进程就会暂停，并让处理器通知内核迁移内存。迁移完成后，进程恢复运行，并在访问内存页之前更新其映射表。该设计以可忽略的性能下降提升了 Pangu 的可用性。例如，我们观察到，在一个 2300 台服务器的集群中，22 天内出现了少于 330 个可纠正 MCE。

**来自不同厂商的异构内存带宽。** Pangu 部署来自不同厂商的内存。我们的测试表明，在 1:1 的内存读写比下，来自三个不同厂商的 128 GB 内存可达到的带宽分别为 94 GB/s、84 GB/s 与 60 GB/s（即相差 57%）。这种异构内存带宽会导致集群中的性能下降。这一观察教会我们更应关注内存的性能而非容量。它也是我们关于接收端主机数据通路拥塞的最早证据，并直接促成了 RDCA（§4.2.3）的设计动机。

**应对双 11 期间尾延迟激增。** 该节日是阿里巴巴一年中最大的在线购物活动。在如此高压流量下保证 Pangu 的高性能，需要实时监控、诊断与响应，以确保所有技术特性协同工作。在 2019 年双 11 期间，我们注意到构建于 Pangu 之上的关系型数据库服务（RDS）中读取尾延迟出现激增。通过分析系统追踪，我们将根因定位为：2 个 chunk 的重平衡迁移与存储剩余未迁移 chunk 的 chunkserver 故障同时发生的情况增多。因此，客户端不得不在请求最新 chunkserver 的 IP 地址之前，先逐个尝试并失败地访问全部三个副本，从而增加了延迟。为解决该问题，我们让客户端定期从 master 获取异常 chunkserver 的 chunk 信息，并在其所需 chunk 位于异常服务器上时立即请求最新的 chunk 元数据。该举措在当时很好地应对了尾延迟的激增。

然而，这一机制存在局限。在 2020 年双 11 期间，客户端再次经历尾延迟激增。我们发现，根因是许多 chunkserver 由于一个内部问题被判定为异常。客户端随后收到大量关于异常 chunkserver 的信息，并花费大量资源处理它们（例如反序列化与地址解析），导致长时间 I/O 挂起。面对即将到来的峰值流量，我们临时禁用了该机制，并在节后对其进行了升级，改进包括为异常服务器操作使用独立线程，以及限制每次请求的异常服务器数量。

## 6 Lessons

**关于用户空间系统的经验。** 我们开发了 Pangu 的 chunkserver USSOS（§3.2），以跟上新网络与存储技术的高速发展。在其开发与运营过程中，我们学到了三点经验。第一，用户空间系统更易于开发与运营。例如，我们的数据表明，在内核空间文件系统中修复 bug 大约需要两个月，而在 USSFS（§3.2.3）中只需几周。在用户空间开发新特性（例如 zoned namespace [69]）需要更少的开发者与更短的时间。此外，也更容易监控与追踪用户空间系统的行为，并相应地调整其参数。

第二，开发用户空间系统应当借鉴内核空间的设计。特别是，要构建高性能的 USSOS，我们不仅需要统一存储与网络栈，还需要为用户空间设计内存管理、CPU 调度与硬件故障处理模块。内核空间在这些功能上相当出色。因此，用户空间系统可以从中受益。

第三，用户空间系统的性能收益并不局限于 SSD 等高速存储。具体而言，我们在 Pangu 的 USSFS 中提供了一系列机制来加速 HDD 的性能。例如，USSFS 利用自包含的 chunk 布局（§3.1.3）来减少元数据操作的数量。它利用磁盘内道与外道之间的差异来提升 HDD 的写入效率。

**关于性能—成本权衡的经验。** 为满足新的业务需求，Pangu 通常首先选择基于总拥有成本（TCO）平衡来增加更多硬件以提升性能（例如将网络从 25 Gbps 升级到 100 Gbps、通过放置更多小容量 DRAM 来增加内存通道数量，以及用更强大的 CPU 升级服务器）。硬件扩展有效地提升了 Pangu 的性能，但由于所产生的成本而不可持续。因此，Pangu 也投入大量精力，例如流量优化（§4.1.2），来提升其资源利用率与效率。

**关于持久内存（PMem）的经验。** PMem 具有许多优势，例如快速的数据持久化、对 RDMA 友好、低读延迟（PMem 上 6 µs，而 SSD 上 80 µs）、低尾延迟与缓存友好性。因此，我们在 Pangu 中开发了一个基于 PMem 的 30 µs EBS 服务 [1]。然而，Intel 决定终止其 PMem 业务 [70]，迫使我们重新审视该服务。在开发新服务时，我们需要更周全地规划（例如考虑可替代性、可持续性与成本权衡）。但我们乐观地认为，新的存储级内存 [71] 将会出现，并为这些问题提供更好的解决方案。

**关于硬件卸载的经验。** 成本与收益的权衡是硬件卸载（§4.3.3）的根本问题，自 2018 年以来一直是 Pangu 中经久不衰的争论话题。硬件卸载压缩的整个开发由一个 20 人团队耗时两年完成，期间我们解决了诸多问题，例如 FPGA 硬件成本、压缩数据的完整性，以及与硬件中其他功能的共存。最终，收益大幅超过成本。硬件卸载显著降低了压缩的平均延迟与尾延迟，在低延迟下有效减少了网络流量。因此，我们可以将基础设施的服务提供能力提升约 50%。我们于 2020 年以较慢的节奏在 Pangu 中推出硬件压缩，首先用于内部服务（例如日志/监控服务），随后逐步扩展到核心外部服务（例如 EBS）。为防止硬件中的潜在 bug 损害数据完整性，我们在硬件上执行数据解压与 CRC 校验，并开展例行的软件 CRC 抽检。自 2022 年起，Pangu 中所有 200 Gbps 集群默认启用硬件压缩，事故发生的频率越来越低。

## 7 结论

我们介绍了如何拥抱新兴硬件技术并适应业务模式的转变，以演进 Pangu，从而提供高性能、可靠、100 µs 级 I/O 延迟的存储服务。我们还分享了运营 Pangu 2.0 的经验，以期为大规模、高性能存储系统的未来研究提供启示。

**致谢。** 我们非常感谢我们的 shepherd Peter Macko，以及 FAST'23 匿名审稿人提供的宝贵反馈。乔翔、宋浩浩、王宇欣与温日迪的部分工作得到以下支持：国家重点研发计划 2022YFB2901502、阿里巴巴创新研究奖、国家自然科学基金项目 62172345、之江实验室开放研究项目 2022QA0AB05、中国教育部项目 2021FNA02008、福建省自然科学基金 2022J01004，以及 IKKEM 项目 HRTP-2022-34。

## 参考文献

以下文献按原文顺序编号，书目信息保持英文；仅清理 PDF 换行、页眉页脚及断词。

1. Alibaba Group. Alibaba Cloud Products & EBS. https://www.aliyun.com/product/disk. Accessed Sept 18, 2022.
2. Alibaba Group. Alibaba Cloud Products & OSS Services. https://www.alibabacloud.com/zh/product/object-storage-service. Accessed Sept 18, 2022.
3. Alibaba Group. Alibaba Cloud Products & NAS Services. https://www.alibabacloud.com/zh/product/nas. Accessed Sept 18, 2022.
4. Alibaba Group. Alibaba Cloud Products & PolarDB. https://www.alibabacloud.com/zh/product/polardb. Accessed Sept 18, 2022.
5. Alibaba Group. Alibaba Cloud Products & MaxCompute. https://www.alibabacloud.com/zh/product/maxcompute. Accessed Sept 18, 2022.
6. Avantika Mathur, Mingming Cao, Suparna Bhattacharya, Andreas Dilger, Alex Tomas, and Laurent Vivier. The New Ext4 Filesystem: Current Status and Future Plans. In Proceedings of the Linux symposium, pages 21–33. Citeseer, 2007.
7. Wright Stevens. TCP Slow Start, Congestion Avoidance, Fast Retransmit, and Fast Recovery Algorithms. Technical report, 1997.
8. Mohammad Al-Fares, Alexander Loukissas, and Amin Vahdat. A Scalable, Commodity Data Center Network Architecture. In SIGCOMM’08, pages 63–74. ACM, 2008.
9. Alibaba Group. Alibaba Cloud Products & OTS. https://www.alibabacloud.com/zh/product/table-store. Accessed Sept 18, 2022.
10. Satadru Pan, Theano Stavrinos, Yunqiao Zhang, Atul Sikaria, Pavel Zakharov, Abhinav Sharma, Shiva Shankar P., Mike Shuey, Richard Wareing, Monika Gangapuram, Guanglei Cao, Christian Preseau, Pratap Singh, Kestutis Patiejunas, J. R. Tipton, Ethan Katz-Bassett, and Wyatt Lloyd. Facebook’s Tectonic Filesystem: Efficiency from Exascale. In FAST’21, pages 217–231. USENIX Association, 2021.
11. Colossus under the Hood: A Peek into Google’s Scalable Storage System. https://cloud.google.com/blog/products/storage-data-transfer/a-peek-behind-colossus-googles-file-system. Accessed Sept 18, 2022.
12. Diego Ongaro and John Ousterhout. In Search of an Understandable Consensus Algorithm. In ATC’14, pages 305–319. USENIX Association, 2014.
13. Wenhao Lv, Youyou Lu, Yiming Zhang, Peile Duan, and Jiwu Shu. InfiniFS: An Efficient Metadata Service for Large-Scale Distributed Filesystems. In FAST’22, pages 313–328. USENIX Association, 2022.
14. Su Zhou, Erci Xu, Hao Wu, Yu Du, Jiacheng Cui, Wanyu Fu, Chang Liu, Yingni Wang, Wenbo Wang, Shouqu Sun, Xianfei Wang, Bo Feng, Biyun Zhu, Xin Tong, Weikang Kong, Linyan Liu, Zhongjie Wu, Jinbo Wu, Qingchao Luo, and Jiesheng Wu. Deployed System: SMRSTORE: A Storage Engine for Cloud Object Storage on HM-SMR Drives. In FAST’23. USENIX Association, 2023.
15. Qiang Li, Lulu Chen, Xiaoliang Wang, Shuo Huang, Qiao Xiang, Yuanyuan Dong, Wenhui Yao, Minfei Huang, Puyuan Yang, Shanyang Liu, et al. Fisc: A Large-Scale Cloud-Native-Oriented File System. In FAST’23. USENIX Association, 2023.
16. Ruiming Lu, Erci Xu, Yiming Zhang, Fengyi Zhu, Zhaosheng Zhu, Mengtian Wang, Zongpeng Zhu, Guangtao Xue, Jiwu Shu, Minglu Li, and Jiesheng Wu. Deployed System: Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems. In FAST’23. USENIX Association, 2023.
17. Yixiao Gao, Qiang Li, Lingbo Tang, Yongqing Xi, Pengcheng Zhang, Wenwen Peng, Bo Li, Yaohui Wu, Shaozong Liu, Lei Yan, et al. When Cloud Storage Meets RDMA. In NSDI’21, pages 519–533. USENIX Association, 2021.
18. Rui Miao, Lingjun Zhu, Shu Ma, Kun Qian, Shujun Zhuang, Bo Li, Shuguang Cheng, Jiaqi Gao, Yan Zhuang, Pengcheng Zhang, Rong Liu, Chao Shi, Binzhang Fu, Jiaji Zhu, Jiesheng Wu, Dennis Cai, and Hongqiang Harry Liu. From Luna to Solar: the Evolutions of the Compute-to-Storage Networks in Alibaba Cloud. In SIGCOMM’22, pages 753–766. ACM, 2022.
19. Sanjay Ghemawat, Howard Gobioff, and Shun-Tak Leung. The Google File System. In SOSP’03, pages 29–43. ACM, 2003.
20. Dhruba Borthakur. HDFS Architecture Guide. https://hadoop.apache.org/docs/r1.2.1/hdfs_design.htmll. Accessed Sept 15, 2022.
21. Microsoft. Azure Storage. https://azure.microsoft.com/en-us/products/category/storage/. Accessed Sept 18, 2022.
22. Sage A. Weil, Scott A. Brandt, Ethan L. Miller, Darrell D. E. Long, and Carlos Maltzahn. Ceph: A Scalable, High-Performance Distributed File System. In OSDI’06, pages 307–320. USENIX Association, 2006.
23. AWS. Cloud Storage on AWS. https://aws.amazon.com/products/storage/. Accessed Sept 18, 2022.
24. Zhu Pang, Qingda Lu, Shuo Chen, Rui Wang, Yikang Xu, and Jiesheng Wu. ArkDB: A Key-Value Engine for Scalable Cloud Storage Services. In SIGMOD’21, pages 2570–2583. ACM, 2021.
25. Chromium Contributor. Jim Roskind. QUIC: Design Document and Specification Rationale. https://docs.google.com/document/d/1RNHkx_VvKWyWg6Lr8SZ-saqsQx7rFV-ev2jRFUoVD34/edit. Accessed Jan 3, 2023.
26. Adam Langley, Alistair Riddoch, Alyssa Wilk, Antonio Vicente, Charles Krasic, Dan Zhang, Fan Yang, Fedor Kouranov, Ian Swett, Janardhan Iyengar, et al. The QUIC Transport Protocol: Design and Internet-Scale Deployment. In SIGCOMM’17, pages 183–196. ACM, 2017.
27. Intel. Data Plane Development Kit. https://dpdk.org/. Accessed Aug 25, 2022.
28. SPDK. Storage Performance Development Kit. https://www.spdk.io/. Accessed Aug 25, 2022.
29. Sanjay Ghemawat and Paul Menage. TCMalloc: Thread-Caching Malloc. http://goog-perftools.sourceforge.net/doc/tcmalloc.html. Accessed Aug 25, 2022.
30. J. Yang, D. B. Minturn, and F. Hady. When Poll Is Better than Interrupt. In FAST’12, pages 1–7. USENIX Association, 2012.
31. Luiz Barroso, Mike Marty, David Patterson, and Parthasarathy Ranganathan. Attack of the Killer Microseconds. Communications of the ACM, 60(4):48–54, 2017.
32. Backblaze. The SSD Edition: 2022 Drive Stats Mid-year Review. https://www.backblaze.com/blog/ssd-drive-stats-mid-2022-review/. Accessed Sept 18, 2022.
33. Iyswarya Narayanan, Di Wang, Myeongjae Jeon, Bikash Sharma, Laura Caulfield, Anand Sivasubramaniam, Ben Cutler, Jie Liu, Badriddine Khessib, and Kushagra Vaid. SSD Failures in Datacenters: What? When? and Why? In SYSTOR’16, pages 1–11. ACM, 2016.
34. Mingzhe Hao, Gokul Soundararajan, Deepak Kenchammana-Hosekote, Andrew A Chien, and Haryadi S Gunawi. The Tail at Store: A Revelation from Millions of Hours of Disk and SSD Deployments. In FAST’16, pages 263–276. USENIX Association, 2016.
35. Bianca Schroeder, Raghav Lagisetty, and Arif Merchant. Flash Reliability in Production: The Expected and the Unexpected. In FAST’16, pages 67–80. USENIX Association, 2016.
36. Erci Xu, Mai Zheng, Feng Qin, Yikang Xu, and Jiesheng Wu. Lessons and Actions: What We Learned from 10K SSD-Related Storage System Failures. In ATC’19, pages 961–976. USENIX Association, 2019.
37. Mai Zheng, Joseph Tucek, Feng Qin, and Mark Lillibridge. Understanding the Robustness of SSDs under Power Fault. In FAST’13, pages 271–284. USENIX Association, 2013.
38. Alibaba Group. Alibaba Cloud Products & ECS. https://www.aliyun.com/product/ecs. Accessed Sept 18, 2022.
39. Amazon. Amazon EC2. https://aws.amazon.com/cn/ec2/?nc2=h_ql_prod_fs_ec2. Accessed Sept 18, 2022.
40. K. V. Rashmi, M. Chowdhury, J. Kosaian, I. Stoica, and K. Ramchandran. EC-Cache: Load-Balanced, Low-Latency Cluster Caching with Online Erasure Coding. In OSDI’16, pages 401–417. USENIX Association, 2016.
41. Takayuki Fukatani, Hieu Hanh Le, and Haruo Yokota. Delayed Parity Update for Bridging the Gap between Replication and Erasure Coding in Server-Based Storage. In ADMS@ VLDB, pages 1–9, 2021.
42. Youngmoon Lee, Hasan Al Maruf, Mosharaf Chowdhury, Asaf Cidon, and Kang G Shin. Hydra: Resilient and Highly Available Remote Memory. In FAST’22, pages 181–198. USENIX Association, 2022.
43. QSFP. https://community.fs.com/search?key_word=QSFP. Accessed Sept 18, 2022.
44. Chuanxiong Guo, Haitao Wu, Zhong Deng, Gaurav Soni, Jianxi Ye, Jitu Padhye, and Marina Lipshteyn. RDMA over Commodity Ethernet at Scale. In SIGCOMM’16, pages 202–215. ACM, 2016.
45. Mark J. Karol, S. Jamaloddin Golestani, and David Lee. Prevention of Deadlocks and Livelocks in Lossless Backpressured Packet Networks. IEEE/ACM Trans. Netw., 11(6):923–934, 2003.
46. Brent E. Stephens, Alan L. Cox, Ankit Singla, John B. Carter, Colin Dixon, and Wes Felter. Practical DCB for Improved Data Center Networks. In INFOCOM’14, pages 1824–1832. IEEE, 2014.
47. Intel(R) Intelligent Storage Acceleration Library. https://github.com/intel/isa-l. Accessed Sept 18, 2022.
48. Jerasure: A Library in C Facilitating Erasure Coding for Storage. https://jerasure.org. Accessed Sept 18, 2022.
49. LZ4 - Extremely fast compression. https://github.com/lz4/lz4. Accessed Sept 18, 2022.
50. Saksham Agarwal, Rachit Agarwal, Behnam Montazeri, Masoud Moshref, Khaled Elmeleegy, Luigi Rizzo, Marc Asher de Kruijf, Gautam Kumar, Sylvia Ratnasamy, David Culler, et al. Understanding Host Interconnect Congestion. In HotNets’22, pages 198–204. ACM, 2022.
51. Intel. Intel Stratix 10 FPGAs & SoC FPGA. https://www.intel.com/content/www/us/en/products/details/fpga/stratix/10.html. Accessed Sept 18, 2022.
52. Bert Hubert et al. Linux Advanced Routing & Traffic Control HOWTO. Netherlabs BV, 1:99–107, 2002.
53. Alok Kumar, Sushant Jain, Uday Naik, Nikhil Kasinadhuni, Enrique Cauich Zermeno, C. Stephen Gunn, Jing Ai, Björn Carlin, Mihai Amarandei-Stavila, Mathieu Robin, Aspi Siganporia, Stephen Stuart, and Amin Vahdat. BwE: Flexible, Hierarchical Bandwidth Allocation for WAN Distributed Computing. In SIGCOMM’15, pages 1–14. ACM, 2015.
54. Ram Huggahalli, Ravi Iyer, and Scott Tetrick. Direct Cache Access for High Bandwidth Network I/O. In ISCA’05, pages 50–59. IEEE, 2005.
55. Amit Kumar, Ram Huggahalli, and Srihari Makineni. Characterization of Direct Cache Access on Multi-Core Systems and 10GbE. In HPCA’09, pages 341–352. IEEE, 2009.
56. Intel® Data Direct I/O Technology (Intel® DDIO): A Primer. https://www.intel.com/content/www/us/en/io/data-direct-i-o-technology.html Accessed Aug 28, 2022.
57. Amin Tootoonchian, Aurojit Panda, Chang Lan, Melvin Walls, Katerina Argyraki, Sylvia Ratnasamy, and Scott Shenker. ResQ: Enabling SLOs in Network Function Virtualization. In NSDI’18, pages 283–297. USENIX Association, 2018.
58. Amy Ousterhout, Joshua Fried, Jonathan Behrens, Adam Belay, and Hari Balakrishnan. Shenango: Achieving High CPU Efficiency for Latency-Sensitive Datacenter Workloads. In NSDI’19, pages 361–378. USENIX Association, 2019.
59. Giovanni De Michell and Rajesh K Gupta. Hardware/Software Co-Design. Proceedings of the IEEE, 85(3):349–365, 1997.
60. Protocol Buffers are a Language-Neutral, Platform-Neutral Extensible Mechanism for Serializing Structured Data. https://developers.google.com/protocol-buffers/. Accessed Sept 18, 2022.
61. FlatBuffers is an Efficient cross Platform Serialization Library. https://google.github.io/flatbuffers/. Accessed Sept 18, 2022.
62. William Magro, Paul Petersen, and Sanjiv Shah. Hyper-Threading Technology: Impact on Compute-Intensive Workloads. Intel Technology Journal, 6(1):1–9, 2002.
63. Lzbench, an in-Memory Benchmark of Various Compressors. https://openbenchmarking.org/test/pts/lzbench. Accessed Sept 18, 2022.
64. Intel. Intel C-states. https://www.intel.com/content/www/us/en/develop/documentation/vtune-help/top/reference/energy-analysis-metrics-reference/c-state.html. Accessed Sept 18, 2022.
65. Intel. C-states. https://www.thomas-krenn.com/en/wiki/Processor_P-states_and_C-states. Accessed Sept 18, 2022.
66. Wei Cao, Yang Liu, Zhushi Cheng, Ning Zheng, Wei Li, Wenjie Wu, Linqiang Ouyang, Peng Wang, Yijing Wang, Ray Kuan, et al. POLARDB Meets Computational Storage: Efficiently Support Analytical Workloads in Cloud-Native Relational Database. In FAST’20, pages 29–41. USENIX Association, 2020.
67. Alibaba Group. Alibaba Cloud Products & ESSD. https://www.aliyun.com/storage/storage/essd/. Accessed Sept 18, 2022.
68. Alibaba Group. Alibaba Cloud Products & SLS. https://www.aliyun.com/product/sls. Accessed Sept 18, 2022.
69. Matias Bjørling. From Open-Channel SSDs to Zoned Namespaces. In Proc. Linux Storage Filesyst. Conf.(Vault), pages 1–18, 2019.
70. Intel. Intel Reports Second-Quarter 2022 Financial Results. https://download.intel.com/newsroom/2022/corporate/Intel-CEO-CFO-2Q22-earnings-statements.pdf. Accessed Sept 18, 2022.
71. Chung H Lam. Storage Class Memory. In ICSICT’10, pages 1080–1083. IEEE, 2010.
