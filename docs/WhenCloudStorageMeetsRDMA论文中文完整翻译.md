# 当云存储遇上 RDMA

> **完整中文翻译**  
> 会议：18th USENIX Symposium on Networked Systems Design and Implementation（NSDI 2021）  
> 原文 PDF：[NSDI21_When_Cloud_Storage_Meets_RDMA.pdf](<../papers/usenix/NSDI/2021/NSDI21_When_Cloud_Storage_Meets_RDMA.pdf>)  
> 说明：按原文章节完整翻译，保留图表、实验数据和参考文献。

Yixiao Gao♠♥、Qiang Li♥、Lingbo Tang♥、Yongqing Xi♥、Pengcheng Zhang♥、Wenwen Peng♥、Bo Li♥、
Yaohui Wu♥、Shaozong Liu♥、Lei Yan♥、Fei Feng♥、Yan Zhuang♥、Fan Liu♥、Pan Liu♥、Xingkui Liu♥、
Zhongjie Wu♥、Junping Wu♥、Zheng Cao♥、Chen Tian♠、Jinbo Wu♥、Jiaji Zhu♥、Haiyong Wang♥、Dennis
Cai♥、Jiesheng Wu♥

♠南京大学，♥阿里巴巴集团

## 摘要

生产级云存储系统必须具备高性能和高可用性，还应满足服务等级协议（SLA）。存储介质的快速进步使网络发展相对滞后，进而成为新一代云存储的主要性能瓶颈。运行于无损网络之上的远程直接内存访问（RDMA）有望克服这一瓶颈。本文介绍了我们将 RDMA 引入阿里巴巴开发的云存储系统盘古（Pangu）存储网络的实践经验。自 2009 年推出以来，盘古已被证明对阿里巴巴的核心业务至关重要。除性能、可用性和 SLA 要求外，生产规模下的盘古部署规划还应考虑存储容量和硬件成本。我们提出了一套支持 RDMA 的盘古系统，它具有更优的性能，同时可用性和 SLA 标准与传统 TCP 后端版本相当。支持 RDMA 的盘古已在四年间成功服务大量在线关键任务，包括多个重要购物节。

## 1 引言

阿里巴巴集团 [12] 是一家总部位于中国的跨国科技公司，专注于电子商务、电子金融和云计算。包括阿里巴巴在内的众多公司已将其核心业务系统迁移到云上。作为信息技术（IT）基础设施的基础组成部分，云存储为云提供商内部和外部的租户提供存储服务。2009 年，阿里巴巴推出了云存储系统盘古 [18]，此后它在阿里巴巴的许多核心业务中发挥了关键作用。截至 2020 年，盘古已部署在数百个集群中，管理着数十万个存储节点。此外，它还在众多生产环境中支持对 EB 级数据的实时访问。

为了确保能够与本地物理存储集群相媲美，云存储系统必须满足以下要求：

（i）高性能：低延迟和高吞吐可在许多场景中提供竞争优势。

（ii）高可用性：系统中断会给租户及其云提供商带来重大的财务和声誉损失。

（iii）服务等级协议（SLA）：云存储系统必须具有韧性，因此当发生各种软件或硬件故障时，其性能应当优雅降级。

存储介质的快速进步使网络发展相对滞后，进而成为新一代云存储的主要性能瓶颈。对于使用硬盘驱动器（HDD）构建的传统存储系统而言，网络并不是问题。然而，当前非易失性内存主机控制器接口规范（NVMe）磁盘的访问延迟已处于微秒级 [50]，单个存储节点的总吞吐可以超过 100Gbps。相比之下，传统网络协议栈（例如 TCP/IP）的延迟可达毫秒级 [13]，而每个内核 TCP 线程的带宽最多只有数十 Gbps [51]。

运行于无损网络之上的远程直接内存访问（RDMA）为云存储的网络瓶颈提供了一种有前景的解决方案。RDMA 将整个协议栈实现在主机网卡上，因此既能提供微秒级访问延迟，又能提供约 100Gbps 的单连接吞吐，并且几乎不消耗 CPU [23]。在数据中心中，基于商用以太网的 RDMA（RoCE）依赖优先级流量控制（PFC）机制来提供无损网络。

本文介绍了我们将 RDMA 引入盘古存储网络（即存储节点之间的网络）的实践经验。我们的目标是提供一套支持 RDMA 的盘古系统，它具有更优的性能，同时可用性和 SLA 标准与传统 TCP 后端版本相当。我们的经验跨越 4 年，并将随着 RDMA 的发展继续积累。我们遇到了许多云存储特有的挑战，以及与 RDMA 相关的额外问题。我们开发了多种解决方案，使 RDMA 能够在生产级云存储中运行，其中若干方案属于工程层面的变通做法。然而，克服上述 RDMA 问题被证明是一项复杂的任务。在此，我们揭示生产系统的实际限制，以促进该领域的创新研究和应用。

除性能、可用性和 SLA 要求外，生产规模下的盘古部署规划还应考虑存储容量和硬件成本。遵循可用性优先原则，RDMA 通信仅在每个 podset 内部启用 [13]。一个 podset 包含一组 leaf 交换机，以及连接到这些 leaf 交换机的所有 Top-of-Rack（ToR）交换机。各 podset 之间通过 spine 交换机连接。当前这一设置是在应用需求、性能以及可用性和 SLA 控制之间取得的最佳平衡。存储节点配置经过仔细规划，以使磁盘吞吐与网络带宽相匹配。我们在盘古中采用 RDMA/TCP 混合部署，将 TCP 作为系统的最后手段（§3）。

性能优化旨在最小化延迟，同时最大化吞吐。我们利用软硬件协同设计来尽量减少性能开销。我们在盘古中构建了一个软件框架，将 RDMA 与盘古专为新型存储介质设计的私有用户态存储平台集成起来。通过消除数据复制操作，典型块服务请求的延迟被降至数十微秒。我们观察到，将盘古升级到 100Gbps 网络后，内存带宽成为瓶颈。通过利用 RDMA 特性并卸载关键计算，盘古能够充分利用底层网络。此外，我们在盘古中采用一种新的线程通信模式，以降低每节点大量队列对（Queue Pair，QP，即 RDMA 连接抽象）造成的性能隐患（§4）。

已有研究报道了大规模 RDMA 部署的风险 [13]。支持 RDMA 的盘古集群确实会遇到此类问题，包括 PFC 死锁 [13]、PFC 暂停帧风暴以及队头阻塞 [27,44]。我们确定，若干 PFC 风暴来自此前未被探索的来源，这使早期解决方案 [13] 失效。为了保证可用性，我们采用“尽可能快速切换逃逸”的设计原则来处理 PFC 风暴。我们在盘古中建立了 RDMA/TCP 流量之间的细粒度切换机制，无论 PFC 风暴的根因是什么，该机制都能予以处理（§5）。

为了满足 SLA 标准，我们采用在有用时利用存储语义的设计原则。盘古利用其控制应用层的能力，对大量存储服务和网络指标执行实时检查与告警。借助双归拓扑特性，我们通过缩短连接恢复时间来优化盘古的故障转移性能。我们还利用应用层控制来修复网络问题，例如将存在连接问题的节点列入黑名单（§6）。

我们分享采用支持 RDMA 的盘古系统的经验，并讨论若干潜在研究方向（§7）。过去四年中，该系统已在阿里巴巴范围内成功服务大量在线关键任务，包括多个重要购物节（例如双 11 [8]）。分享我们将 RDMA 集成到盘古的经验，可为其他支持 RDMA 的系统提供帮助。

## 2 背景

### 2.1 阿里云中的盘古

**盘古框架。** 盘古是阿里云开发的一款分布式文件系统。它于 2009 年发布，在阿里巴巴的核心业务中发挥重要作用（例如电子商务和在线支付、云计算、增强型固态硬盘云盘、弹性计算服务、类 MapReduce 数据处理以及分布式数据库）。本文重点关注盘古的网络特性。

盘古提供多种存储服务，包括弹性块服务、对象存储服务、存储服务等。我们以块服务为例说明系统框架。图 1 展示了盘古的 I/O 工作流。虚拟块设备包含可由应用随机访问的连续地址空间。计算节点中的盘古客户端将数据组织为固定大小（例如 32 GB）的 segment，而 BlockServer 和 ChunkServer 运行在存储节点上。每个 segment 都与一个 BlockServer 对齐，由后者进行 I/O 处理。在 BlockServer 上，一个 segment 被划分为多个 block，并复制到 ChunkServer；ChunkServer 负责 block 的独立后端存储和设备管理。

BlockMaster 管理元数据，例如 segment 与其所在 BlockServer 之间的映射关系，以及 BlockServer 的存活状态。PanguMaster 管理 ChunkServer 的状态。这些主节点使用一致性协议（例如 Raft [36]）进行同步。

盘古中的所有数据通信均采用远程过程调用（RPC）形式。每个 ChunkServer 都会启动 RPC 客户端/服务端，存储操作通过发出预先注册的 RPC 来执行。根据所需的 RPC，一个 RPC 客户端可以同时使用不同的 RPC 通道（即通过 RDMA、内核 TCP、用户态 TCP 或共享内存建立的连接）。

![图 1](assets/WhenCloudStorageMeetsRDMA/figure-01.png)

**图 1：盘古块存储服务框架。**

**云存储需要 RDMA。** 存储服务的主要性能指标是读/写吞吐和访问延迟。低延迟和高吞吐已被证明对众多应用场景有利。许多客户期望云存储具有与本地物理存储相近的性能。例如，阿里巴巴的电子商务数据库需要极低延迟来确保快速响应，因为其每秒事务峰值可能很大（例如高峰时段每秒 544,000 笔订单 [8]）。此外，增强型 SSD 服务承诺提供 100 万 IOPS、4GB/s 吞吐，以及 4KB 随机写的 200µs 延迟 [17]。

传统网络协议栈（例如 TCP/IP）的延迟通常在数百微秒以内 [13]。每个内核线程可达到的最大 TCP 带宽为数十 Gbps [51]。相比之下，当前 NVMe SSD 的访问延迟仅处于微秒级，而单设备的读/写带宽处于 GB/s 级 [49]。每个存储节点的总吞吐（通常配有 8–16 块 NVMe 磁盘）可以超过 100Gbps，而新兴的存储级内存（SCM，例如 Intel 3D-XPoint）甚至可以达到纳秒级延迟 [35]。因此，网络目前是云存储的主要性能瓶颈。

RDMA 是云存储的另一种网络选择。RDMA 将整个协议栈实现在主机网卡上，可同时提供微秒级访问延迟和接近 100Gbps 的单连接吞吐，并且几乎不消耗 CPU [23]。RDMA 已成功集成到众多受网络瓶颈制约的系统中，例如键值存储 [22,33]、分布式事务 [6,24,48] 和图查询 [40]，相比非 RDMA 的前代系统展现出更优性能。

### 2.2 挑战

除性能外，可用性和 SLA 对于成功的云存储系统同样至关重要。

**可用性。** 系统中断会给租户及其云提供商带来重大的财务和声誉损失。2018 年，Amazon S3 发生了一次持续 4 小时的系统中断 [2]，影响了 Amazon Elastic Compute Cloud、Amazon Elastic Block Store 卷和 AWS Lambda [3]。此次中断还影响了数万个基于 Amazon 存储服务构建的网站，包括 Netflix [34]、Spotify [43]、Pinterest [37] 和 Buzzfeed [5]。Google Cloud 和 Microsoft Azure 也发生过类似事件 [4,9]。

**服务等级协议。** 软件和硬件故障在分布式系统中极为常见。云存储系统应在发生各种故障时表现出性能优雅降级。分布式存储系统包含成熟的节点监控和故障转移机制。单个存储节点故障对服务质量的影响很小。根据我们的经验，确保性能稳定最具挑战性的方面在于存储网络。与存储节点故障相比，网络故障通常影响范围更大。

除更优性能外，我们支持 RDMA 的盘古客户还要求可用性和 SLA 标准达到传统 TCP 后端版本的水平。

### 2.3 现有工作并不适用

**未知的 PFC 风暴来源。** PFC 采用逐跳机制运行，因此 PFC 风暴有可能扩散到整个集群。PFC 风暴会严重影响集群可用性，是 RDMA 最著名的问题。2016 年，Microsoft 介绍了其 RDMA 部署经验 [13]，其中揭示支持 RDMA 的网卡（RNIC）接收流水线中的一个缺陷会导致 PFC 风暴。该问题通过在网卡和交换机上构建看门狗得到修复。然而，我们还识别出另一种源自交换机的 PFC 风暴，这表明来源多样的 PFC 风暴具有复杂性。Microsoft 的解决方案 [13] 无法解决这一新问题（§5）。

**限制设计选择的实际考量。** 我们不能简单地把 RDMA 当作黑盒，等待未来研究和技术进步来解决当前问题。尽管近期已有大量研究 [10,22,29,33,40,48]，但生产级的全面无 PFC 解决方案仍不成熟。已有工作探索了在有损以太网上运行 RDMA [7,11,15,26]，从而绕过 PFC 机制。然而，此类解决方案依赖新的硬件特性。

新硬件的部署是一个漫长过程，需要数月甚至数年的测试，之后才会引入业务应用。例如，与网卡供应商联合使用 CX-4 RNIC 测试盘古的过程持续了两年多。新的 RDMA 需求快速增长，而新硬件的更新周期又很长，二者之间存在矛盾。迄今为止，这些无 PFC 方案尚不够成熟，无法进行大规模业务部署，尤其难以满足云存储系统在可用性和 SLA 标准方面的要求。此外，大规模行业部署通常涉及多代遗留 RDMA 网卡。例如，我们已经部署了多个 Mellanox 网卡世代（例如 CX-4、CX-5），每一代的部署数量都达到数万块。替换运行节点中的所有遗留网卡在运维上不可行且成本高昂，而为数万台正在运行的服务器升级固件既耗时又容易出错。因此，应尽量减少对新硬件特性或固件的依赖。

**应利用分布式存储的领域知识。** 现有工作在很大程度上忽略了应用层可能提供的帮助。云服务应用关注的关键是存储服务指标，而不是网络指标。在改进工程权衡以及针对各种网络问题作出决策时，盘古的设计会考虑此类存储语义。

## 3 RDMA 部署

### 3.1 部署规划的考量

存储集群的部署规划决定网络拓扑、RDMA 通信范围、存储节点配置等。必须考虑多个因素，包括使存储容量与需求相匹配、控制硬件成本、优化性能，以及降低可用性和 SLA 风险。最终结果是在所有这些因素之间进行权衡。

例如，Microsoft 在整个 Clos 网络的范围内部署 RDMA [13]。因此，如果不加阻止，PFC 风暴可能扩散到整个网络并使整个集群宕机。在生产级存储系统中，这种风险是不可接受的。

### 3.2 盘古的部署选择

我们的 RDMA 部署采用的关键原则是可用性优先。

**网络与节点配置。** 图 2 展示了盘古基于 Clos 的网络拓扑。与常见的双归实践一致，我们部署 Mellanox CX 系列双端口 RNIC，将一台主机连接到两台不同的 ToR 交换机。具体而言，两个物理端口绑定到同一个 IP 地址。网络连接（例如 RDMA 中的 QP）按照轮询方式在两个端口之间均衡。当一个端口故障时，该端口上的连接可以迁移到另一个端口。

![图 2](assets/WhenCloudStorageMeetsRDMA/figure-02.png)

**图 2：盘古的拓扑。**

表 1 列出了使用 25Gbps 和 100Gbps RNIC 的存储节点的典型硬件配置。每节点 SSD 数量由 RNIC 总带宽与单块 SSD 吞吐之比决定，从而使 I/O 吞吐与网络带宽相匹配。请注意，25Gbps 和 100Gbps 配置中的 SSD 类型不同，因此数量并不成比例。计算节点和存储节点部署在同一个 podset 内的不同机架中。随后，根据计算需求计算计算节点和存储节点的数量。

**表 1：25Gbps/100Gbps 节点示例配置。**

| 硬件 | 25Gbps | 100Gbps |
|---|---|---|
| CPU | Xeon 2.5GHz，64 核 | Xeon 2.5GHz，96 核 |
| 内存 | DDR4-2400，128GB | DDR4-2666，128GB × 3 |
| 存储 | 1.92TB SSD × 12 | 3.84TB SSD × 14 |
| 网络 | CX-4 Lx 双端口 | CX-5 双端口 |
| PCIe | PCIe Gen 3.0 | PCIe Gen 3.0 |

**RDMA 范围。** 为了尽量缩小故障域，我们仅在每个 podset 内以及存储节点之间启用 RDMA 通信。计算节点与存储节点之间的通信通过私有用户态 TCP 协议完成（图 1）。这是因为计算节点的硬件配置复杂且更新很快，因此 TCP 可以有效地作为与硬件无关的传输协议。与内核 TCP 相比，用户态 TCP 更便于升级和管理；而内核 TCP 由于其通用性，被选用于跨 podset 通信。

对于 podset 级 RDMA，生产部署还带来了额外顾虑。在许多数据中心中，各 podset 位于不同建筑内。对于跨建筑 RDMA 链路，基础链路延迟大得多，而 PFC 机制需要大得多的余量缓冲区。为了启用 RDMA，必须仔细调整并测试 spine 交换机上的 PFC/ECN 阈值。这是一项艰巨的任务，而且目前无法带来足够的收益。

**RDMA/TCP 混合服务。** 据我们所知，以往的 RDMA 部署研究尚未探索 RDMA 与 TCP 的混合服务。遵循可用性优先原则，我们在盘古中保留 TCP 作为最后手段。尽管当前已有进展，但 RDMA 设备远非完美。因此，当可用性或 SLA 受到威胁时，将受影响链路从 RDMA 切换到 TCP 可以维持可用带宽。该逃生方案不会影响未受影响的 RDMA 链路。

然而，在混合部署过程中，我们发现即使 RDMA/TCP 流量被隔离在两个优先级队列中，并存的 TCP 流量仍会引发大量 TX 暂停（即网卡发送的 PFC 暂停帧）。表 2 报告了盘古在 TCP 流量约占 50% 的不同负载下 TX 暂停的生成速率。这些测试在 Mellanox CX-4 25Gbps 双端口 RNIC 上进行。如此大量的 TX 暂停会损害性能，并可能导致 PFC 风暴。我们与 Mellanox 共同调查了这个问题，并确定 Linux 内核中的 TCP 处理具有很高的 I/O 密集性。内核 TCP 会在网卡的 PCIe 总线上发起过多部分写。随着 PCIe 带宽被消耗，网卡的接收流水线会变慢。缓冲区溢出后，网卡便开始发送 PFC 暂停帧。

为了优化 TCP 的内存访问，我们对数据访问流程做了若干调整。首先，禁用大接收卸载（LRO）可以降低内存带宽占用。这是因为启用 LRO 时会访问多条缓存行。其次，启用 NUMA 也能提高内存访问效率，从而有助于缓解 PCIe 压力。我们还为 RDMA 流量在 RNIC 上分配了更大的缓冲区，以防止 TX 暂停。最后，使应用数据按缓存行对齐是一种常见的优化实践，可提高内存效率 [23]。

**表 2：RDMA/TCP 混合流量中的 TX 暂停。**

| 总带宽 | TCP 带宽比例 | TX 暂停 |
|---|---:|---:|
| 25Gbps | 40% | 0 |
| 30Gbps | 45% | 1Kpps |
| 32Gbps | 50% | 8Kpps |
| 35Gbps | 46% | 15Kpps |

### 3.3 评估

我们测试了多种 RDMA/TCP 流量比例，以研究 RDMA/TCP 混合部署的效果。每个计算节点运行 FIO，配置为 8 个深度（在途 I/O 请求）、8 个作业（工作线程）和 16KB 块大小，以写入虚拟磁盘。请注意，BlockServer 上的一次写请求会生成三个数据副本。我们为 TCP 内核启用了 §3.2 中详述的所有优化方法。

图 3(a) 描绘了不同 RDMA/TCP 比例下的 BlockServer 带宽。工作负载在 10 分钟时以 100% RDMA 流量开始。此后，每 5 分钟，TCP 流量增加 10%，RDMA 流量减少 10%。在 60、65、70 分钟时，我们分别将 TCP 流量比例改为 0%、100% 和 0%，以探索盘古在 RDMA 和 TCP 之间快速切换流量时的性能。随着 RDMA 流量比例下降，BlockServer 的平均吞吐仅出现极小下降。

图 3(b) 展示了与图 3(a) 相同工作负载下 BlockServer 的平均请求延迟。100% RDMA 流量下的平均延迟约为 100% TCP 流量下的一半，而 100% TCP 下的尾延迟相比 100% RDMA 流量高出 10 倍以上。与 TCP 相比，RDMA 展现出显著的延迟优势。图 3(c) 展示了该工作负载下每秒的平均 TX 暂停时长。仅观察到有限数量的 TX 暂停。当 TCP 带宽比例在 30 分钟时约为 50%，暂停时长达到峰值。总体而言，这些结果证明了我们 RDMA/TCP 混合机制的稳定性能。

![图 3](assets/WhenCloudStorageMeetsRDMA/figure-03.png)

**图 3：不同比例（TCP 从 0% 到 100%）下的 RDMA/TCP 混合部署测试。**

- **(a)** RDMA/TCP/BlockServer 的吞吐。
- **(b)** BlockServer 请求的延迟。
- **(c)** 平均 TX 暂停时长。

## 4 性能优化

### 4.1 性能障碍

盘古的性能优化旨在最小化延迟，同时最大化吞吐。

**RDMA 与存储协同设计。** 将 RDMA 协议栈与存储后端集成颇具挑战。它必须覆盖线程模型、内存管理和数据序列化等关键性能点。线程模型会因线程间通信开销而直接影响延迟。精心设计的内存管理和数据序列化是在数据访问过程中实现零复制的关键。下面简要介绍这些组件面向存储用途的设计。

用户态存储操作系统（USSOS）是一个统一的用户态存储软件平台，旨在支持 NVMe SSD 和持久内存等新型存储介质。其设计原则（例如内存管理、共享内存机制和用户态驱动）基于知名的用户态技术（例如 DPDK [19] 和 SPDK [42]）。相关测试表明，在盘古中启用 USSOS 平均可将 CPU 效率提高 5 倍以上。

作为 USSOS 的核心部分，用户态存储文件系统（USSFS）是一款面向 SSD 设计的高性能本地文件系统。USSFS 运行在用户态，因此能够绕过内核，避免用户态与内核态之间切换的开销。USSOS 将磁盘划分为“chunk”，ChunkServer 在其 API（例如创建、封存和删除）中使用这些 chunk。USSOS 直接将数据和元数据写入磁盘，并使用轮询感知完成事件。对于不同块大小，与 Ext4 文件系统相比，USSFS 可将 IOPS 提高 4–10 倍。

运行至完成（run-to-completion）模型被认为是将 RDMA 网络栈与存储栈集成的最优方法。此前讨论 disaggregated storage 的研究已经探索过该模型（例如 Reflex [25]、i10 [16]）。然而，这些研究是在 2017 年将 RDMA 引入盘古之后才发表的。Reflex 和 i10 关注远程直接 I/O，而盘古中的 ChunkServer 则作为分布式存储的本地存储引擎使用。Google 的 Snap [31] 利用一个独立的网络进程来统一网络功能并减少网络连接数量。

**100Gbps 网络下的内存瓶颈。** 部署 100Gbps 网络可以实现更低延迟和更高吞吐。随着网络速度提高，内存吞吐现在成为我们系统中的瓶颈。

为了获得内存访问吞吐的上界，我们使用 Intel Memory Latency Checker（MLC）工具 [20] 测试内存吞吐。表 3 详细列出了测得的硬件资源使用情况。在我们的测试中，1:1 读写比例下可达到的最大内存带宽为 61GB/s。然而，盘古工作负载下的平均内存吞吐已经达到 29GB/s + 28GB/s = 57GB/s。这表明瓶颈是内存，而不是网络。

通过监控盘古中的内存使用情况，我们确定校验和数据复制过程都需要优化。数据完整性是分布式存储最重要的特性之一。盘古采用循环冗余校验（CRC）进行应用级数据校验。如图 4 所示，接收到的数据被拆分为 4KB 块，并为每个块添加 4B 的 CRC 值和 44B 的间隙。由于计算应用于整个数据集，该操作是内存和计算密集型的。数据写入磁盘时还会被复制，以加入 CRC 尾部。由于 RDMA 的远程内存访问语义，其他组件中不会执行复制。

**表 3：在 1:1 读写比例下，盘古在 100Gbps 网络中的实测资源利用率。**

| 组件 | 平均利用率 | 峰值利用率 | 最大物理容量 |
|---|---:|---:|---:|
| 物理 CPU 利用率 | 66% | 70% | 100% |
| 内存读/写吞吐 | 28GB/s / 29GB/s | 33GB/s / 32GB/s | 合计 61GB/s（1:1 读写） |
| SSD PCIe 吞吐（socket 0 + socket 1） | 550MB/s + 550MB/s | 1000MB/s + 1000MB/s | 3.938GB/s + 3.938GB/s |
| 网络 PCIe RX 吞吐 | 10GB/s | 11GB/s | 15.754GB/s |
| 网络 PCIe TX 吞吐 | 8GB/s | 9GB/s | 15.754GB/s |

![图 4](assets/WhenCloudStorageMeetsRDMA/figure-04.png)

**图 4：CRC 可能触发数据复制。**

![图 5](assets/WhenCloudStorageMeetsRDMA/figure-05.png)

**图 5：网络/存储一体化处理。**

**大量 QP。** 过去，我们在盘古的运行线程之间采用全互联（full-mesh）链路模式，以最大化吞吐并最小化延迟（图 6(a)）。假设每个 ChunkServer 有 14 个线程，每个 BlockServer 有 8 个线程，并且每个节点同时包含 ChunkServer 和 BlockServer。在一个包含 100 个存储节点的集群中，全互联模式下每个节点可能有 14×8×2×99 = 22,176 个 QP。由于缓存未命中，RNIC 在 QP 数量很大时性能会急剧下降 [21]。尤其是 RX 暂停（即收到的 PFC 暂停帧）数量会非常高。

已有研究也展示了同样的问题 [10,23,47]。为了解决该问题，FaSST [24] 在线程之间共享 QP，但这会因线程间的 QP 锁竞争而降低 CPU 效率和性能。另一种启发式方法是加入一个专用代理线程来管理所有接收和发送请求 [41]。然而，切换到专用代理线程或从该线程切回都会增加延迟。此外，单线程难以占满整个网络带宽。而且，代理方案对底层 RDMA 库并不透明。

![图 6](assets/WhenCloudStorageMeetsRDMA/figure-06.png)

**图 6：用于发送/接收 RPC 请求的不同链路模式。**

- **(a)** 全互联模式。
- **(b)** 共享链路模式。

### 4.2 设计

盘古中与性能相关的设计基于软硬件协同设计原则，以尽量减少性能开销。

**存储与 RDMA 统一的运行至完成栈。** 我们在存储和网络两侧都采用运行至完成线程模型，以实现低延迟。图 5 展示了处理请求的过程。当节点收到写 RPC 时，RNIC 通过 DMA 将其投递到用户态。RPC 框架通过轮询获取该请求，随后将其交给 ChunkServer 模块处理。ChunkServer 接着通知 USSFS 为该请求分配一个“chunk”资源。最后，用户态驱动与 NVMe SSD 交互以存储数据。这些操作通常在没有线程切换的单个服务器线程中完成。这种运行至完成模型将延迟降至最低。为了减少大型作业造成的阻塞时间，大 I/O 请求在由应用提交时会被拆分为更小的请求。这一优化确保对 I/O 信号做出快速响应。针对大 I/O 请求的另一项优化策略是将辅助工作（例如格式化和 CRC 计算）交给非 I/O 线程，由后者随后处理。这些优化将典型存储请求（例如 4KB 大小）的平均延迟降至 30µs 以内。

数据格式统一为 I/O 向量。I/O 向量在网络中通过单条 RDMA verb，利用分散-聚集 DMA（通过一次中断传输不连续数据）进行无复制传输。由于 RDMA 语义，不需要进行序列化。

**零复制与 CRC 卸载。** 如 §4.1 所述，在盘古中，由于每个 4KB chunk 都要经过校验并附加 CRC 尾部，数据必须在 I/O 路径上复制一次。这里，我们利用 RNIC 的用户态内存注册（UMR）[32] 特性来避免这种数据复制。UMR 可以通过定义适当的内存键，在远端分散 RDMA 数据。因此，数据可以按照存储应用格式进行格式化和组织。我们使用 UMR 将发送端的连续数据重映射到接收端的 I/O 缓冲区；该缓冲区中每个单元包含 4KB 数据、4B 尾部和 44B 间隙。完成 CRC 计算后，填充好的 I/O 缓冲区可以直接用于磁盘写入。此外，CRC 计算可以卸载到具备相应能力的 RNIC（例如 Mellanox CX-5），从而降低 CPU 和内存使用量。4KB 数据被投递到 RNIC，随后生成 4B CRC 校验和。

**共享链路。** 我们采用共享链路模式，这是减少盘古中 QP 数量的有效方案。共享链路模式在应用层实现，不修改 RDMA 库。目标节点中的每个源节点线程都分配一个对应线程（图 6(b)）。该线程发往目标节点的请求会发送给其对应线程，后者随后将请求分发给正确的目标线程。

考虑一个具有 N 个线程的守护进程，每个线程轮询 N 个请求/响应队列以获取请求/响应。注意，每个请求/响应队列只有一个生产者/消费者。因此，我们为每个请求/响应队列使用无锁队列，以避免竞争。根据我们的测试，该设计约增加 0.3µs 延迟。在共享链路模式下，当源线程发送过多请求时，对应线程在请求分发期间会产生资源开销。盘古支持共享组，节点中的线程可以划分为若干组。一个对应线程只转发其组成员的请求。回到前面的例子，All Shared 模式下的 QP 数量现在降至 (8+8)×99 = 1,584。如果将线程划分为 2 个共享组，QP 数量将为 (8×2+8×2)×99 = 3,168。

### 4.3 评估

![图 7](assets/WhenCloudStorageMeetsRDMA/figure-07.png)

**图 7：UMR 零复制与 CRC 卸载的性能。** (a) 内存带宽；(b) 吞吐量。

**零复制与 CRC 卸载。** 我们使用 16 个作业、64 个 I/O 深度的 FIO，在单个 ChunkServer 上测试一个虚拟 I/O 块设备。图 7(a) 展示了使用 UMR 零复制和 CRC 卸载时的内存带宽使用情况（包括读/写任务）。内存带宽使用量降低了 30% 以上，表明这些措施能够缓解内存使用压力。图 7(b) 展示了优化后吞吐量的提升。对于 128KB 的块大小，单个 ChunkServer 线程的吞吐量提升约 200%。

**共享链路。** 我们使用若干共享 QP 组，在由 198 个计算节点和 93 个存储节点组成的集群中测试共享链路模式。后台负载由 8 个线程、8 个 I/O 深度的 4KB 随机写组成。图 8(a) 展示了 All Shared、2 Shared Groups 和 4 Shared Groups 三种模式下的吞吐量，可以看到存在性能权衡。All Shared 模式的吞吐量略低，但产生的 PFC 暂停次数最少。需要注意的是，All Shared 模式在第 5 分钟和第 24 分钟出现的带宽下降，是由盘古的垃圾回收机制造成的。图 8(b) 分别展示了 1、2、4 个共享组时的 TX 暂停时长。组数越少，QP 数量越少，产生的 PFC 暂停也越少。在我们的规模和配置框架中，采用 All Shared Group 模式。

![图 8](assets/WhenCloudStorageMeetsRDMA/figure-08.png)

**图 8：不同线程组类型的吞吐量与暂停情况。** (a) 不同线程组的吞吐量；(b) 不同线程组的暂停时长。

## 5 可用性保障

### 5.1 PFC 风暴

**一种新型 PFC 风暴。** 此前在 [13] 中讨论的 PFC 风暴源自网卡（NIC），其根本原因是接收流水线中的缺陷。图 9(a) 描绘了这种 PFC 风暴的几个阶段：(1) 该缺陷减慢了 NIC 的接收处理速度，使网卡缓冲区被填满；(2) NIC 向与其相连的 ToR 交换机发送 PFC 暂停帧，以防止丢包；(3) ToR 交换机暂停发送；(4) ToR 交换机的缓冲区被填满，并开始发送 PFC 暂停帧；以及 (5) 受害端口被暂停，无法继续发送。

在盘古中运行 RDMA 时，我们遇到了另一种类型的 PFC 风暴。其根本原因是某一特定厂商的交换机硬件缺陷。该缺陷会把无损优先级队列的交换速率降至极低水平。图 9 对这两类 PFC 风暴进行了比较。举例来说，我们假设缺陷发生在某台 ToR 交换机的下行端口上：(1) 由于发送速率过低，交换机的缓冲区被填满；(2) 交换机向与其相连的端口发送 PFC 暂停帧；(3) 其他交换机和 NIC 停止发送。与该 ToR 交换机相连的 Leaf 交换机和 NIC 会持续收到暂停帧，因此风暴随之扩散。

![图 9](assets/WhenCloudStorageMeetsRDMA/figure-09.png)

**图 9：不同类型的 PFC 风暴。** (a) PFC 风暴源自 NIC。(b) PFC 风暴源自交换机。

**现有解决方案。** Guo 等人 [13] 构建了一个基于 NIC 的看门狗，用于持续监测已发送的暂停帧，并在必要时禁用 PFC 机制。此外，交换机上也部署了看门狗，当交换机持续收到暂停帧且无法排空排队的数据包时，看门狗会禁用 PFC 机制。随后，如果在特定时间段内不再出现暂停帧，交换机可以重新启用 PFC。因此，在上述阶段 (2) 中，可以通过这两个看门狗控制 PFC 风暴。

然而，该方案无法彻底解决源自交换机的 PFC 风暴。具体而言，NIC 上的 TX 暂停看门狗不会起作用，因为 NIC 只会从交换机接收 PFC 风暴。此外，当前交换机硬件不支持监测暂停帧的发送。如果某台 ToR 交换机上发生风暴，即使其他交换机上的看门狗能够阻止风暴进一步扩散，该 ToR 交换机仍会继续向机架内的终端主机发送暂停帧。经由这台 ToR 交换机的 RDMA 流量因此会被阻塞。

**挑战。** 这种新型 PFC 风暴使 Guo 等人的方案失效，因为该方案侧重于隔离 PFC 暂停帧的来源，以防止风暴扩散。当来源是 ToR 交换机时，由于该 ToR 下的所有主机都会被风暴暂停，这种方法就会失败。因此，为了实现高可用性，盘古需要一种通用解决方案来处理所有类型的 PFC 风暴，尤其是那些原因未知的风暴。

在解决 PFC 风暴的同时确保盘古的服务质量具有挑战性。PFC 风暴检测必须及时且准确，才能迅速保护网络流量。在可用性方面，PFC 风暴的整体收敛时间应控制在至多分钟级。

### 5.2 设计

我们处理 PFC 风暴的设计原则是尽可能快速地逃离。尽管已有新的 PFC 风暴解决方案 [11, 21, 26]，但出于实际考虑（§2.3），我们仍然采用工程层面的变通方案。

在盘古中，每块 NIC 都会监测收到的 PFC 暂停帧。对于持续出现的暂停帧，NIC 会判定存在 PFC 风暴。发生 PFC 风暴时，管理员可以使用两种变通方案。

**变通方案 1：关停。** 该方案称为“关停”方案，会关闭受 PFC 风暴影响的 NIC 端口数秒。双归（dual-home）拓扑为 PFC 风暴提供了紧急逃生路径，QP 会断开，并通过另一个端口重新连接。该方法与缩短 QP 超时时间的优化配合使用。该优化将在 §6.2 中进一步讨论。尽管该方案简单有效，但由于会损失一半带宽，因此并非最优。
**变通方案 2：RDMA/TCP 切换。** 在该方案中，PFC 风暴中受影响的 RDMA 链路会被切换为 TCP 链路。与关停方案相比，该方案涉及更复杂的流程，但能够保留可用带宽。我们采用一种类似于 PingMesh [14] 的方法来检测 PFC 风暴中受影响的 RDMA 链路。每隔 T ms，每个工作线程会选择一个服务器，并分别通过 RDMA 和 TCP 链路对其所有线程执行 ping。如果 RDMA ping 失败而 TCP ping 成功超过 F 次，则该 RDMA 链路上的流量会被切换到 TCP 链路。一旦 RDMA ping 成功超过 S 次，已切换的 TCP 链路上的流量就会切回 RDMA 链路。当 T = 10 ms、F = 3 时，在一个包含 100 个存储节点的 podset 中，大约可在 10 秒内检测到异常的 RDMA 链路。通过将 RDMA 流量切换到 TCP 连接，吞吐量可以在不到 1 分钟内恢复到 90% 以上。

### 5.3 评估

我们通过将前述缺陷注入交换机来模拟多种情形下的 PFC 风暴，包括 ToR 和 Leaf 交换机上的上行/下行端口。RDMA/TCP 切换方案在所有情形下都表现出很强的性能。图 10 展示了由某台 ToR 交换机下行端口引发的 PFC 风暴的结果。需要注意的是，该 ToR 内部节点与 ToR 外部节点的行为不同。我们选择两个节点（一个位于 ToR 内，一个位于 ToR 外）来展示这种差异。在这种情况下，暂停帧会被发送到与该 ToR 交换机直接相连的 NIC 和 Leaf 交换机。

![图 10](assets/WhenCloudStorageMeetsRDMA/figure-10.png)

**图 10：两种不同 PFC 风暴解决方案的性能。** (a) RDMA/TCP 切换的吞吐量。(b) RDMA/TCP 切换的 CNP。(c) RDMA/TCP 切换的 PFC 暂停情况。(d) 关停方案的吞吐量。(e) 关停方案的 CNP。(f) 关停方案的 PFC 暂停情况。

关停方案会在因 RX 暂停帧过多而发生时，通过看门狗关闭 NIC。随后，RDMA 链路会通过另一块 NIC 端口重新连接，从而恢复流量。需要注意的是，由于系统负载（在 0 分钟时）大于单个端口（25Gbps）的可用带宽，拥塞通知包（CNP）和 PFC 帧的计数会逐渐增加。系统随后会在约 30 分钟内达到新的平衡。然而，关停方案存在若干限制。例如，计算节点的请求可能无法在 1 分钟内得到响应（即应用感知到的 I/O 挂起）。Leaf 或 ToR 交换机的下行链路故障可能导致数十到数百个挂起请求。此外，关闭端口本身是一种激进操作。由于意外的暂停帧，数百个端口可能被关闭。这种风险本身就可能影响大量节点的可用性。

RDMA/TCP 切换方案会将经过故障交换机的 RDMA 流量切换到 TCP。随后，RDMA 链路会因超时而断开。QP 会分别分布到服务器的两个 NIC 端口上，因此 RDMA 链路可能需要多次尝试才能成功重连。需要注意的是，尽管 ToR 中的暂停风暴并未终止，但它不会进一步扩散，因为相邻交换机端口会通过 RX 暂停看门狗转变为有损模式。在迁移到 TCP 的过程中，流量吞吐量不会受到影响，也不会出现 I/O 挂起。

## 6 SLA 维护

### 6.1 盘古中的 SLA

众所周知，网络故障很难定位和修复。网络故障的原因包括配置错误、硬件/软件缺陷以及链路错误。例如，交换机访问控制列表（ACL）的错误配置可能只影响特定流，而其他流仍正常运行 [28, 45]。相比之下，发生在存储设备或节点上的故障通常可以较容易地定位。有时网络故障可能并不明显。理想情况下，当节点发生故障时，心跳机制应确保该节点上服务守护进程（BlockServer 和 ChunkServer）的不可用状态能够通知其主控进程（BlockMaster 和 PanguMaster）。然而，实际情况可能更加复杂，仅靠心跳无法检测到。连接可能遭遇间歇性丢包或较长延迟，而不是简单的中断。我们还识别出一种有趣的故障类型：少量链路会在短时间内（例如数秒）在 up 和 down 状态之间抖动。这会导致 I/O 请求的尾延迟极高，称为慢 I/O（例如存储客户端的延迟超过 1 秒）。由于多种原因，我们每天都会观察到数百次慢 I/O。链路抖动的根本原因包括光端口积尘、物理接口松动、硬件老化等。

**此前关于网络故障的研究。** 大多数既有研究侧重于确定网络故障的位置（例如 Pingmesh [14] 和 007 [1]）。这些解决方案关注系统网络，能够及时发现网络错误。然而，工程师可能仍需花费数小时来手动检查、修复和更换故障交换机与链路。云存储需要一种将存储和网络功能模块集成起来的方法，以在故障情形下确保稳定的服务质量。

### 6.2 设计

我们的 SLA 设计原则是：只要有用，就利用存储语义。分布式存储设计了冗余机制，并通过存储语义衡量其性能。这些语义（例如数据副本和分布式放置）可以在故障期间被利用，以提升系统性能。

**网络集成监控服务。** 监控是分布式系统不可或缺的组成部分。全面的监控系统对于在生产存储系统中安全部署 RDMA 以及实现可靠性能至关重要。

配置和计数器都必须被监控。NIC 配置包括系统环境、PFC/ECN/QoS 配置以及若干链路配置。盘古会自动检查、收集并报告可疑项。检查潜在的配置错误可以减少配置和环境错误。例如，意外重启和软件升级可能会重置 QoS、PFC、DCQCN [52] 配置，并影响系统性能。监控可以发现此类情况，并帮助提前修复。

计数器包括存储系统性能计数器（例如 IOPS/延迟）和网络计数器（例如 CNP 发送/处理数量、TX/RX 暂停以及 NIC 上的 RDMA 错误）。拥塞控制计数器超过阈值时，监控守护进程可以向工程师发送告警，以便诊断和修复。同时监控存储和网络指标对于错误诊断和性能可预测性至关重要。诸如尾延迟、慢 I/O 和排队时间等存储指标可以直接反映系统状态。此外，监控系统性能也有助于定位错误。例如，网络指标无法快速反映 §6.1 中描述的链路抖动问题。然而，通过监控存储应用端点上的慢 I/O，可以很容易地定位该问题。

**更快地检测连接故障超时。** 网络故障的基本解决方案是通过备用路径重新连接。由于我们采用双归拓扑，网络的每个单点故障都可以通过不同路径绕过。因此，QP 的超时时长对于提升故障期间的系统性能至关重要。在 NIC 手册中，QP 的超时时长按 `4µs × 2^timeout × 2^retry_cnt` 计算，其中 `timeout` 和 `retry_cnt` 分别表示重传超时值和重传次数。最初，该值是硬件中配置的常量（约 16 秒），无法更改。我们与 NIC 供应商合作修复了这一缺陷。通过为 QP 使用更小的超时值，网络故障期间重新连接所需的操作时间缩短了 4 倍。

另一种变通方法是修改 QP 的源端口（而不是直接重新连接）来改变连接路径。这可以加快故障切换期间的链路恢复。然而，要有效更改 QP 源端口，需要比盘古当前部署版本更新的 NIC 固件（MLNX OFED 4.7 或更新版本）。我们将这一挑战留待未来工作。

**黑名单。** 我们在盘古中采用黑名单机制，以进一步提升故障切换情形下的服务质量。BlockMaster 会从客户端收集 I/O 错误（包括超时）和慢 I/O 信息。如果某台 BlockServer 收到来自多个客户端的大量慢 I/O/错误 I/O，主控进程会将其暂时加入黑名单。触发黑名单所需的客户端数量以及慢 I/O/错误 I/O 数量会根据集群规模进行配置。为了确保可靠性，黑名单中的 BlockServer 最大数量通常很小（例如 3 台主机）。该黑名单机制会暂时隔离服务质量较差的 BlockServer。系统性能不会受到影响，工程师也有足够时间解决问题。

### 6.3 盘古的日常运维方案

盘古的日常运维依赖这些模块协同工作。监控系统收集并反映盘古的状态。如果观察到异常网络指标或 I/O 指标，监控系统会尝试定位并将其报告给管理员。对于链路错误等意外故障，较小的 QP 超时可以缩短故障恢复所需时间。黑名单机制能够判断并隔离服务质量较差的节点。遵循这些设计和运维框架规范，我们支持 RDMA 的盘古系统在过去两年中未发生任何重大故障。

## 7 经验与未来工作

**监控无损 RDMA 中的 NACK。** 由于存在 PFC 风险，在无损网络上运行 RDMA 很困难。然而，无损网络提高了 NACK 事件作为网络错误位置指标的有效性，因为 NACK 在无损网络中通常很少见。

为了检测和定位网络问题，我们在盘古中构建了一个基于丢包的子系统。具体而言，我们会收集 RNIC 上的乱序（OOS）计数器和交换机上的丢包计数器。根据丢包是否被交换机计数器记录，可将其分为显式丢包和隐式丢包。前者通过检查交换机计数器很容易定位。然而，确定后者的位置较为复杂，因为 RNIC 计数器无法区分不同流。通过监控网络中的 NACK，我们可以提取流的五元组并定位问题根源。

**构建系统级基准测试。** 为了评估系统网络性能和 SLA，必须构建具有代表性的基准测试。仅基于网络指标构建基准测试很简单。然而，副本完成时间、慢 I/O 和故障恢复等存储特性不应被忽略。为了衡量存储系统性能和 SLA，我们在存储服务层面构建了一个基准测试。系统评估指标包括 FIO 延迟、IOPS、存在网络错误时的 SLA 等。盘古的每次升级（网络及其他组件）都会使用该基准进行评估，以便我们衡量整体系统性能。

**故障切换场景下的拥塞控制。** 在 §3 中，我们介绍了盘古采用的双归拓扑。双归拓扑对故障切换场景也至关重要，因为它提供了 NIC 上的备用路径。然而，在实践中部署双归拓扑时，我们遇到了一个问题。根据我们的测试，当一台 ToR 交换机宕机时，每秒的 RX 暂停时长可能增加到 200ms。这是由于流量从故障 ToR 交换机转移到另一台交换机所致。在这种非对称拓扑下，DCQCN 对流量突发的处理效果很差。我们调整了若干 DCQCN 参数作为临时解决方案，并利用流体模型 [53] 分析可选方案，包括取消 Fast Recovery 阶段和延长速率增长持续时间。当移除 DCQCN 中的 Fast Recovery 阶段时，暂停可以消除，但由于流速率恢复缓慢，流的尾延迟会增加。相比之下，延长速率增长持续时间可以大幅减少暂停，而只会略微增加流的尾延迟。根据我们的经验，延长 DCQCN 中的速率增长持续时间对存储流量模式有效。带宽会略有下降，而 RX 暂停次数会显著减少。

DCQCN 在故障切换场景（例如非对称拓扑和流量突发）中的这一问题，表明其设计在拥塞控制中的重要作用。我们采用参数调优来修复该问题，代价是轻微的性能损失。存储网络仍然需要一种灵活、健壮且实现良好的拥塞控制机制，能够在所有场景下良好运行。2019 年，阿里巴巴设计了 HPCC [30]，这是一种面向 RDMA 网络的新型拥塞控制算法。将 HPCC 适配并集成到存储网络中留待未来工作。

**RDMA Read 处理缓慢。** 盘古中的大多数大型 RPC 都通过 RDMA READ 传输。我们观察到，当 NIC 在短时间内收到过多 RDMA 请求时，会发送大量 PFC 帧。这是由于缓存未命中导致接收过程变慢。当 NIC 准备执行 RDMA READ 时，它会访问缓存中的 QP 上下文。处理大量 RDMA READ 会消耗过多的缓存资源。当 RX 速率较慢时，NIC 会发送 PFC 暂停帧以防止丢包。我们目前正与 RNIC 供应商合作解决该问题。

**存储中的有损 RDMA。** Mellanox CX-5 和 CX-6 RNIC 支持有损 RDMA。需要注意的是，CX-6 支持选择性重传（SR）。SR 可能是有效消除 PFC 所需的最终步骤。有损 RDMA 的构建是所有基于 RDMA 系统的重点。我们在盘古上对有损 RDMA 进行了长期测试，并将把它部署到新集群中。然而，在硬件资源有限且不支持 SR 的早期 RNIC（例如 CX-4）上启用有损特性很困难，而且许多生产环境的 RDMA 系统仍在使用早期 RNIC。

**NVMe-Over-Fabric。** 盘古中的 ChunkServer 数据流由 CPU 处理。然而，借助 NVMe-Over-Fabric，NIC 可以直接将收到的数据写入 NVMe SSD。这种绕过 CPU 的方案可以节省 CPU 成本并降低延迟。我们目前正在基于 NVMe-Over-Fabrics 构建专用的存储协议（及相应硬件）。面向盘古、具备硬件支持的定制存储协议可以提供更高的灵活性和控制能力。

## 8 相关工作

**RDMA 中的 PFC。** PFC 风暴是 RDMA 最广为人知的问题。若干研究 [11, 30, 52] 侧重于控制网络拥塞，以减少产生的 PFC 暂停次数。DCQCN [52] 已集成到 Mellanox RNIC 中。在盘古中，我们调整了 DCQCN 的若干参数，以提升其在故障切换场景中的性能。然而，由于硬件缺陷，PFC 风暴仍会发生 [13]。本文介绍了一种源自交换机的不同硬件缺陷。现有的 PFC 风暴缓解方案包括死锁消除 [38] 和性能优化 [46]。这些方案需要修改交换机。在盘古中，我们通过将受影响链路从 RDMA 切换到 TCP 来对抗 PFC 风暴，无需对交换机做任何修改。

**系统与网络协同设计。** 近年来，采用系统与网络协同设计的工作越来越多，包括 RPC 系统 [21, 47]、分布式内存系统 [39]、键值存储 [22]、分布式数据库与事务处理系统 [6] 以及图处理系统 [40]。我们在盘古中协同设计了存储系统与 RDMA。据我们所知，我们是首批分享在大型分布式存储系统中使用 RDMA 网络经验的工作。

## 9 结论

作为一个分布式存储系统，盘古已在十多年间为阿里巴巴内部和外部的租户提供存储服务。为了克服高速存储介质不断发展和业务需求持续增长带来的挑战，我们将 RDMA 集成到盘古的存储网络中，为不同类型的 PFC 风暴提供通用解决方案。这使 RDMA 得以安全部署。盘古通过解决内存带宽瓶颈和 QP 数量爆炸等若干新问题，成功迁移到 100Gbps 网络。此外，我们提升了盘古在故障切换情形下的系统性能。

## 致谢

我们衷心感谢 Yiying Zhang 对本文的指导。我们也感谢匿名审稿人提出的建设性建议。Yixiao Gao 和 Chen Tian 的部分工作得到国家重点研发计划 2018YFB1003505、国家自然科学基金项目 61772265、61802172 和 62072228、中央高校基本科研业务费项目 14380073、新型软件技术与产业化协同创新中心以及江苏省创新创业（双创）计划的支持。

## 参考文献

本文档整理自论文 References，共 53 条；书目信息保持英文，序号与原文 [1]–[53] 一一对应，并已清理 PDF 页眉页脚、换行和断词。

1. Behnaz Arzani, Selim Ciraci, Luiz Chamon, Yibo Zhu, Hongqiang (Harry) Liu, Jitu Padhye, Boon Thau Loo, and Geoff Outhred. 007: Democratically finding the cause of packet drops. In 15th USENIX Symposium on Networked Systems Design and Implementation (NSDI 18), pages 419–435, Renton, WA, April 2018. USENIX Association.
2. Amazon AWS. Summary of the Amazon S3 service disruption in the Northern Virginia (us-east-1) region. https://www.usatoday.com/story/tech/news/2017/02/28/amazons-cloud-service-goes-down-sites-scramble/98530914/, 2020.
3. Amazon AWS. Summary of the Amazon S3 service disruption in the Northern Virginia (us-east-1) region. https://aws.amazon.com/cn/message/41926/, 2020.
4. Microsoft Azure. Azure status history. https://status.azure.com/status/history/, 2020.
5. Buzzfeed. Buzzfeed website. https://www.buzzfeed.com/, 2020.
6. Yanzhe Chen, Xingda Wei, Jiaxin Shi, Rong Chen, and Haibo Chen. Fast and general distributed transactions using RDMA and HTM. In Proceedings of the Eleventh European Conference on Computer Systems, page 26. ACM, 2016.
7. Inho Cho, Keon Jang, and Dongsu Han. Credit-scheduled delay-bounded congestion control for data centers. In Proceedings of the Conference of the ACM Special Interest Group on Data Communication, pages 239–252. ACM, 2017.
8. Alibaba Cloud. How does cloud empower Double 11 Shopping Festival. https://resource.alibabacloud.com/event/detail?id=1281, 2020.
9. Google Cloud. Google cloud networking incident no.19005. https://status.cloud.google.com/incident/cloud-networking/19005, 2020.
10. Aleksandar Dragojević, Dushyanth Narayanan, Orion Hodson, and Miguel Castro. Farm: Fast remote memory. In Proceedings of the 11th USENIX Conference on Networked Systems Design and Implementation, pages 401–414, 2014.
11. Yixiao Gao, Yuchen Yang, Tian Chen, Jiaqi Zheng, Bing Mao, and Guihai Chen. DCQCN+: Taming large-scale incast congestion in RDMA over Ethernet networks. In 2018 IEEE 26th International Conference on Network Protocols (ICNP), pages 110–120. IEEE, 2018.
12. Alibaba Group. Alibaba group website. https://www.alibabagroup.com/en/global/home, 1999–2020.
13. Chuanxiong Guo, Haitao Wu, Zhong Deng, Gaurav Soni, Jianxi Ye, Jitu Padhye, and Marina Lipshteyn. RDMA over commodity Ethernet at scale. In Proceedings of the 2016 conference on ACM SIGCOMM 2016 Conference, pages 202–215. ACM, 2016.
14. Chuanxiong Guo, Lihua Yuan, Dong Xiang, Yingnong Dang, Ray Huang, Dave Maltz, Zhaoyi Liu, Vin Wang, Bin Pang, Hua Chen, et al. Pingmesh: A large-scale system for data center network latency measurement and analysis. In ACM SIGCOMM Computer Communication Review, volume 45, pages 139–152. ACM, 2015.
15. Mark Handley, Costin Raiciu, Alexandru Agache, Andrei Voinescu, Andrew W. Moore, Gianni Antichi, and Marcin Wójcik. Re-architecting datacenter networks and stacks for low latency and high performance. In Proceedings of the Conference of the ACM Special Interest Group on Data Communication, pages 29–42. ACM, 2017.
16. Jaehyun Hwang, Qizhe Cai, Ao Tang, and Rachit Agarwal. TCP ≈ RDMA: CPU-efficient remote storage access with i10. In 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI 20), pages 127–140, Santa Clara, CA, February 2020. USENIX Association.
17. Alibaba Inc. Block storage performance. https://www.alibabacloud.com/help/doc-detail/25382.html?spm=a2c5t.10695662.1996646101.searchclickresult.458e478fYtRYOO, 2018.
18. Alibaba Inc. Pangu, the high performance distributed file system by Alibaba Cloud. https://www.alibabacloud.com/blog/pangu-the-high-performance-distributed-file-system-by-alibaba-cloud_594059, 2018.
19. Intel. Data plane development kit. https://www.dpdk.org/, 2011.
20. Intel. Intel memory latency checker. https://software.intel.com/content/www/us/en/develop/articles/intelr-memory-latency-checker.html, 2020.
21. Anuj Kalia, Michael Kaminsky, and David Andersen. Datacenter RPCs can be general and fast. In USENIX NSDI, pages 1–16, 2019.
22. Anuj Kalia, Michael Kaminsky, and David G. Andersen. Using RDMA efficiently for key-value services. In ACM SIGCOMM Computer Communication Review, volume 44, pages 295–306. ACM, 2014.
23. Anuj Kalia, Michael Kaminsky, and David G. Andersen. Design guidelines for high performance RDMA systems. In 2016 USENIX Annual Technical Conference, page 437, 2016.
24. Anuj Kalia, Michael Kaminsky, and David G. Andersen. FaSST: Fast, scalable and simple distributed transactions with two-sided (RDMA) datagram RPCs. In OSDI, volume 16, pages 185–201, 2016.
25. Ana Klimovic, Heiner Litz, and Christos Kozyrakis. Reflex: Remote flash ≈ local flash. In Proceedings of the Twenty-Second International Conference on Architectural Support for Programming Languages and Operating Systems, ASPLOS ’17, page 345–359, New York, NY, USA, 2017. Association for Computing Machinery.
26. Yanfang Le, Brent Stephens, Arjun Singhvi, Aditya Akella, and Michael M. Swift. Rogue: RDMA over generic unconverged Ethernet. In SoCC, pages 225–236, 2018.
27. David Lee, S. Jamaloddin Golestani, and Mark John Karol. Prevention of deadlocks and livelocks in lossless, backpressured packet networks, February 22 2005. US Patent 6,859,435.
28. Dan Li, Songtao Wang, Konglin Zhu, and Shutao Xia. A survey of network update in SDN. Frontiers of Computer Science, 11(1):4–12, 2017.
29. Hao Li, Asim Kadav, Erik Kruus, and Cristian Ungureanu. Malt: Distributed data-parallelism for existing ML applications. In Proceedings of the Tenth European Conference on Computer Systems, page 3. ACM, 2015.
30. Yuliang Li, Rui Miao, Hongqiang Harry Liu, Yan Zhuang, Fei Feng, Lingbo Tang, Zheng Cao, Ming Zhang, Frank Kelly, Mohammad Alizadeh, et al. HPCC: High precision congestion control. In Proceedings of the ACM Special Interest Group on Data Communication, pages 44–58. ACM, 2019.
31. Michael Marty, Marc de Kruijf, Jacob Adriaens, Christopher Alfeld, Sean Bauer, Carlo Contavalli, Michael Dalton, Nandita Dukkipati, William C. Evans, Steve Gribble, Nicholas Kidd, Roman Kononov, Gautam Kumar, Carl Mauer, Emily Musick, Lena Olson, Erik Rubow, Michael Ryan, Kevin Springborn, Paul Turner, Valas Valancius, Xi Wang, and Amin Vahdat. Snap: A microkernel approach to host networking. In Proceedings of the 27th ACM Symposium on Operating Systems Principles, SOSP ’19, page 399–413, New York, NY, USA, 2019. Association for Computing Machinery.
32. Mellanox. Mellanox RDMA programming manual. https://www.mellanox.com/sites/default/files/related-docs/prod_software/RDMA_Aware_Programming_user_manual.pdf, 2015.
33. Christopher Mitchell, Yifeng Geng, and Jinyang Li. Using one-sided RDMA reads to build a fast, CPU-efficient key-value store. In USENIX Annual Technical Conference, pages 103–114, 2013.
34. Netflix. Netflix website. https://www.netflix.com/, 2020.
35. J. Niu, J. Xu, and L. Xie. Hybrid storage systems: A survey of architectures and algorithms. IEEE Access, 6:13385–13406, 2018.
36. Diego Ongaro and John Ousterhout. In search of an understandable consensus algorithm. In 2014 USENIX Annual Technical Conference (USENIX ATC 14), pages 305–319, Philadelphia, PA, June 2014. USENIX Association.
37. Pinterest. Pinterest website. https://www.pinterest.com/, 2020.
38. Kun Qian, Wenxue Cheng, Tong Zhang, and Fengyuan Ren. Gentle flow control: Avoiding deadlock in lossless networks. In Proceedings of the ACM Special Interest Group on Data Communication, pages 75–89. ACM, 2019.
39. Yizhou Shan, Shin-Yeh Tsai, and Yiying Zhang. Distributed shared persistent memory. In Proceedings of the 2017 Symposium on Cloud Computing, pages 323–337, 2017.
40. Jiaxin Shi, Youyang Yao, Rong Chen, Haibo Chen, and Feifei Li. Fast and concurrent RDF queries with RDMA-based distributed graph exploration. In 12th USENIX Symposium on Operating Systems Design and Implementation (OSDI 16), pages 317–332. USENIX Association, 2016.
41. Galen M. Shipman, Stephen Poole, Pavel Shamis, and Ishai Rabinovitz. X-SRQ—Improving scalability and performance of multi-core InfiniBand clusters. In European Parallel Virtual Machine/Message Passing Interface Users’ Group Meeting, pages 33–42. Springer, 2008.
42. SPDK. Storage performance development kit. https://www.spdk.io, 2020.
43. Spotify. Spotify website. https://www.spotify.com/, 2020.
44. Brent Stephens, Alan L. Cox, Ankit Singla, John Carter, Colin Dixon, and Wesley Felter. Practical DCB for improved data center networks. In IEEE INFOCOM 2014—IEEE Conference on Computer Communications, pages 1824–1832. IEEE, 2014.
45. Bingchuan Tian, Xinyi Zhang, Ennan Zhai, Hongqiang Harry Liu, Qiaobo Ye, Chunsheng Wang, Xin Wu, Zhiming Ji, Yihong Sang, Ming Zhang, Da Yu, Chen Tian, Haitao Zheng, and Ben Y. Zhao. Safely and automatically updating in-network ACL configurations with intent language. In Proceedings of the ACM Special Interest Group on Data Communication, SIGCOMM ’19, page 214–226, New York, NY, USA, 2019. Association for Computing Machinery.
46. C. Tian, B. Li, L. Qin, J. Zheng, J. Yang, W. Wang, G. Chen, and W. Dou. P-PFC: Reducing tail latency with predictive PFC in lossless data center networks. IEEE Transactions on Parallel and Distributed Systems, 31(6):1447–1459, 2020.
47. Shin-Yeh Tsai and Yiying Zhang. Lite kernel RDMA support for datacenter applications. In Proceedings of the 26th Symposium on Operating Systems Principles, pages 306–324. ACM, 2017.
48. Xingda Wei, Jiaxin Shi, Yanzhe Chen, Rong Chen, and Haibo Chen. Fast in-memory transaction processing using RDMA and HTM. In Proceedings of the 25th Symposium on Operating Systems Principles, pages 87–104. ACM, 2015.
49. Qiumin Xu, Huzefa Siyamwala, Mrinmoy Ghosh, Manu Awasthi, Tameesh Suri, Zvika Guz, Anahita Shayesteh, and Vijay Balakrishnan. Performance characterization of hyperscale applications on NVMe SSDs. In Proceedings of the 2015 ACM SIGMETRICS International Conference on Measurement and Modeling of Computer Systems, SIGMETRICS ’15, pages 473–474, New York, NY, USA, 2015. Association for Computing Machinery.
50. Yiying Zhang and Steven Swanson. A study of application performance with non-volatile main memory. In Symposium on Mass Storage Systems and Technologies, 2015.
51. Yang Zhao, Nai Xia, Chen Tian, Bo Li, Yizhou Tang, Yi Wang, Gong Zhang, Rui Li, and Alex X. Liu. Performance of container networking technologies. In Proceedings of the Workshop on Hot Topics in Container Networking and Networked Systems, HotConNet ’17, page 1–6, New York, NY, USA, 2017. Association for Computing Machinery.
52. Yibo Zhu, Haggai Eran, Daniel Firestone, Chuanxiong Guo, Marina Lipshteyn, Yehonatan Liron, Jitendra Padhye, Shachar Raindel, Mohamad Haj Yahia, and Ming Zhang. Congestion control for large-scale RDMA deployments. In Proceedings of the 2015 ACM Conference on Special Interest Group on Data Communication, SIGCOMM ’15, page 523–536, New York, NY, USA, 2015. Association for Computing Machinery.
53. Yibo Zhu, Monia Ghobadi, Vishal Misra, and Jitendra Padhye. ECN or delay: Lessons learnt from analysis of DCQCN and TIMELY. In Proceedings of the 12th International on Conference on emerging Networking EXperiments and Technologies, pages 313–327. ACM, 2016.
