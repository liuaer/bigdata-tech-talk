# Fisc：面向大规模云原生的文件系统

> **完整中文翻译**  
> 会议：21st USENIX Conference on File and Storage Technologies（FAST 2023）  
> 原文 PDF：[FAST_2023_062_Fisc_A_Large_scale_Cloud_native_oriented_File_System.pdf](<../papers/usenix/FAST/2023/FAST_2023_062_Fisc_A_Large_scale_Cloud_native_oriented_File_System.pdf>)  
> 说明：按原文章节完整翻译，保留图表、实验数据和参考文献。

Qiang Li⋄、Lulu Chen†⋄、Xiaoliang Wang‡、Shuo Huang⋄、Qiao Xiang⋆、
Yuanyuan Dong⋄、Wenhui Yao⋄、Minfei Huang⋄、Puyuan Yang⋄、Shanyang Liu⋄、
Zhaosheng Zhu⋄、Huayong Wang⋄、Haonan Qiu⋄、Derui Liu⋄、Shaozong Liu⋄、Yujie Zhou⋄、
Yaohui Wu⋄、Zhiwu Wu⋄、Shang Gao⋄、Chao Han⋄、Zicheng Luo⋄、Yuchao Shao⋄、
Gexiao Tian⋄、Zhongjie Wu⋄、Zheng Cao⋄、Jinbo Wu⋄、Jiwu Shu⋆、Jie Wu†、Jiesheng Wu⋄

⋄阿里巴巴集团，†复旦大学，‡南京大学，⋆厦门大学

## 摘要

尽管云原生技术取得了进展，现有分布式文件系统仍不适合多租户云原生应用，原因有两个。第一，这些系统的客户端通常是重量级的，导致容器之间的资源复用水平较低。第二，它们的架构基于网络网关，难以为云原生应用提供高效、高可用且可扩展的 I/O 服务。本文提出 Fisc，一种面向大规模云原生的分布式文件系统。Fisc 引入了三项关键设计：（1）轻量级文件系统客户端，通过两层资源聚合提高资源复用率；（2）存储感知分布式网关，提升 I/O 服务的性能、可用性和可扩展性；（3）基于数据处理单元（DPU）的 virtio-Fisc 设备，将关键功能卸载到硬件。Fisc 已在生产环境中部署超过三年，目前服务于运行在超过 300 万个核上的云应用。结果表明，与传统文件系统客户端相比，Fisc 客户端仅消耗 69% 的 CPU 资源。生产环境表明，在线搜索任务访问 Fisc 中的文件时，平均延迟低于 500 µs。

## 1 引言

许多应用，例如数据分析 [1]、机器学习 [2] 和事务型工作流 [3,4]，都部署在公有云中。新兴的云原生技术正将云中的虚拟化从虚拟机（VM）转向容器，并将提供给租户的抽象从资源（例如 CPU 和内存）上推到服务（例如数据库和对象存储服务）。因此，云服务提供商（CSP）必须重新思考其基础服务，以便为云原生应用提供高效、灵活的支持。

具体而言，文件系统（FS）就是这类基础服务之一，应用可以通过它存储和访问数据 [5–7]。租户通常以两种模式之一使用云中的 FS。他们要么购买云存储（例如 SSD）并部署自己的 FS，要么直接使用 CSP 提供的 FS 服务。随着 CSP 逐步从以服务器为中心的架构转向资源解耦架构，租户越来越多地采用第二种方式，因为它具有弹性、灵活性、按需计费和易用性 [6,8,9]。

文件系统需要重新设计，以支持云原生应用。现有分布式文件系统（例如 [5–7]）不适合多租户云原生应用，原因有两个。第一，这些系统中的客户端在容器之间的资源复用水平较低。这妨碍 CSP 实现高效率的资源利用，也使每台计算服务器难以支撑大量云原生应用容器。具体来说，这些客户端通常采用重量级设计来提供许多功能，包括与应用交互的接口、用于数据持久化和故障处理的存储协议、用于与数据节点和元数据主节点通信的网络相关功能，以及用于授权检查的安全相关功能。因此，每个客户端都需要预留许多独占资源，而一台服务器只能同时承载少量容器，导致资源利用效率低下。

第二，云中文件系统服务所采用的集中式网络网关无法满足云原生应用对性能、可用性和负载均衡的要求。网络网关是一种连接用户虚拟域中的客户端与 CSP 物理域中的后端代理的组件。这种基于网络网关的架构存在一系列局限，包括：（1）请求穿过网关时存在次优的毫秒级延迟；（2）由于不了解文件语义和存储协议，无法进行数据局部性优化和快速故障处理；（3）若不对客户端做侵入式修改，就无法兼容 RDMA 等高性能网络栈；（4）网络连接与文件之间存在负载均衡粒度差距。此外，为了匹配由数千个节点组成的大规模文件系统的吞吐量，CSP 将承担不可忽视的成本。Luna 和 Solar [10] 为阿里巴巴的 EBS 服务提出了存储网络栈。然而，它们只关注在 CSP 物理域内实现高性能，无法为用户虚拟域中的文件客户端到 CSP 物理域中的存储集群这一完整路径提供高性能。

**Fisc：一种面向云原生的文件系统。** 本文设计了 Fisc，一种面向云原生的分布式文件系统服务，以低成本为云原生应用提供高性能、高可用的存储服务。Fisc 由两个关键组件组成：轻量级客户端和存储感知分布式网关（SaDGW）。

第一，通过两层聚合，Fisc 将用户无感知的功能（例如网络栈和存储协议）移出容器中的客户端，并分别卸载到计算服务器的数据处理单元（DPU）和 CSP 的后端存储节点，以聚合这些资源。因此，用于这些功能的资源可以被充分复用，从而降低摊销成本。同时，由于每个客户端消耗的资源显著减少，一台计算服务器可以承载大量云原生应用容器。

第二，Fisc 引入 SaDGW，在计算服务器和存储服务器之间通过高性能网络栈 [10] 提供直接高速公路。具体而言，我们利用高速公路路径上的文件系统语义构建存储感知路由机制，以文件而不是网络流为粒度，将客户端的文件请求从前端租户虚拟域路由到后端 CSP 物理域。我们设计了一系列机制，例如存储感知故障处理和局部性感知读优化，以提高 Fisc 的可用性。我们还采用基于文件的细粒度调度机制，以均衡存储节点上各代理的负载。

**通过软硬件协同设计实现 Fisc。** 完全以软件实现轻量级客户端和 SaDGW 效率不高。因此，我们利用新兴的 DPU 实现客户端的一部分功能以及 SaDGW 的核心功能。我们在 DPU 中采用 virtio-Fisc 设备来卸载网络栈和存储协议，并提供从用户虚拟域容器到 CSP 物理域文件系统的安全、高效直通。我们还利用 DPU 中的快速路径加速 I/O 处理，从而进一步提升 Fisc 的性能。

**生产部署。** Fisc 已在生产数据中心网络（DCN）中部署三年，服务于阿里巴巴运行在超过 300 万个核上的应用。面向大规模开发，它基于 SaDGW 和 virtio-Fisc 设备提供了抽象虚拟 RPC（vRPC），这种接口易于使用，也可被函数即服务（FaaS）等其他云原生服务采用。与本地部署的 Pangu 客户端相比，Fisc 客户端的 CPU 和内存消耗分别降低了 69% 和 20%。可用性提升了一个数量级（例如，故障恢复时间从秒级缩短到 100 ms 级）。对于在线搜索查询服务，其在 Fisc 中的平均延迟和 P999 延迟分别低于 500 µs 和 60 ms。其平均延迟抖动低于 5%。

## 2 背景与动机

### 2.1 文件系统

文件系统（FS）是用户存储和访问数据的一项基础服务。不同公司在各自数据中心中开发了 Tectonic [7]、Colossus [5] 和 Pangu [6] 等大规模分布式文件系统。一般而言，它们由三部分组成：主节点、数据服务器和客户端。主节点管理数据服务器，并维护整个系统的元数据（例如文件命名空间以及文件块到数据服务器的映射）。数据服务器是存储节点，负责管理文件块，并将其数据存储到存储介质（例如 HDD 和 SSD）上。客户端与主节点交互以获取元数据，并与数据服务器交互以读写数据。需要注意的是，代表性大规模文件系统（例如 Tectonic [7] 和 Colossus [5]）中的客户端都是重量级的。它们提供复杂功能，不仅包括用于数据持久化和故障处理的存储协议，还包括与主节点和数据服务器的通信，以及授权等安全相关功能。

Pangu [11] 是阿里巴巴的大规模分布式存储系统，提供类似 HDFS [12] 的只追加文件语义。它作为阿里云的统一存储核心运行。多个业务（例如弹性块存储服务 [10,13]、对象存储服务 [14]、网络附加存储 [15] 和 MaxCompute [16]）构建在 Pangu 之上。它们采用 Pangu 客户端进行持久化的只追加文件存储，使用类似键值（key/value）的索引映射来更新数据，并使用垃圾回收机制压缩历史数据。

### 2.2 云原生

随着云原生技术（例如微服务、容器和无服务器计算）的发展，越来越多租户将应用部署到公有云中，并直接使用 CSP 提供的服务（例如数据库和对象存储服务）。2020 年，阿里巴巴还将其淘宝和天猫等所有核心业务迁移到云原生容器。云原生技术大幅简化了租户的开发和运维，并表现出两个特征。第一，由于使用细粒度容器替代 VM，一台计算服务器中的容器数量可以超过 1000 个 [17,18]，约为 VM 数量的 10 倍。第二，云原生技术将提供给租户的抽象从 VM 上推到服务。服务的实现对租户透明，但必须能在异构工作负载下提供高性能。为此，裸金属 DPU 越来越多地被用于加速云原生应用。例如，AWS 采用 Nitro [19]，阿里巴巴采用 X-Dragon [20,21]。这些裸金属 DPU 利用 virtio 技术进行 I/O 虚拟化，并能为广泛的云服务提供高性能支持。

### 2.3 动机

云原生应用为 CSP 提供文件系统服务带来了新的挑战。

![图 1：不同 I/O 带宽下 HDFS 客户端的 CPU 消耗](assets/Fisc/figure-01.png)

**图 1：不同 I/O 带宽下 HDFS 客户端的 CPU 消耗。**

**相互隔离的文件系统客户端导致资源利用率低下。** 在传统文件系统 [5,7] 中，一个客户端负责多项任务，包括可靠性和一致性存储协议、故障处理、网络相关功能以及授权相关功能。因此，应用通常会预先分配 I/O 线程，并为文件系统客户端预留内存资源和网络连接。由于容器中 FS 客户端的资源彼此隔离，CSP 的资源利用率很低。因此，在一台计算服务器中实现超过 1000 个容器的高密度十分困难。以一个运行在由三台 Intel(R) Xeon(R) Gold 5218 服务器组成的 Hadoop-2.10.2 集群中的 HDFS 客户端资源消耗为例。图 1 给出了 HDFS 客户端在不同读写带宽下的 CPU 消耗。即使客户端以 200 MB/s 的带宽写文件，它也会消耗 1.1 个 CPU 核。考虑一个典型场景：容器被分配两个核。这意味着超过 50% 的 CPU 资源花在 I/O 上。

我们有一个关键观察：不同 FS 客户端的许多通用功能（例如存储协议和网络栈）可以聚合起来，以实现更高效的资源共享。借助这种聚合，我们可以为不同租户提供轻量级文件系统接口，并简化 FS 客户端的维护和升级。

**网络网关成为瓶颈。** 云原生应用的 FS 客户端位于用户虚拟域，而文件系统位于 CSP 物理域。出于安全原因，客户端不能直接访问文件系统，而必须通过一个网络网关（即网络负载均衡器）访问数据。然而，这个网络网关无法在性能、可用性、负载均衡和成本方面满足云原生应用对文件服务的要求。

- **性能。** 对性能敏感的云原生应用（例如交互式应用 [22]）要求 100 µs 级的存储访问延迟。尽管 Pangu 等文件系统在后端集群中配备高性能 SSD 和 RDMA [6]，可提供 100 µs 级延迟，但在基于网络网关的架构中，一个 I/O 请求需要经过多个跳数，导致秒级或毫秒级延迟 [23,24]。
- **可用性。** 在存储系统发生故障（例如网络抖动和服务器宕机）时，云原生应用通常要求毫秒级恢复延迟 [25]。然而，使用网络网关时，由于文件与网络连接之间存在语义差距，文件系统只能支持秒级故障处理 [26,27]。具体而言，基于网络连接的服务等级协议（SLA）与文件系统基于文件的 SLA 存在本质差异。因此，在基于网络网关的架构中，很难利用存储协议来提高文件系统的可用性。
- **负载均衡。** 网络网关根据网络连接数将负载分配到不同代理。由于文件与连接之间存在语义差距，这可能导致代理之间的文件负载严重不均衡。例如，在阿里云的 NAS 服务中，代理之间的负载差异可高达十倍 [15]。此外，网关可能将读请求定向到不含所请求数据的存储服务器。该服务器必须将请求转发到另一个拥有该数据的存储服务器，这会放大流量。
- **成本。** 大规模文件系统需要大量专用于网络网关的硬件，以匹配其存储集群的总吞吐量，而该集群通常由数千个存储节点组成。假设有一个由 10,000 个存储节点组成的集群，每个节点配备 25×2 Gbps 网卡，则其总吞吐量为 500 Tbps。如果一台网络网关机器的吞吐量为 100 Gbps，则需要 5,000 台网关机器才能匹配集群的总吞吐量，这会给 CSP 带来不可忽视的成本。

## 3 Fisc 概览

本节概述 Fisc，包括其设计依据、架构和基本工作流。

### 3.1 设计依据

**聚合 FS 客户端的资源。** 资源聚合是云计算的本质，可以提高资源利用率，并提供弹性、高效、按需的云服务。与传统的资源密集型 FS 客户端不同，我们通过将存储协议和网络相关功能等卸载到 CSP 域（例如计算服务器和存储服务器上的 DPU），来聚合这些功能。同时，这种聚合使 CSP 能够为云原生应用提供带轻量级客户端的预留式接口。因此，一台计算服务器可以同时承载大量应用容器。

**存储感知分布式网关。** 我们没有使用集中式网络网关，而是采用分布式存储感知网关，在每台计算服务器及其对应的远程存储节点之间建立直接高速公路。该设计允许我们采用连接虚拟域和物理域的高性能网络协议。它还利用高速公路上的存储语义来提高文件访问请求的可用性和局部性，并保证存储节点之间的负载均衡。

**软硬件协同设计。** 为了提高文件系统服务的效率和性能，我们利用部署在物理服务器中的新兴 DPU。通过精心的软硬件协同设计，我们可以实现从虚拟域中的用户容器到 CSP 物理域文件系统的安全、高效直通。此外，我们还可以在 DPU 中引入快速路径来加速 I/O 处理。

### 3.2 架构

![图 2：Fisc 的架构](assets/Fisc/figure-02.png)

**图 2：Fisc 的架构。**

如图 2 所示，Fisc 由控制平面和数据平面组成。控制平面为租户提供开放 API，用于创建 Fisc FS 实例、将 Fisc FS 挂载到其 VM/容器，以及分配 virtio 设备以加速从虚拟域到物理域的直通。

Fisc 的数据平面由三层组成：接口层、存储感知分布式网关和持久化层。轻量级 Fisc 客户端位于前端，为应用提供 FS 服务接口。分布式存储感知网关（SaDGW）位于中间层，由每台计算服务器 DPU 中的 Fisc agent、每个存储节点中的 Fisc proxy，以及存储集群中的一组 Fisc proxy master 组成。Fisc proxy master 负责管理 Fisc proxy 和 Fisc agent。后端持久化层是 Pangu，负责处理请求并将数据持久化到存储介质中。

**轻量级 Fisc 客户端。** 客户端资源的聚合发生在每台计算服务器 DPU 中的 Fisc agent 以及每台存储服务器中的 Fisc proxy 处。我们剖析 FS 客户端的功能，并进行细致的聚合权衡，以决定这些功能应在何处聚合（即 Fisc agent 或 Fisc proxy）。我们还设计了相关机制来简化 Fisc 客户端的实现，并保持其不同版本软件库之间的兼容性。

**SaDGW。** 该网关通过 Fisc agent 与 Fisc proxy 之间的直接、高性能网络连接，充分发挥 100 µs 级高速 SSD 和 RDMA 技术的优势。基于每个 Fisc agent 中按文件粒度进行的路由，它利用路由上的存储语义消除网络与文件之间的差距，从而实现 P999 毫秒级 SLA。此外，它实现了局部性感知读机制，避免读流量放大，并将读吞吐量提高一倍。

**DPU 上的软硬件协同设计。** Fisc 提供 virtio-Fisc 设备，以建立从虚拟容器到物理存储集群的安全、高效直通。基于该设备，我们提出一种协同设计的 FPGA 缓存，作为快速路径进一步提升 Fisc 的性能。针对 DPU 资源稀缺的问题，我们还提出了 CPU、内存和网络方面的优化。

借助这三个模块，我们进一步为存储服务提供 vRPC（虚拟 RPC）抽象，云原生服务可以轻松采用该抽象。此外，Fisc 为在线搜索和离线训练等不同优先级应用采用端到端（E2E）QoS 机制。通过 proxy master 调度，Fisc 在 Fisc proxy 之间建立文件粒度的负载均衡，避免传统基于网络连接的调度所导致的不均衡。

### 3.3 Fisc 工作流

在控制平面中，当租户调用开放 API 创建 Fisc 实例时，Fisc 控制平面将该实例映射到后端 Pangu 文件系统，并将租户和挂载点的信息推送到部署在 Pangu 存储集群中的 Fisc proxy master。每当租户将挂载点挂接到 VM/容器时，Fisc proxy master 都会将 proxy 映射（即挂载点与 Fisc proxy 之间的映射）推送到 Fisc agent。最后，控制平面将 virtio-Fisc 设备挂接到相应的 VM/容器。

数据平面的工作流主要涉及带有细粒度路由表的 SaDGW。对于挂载点中文件的元操作请求，该请求会通过 virtio-Fisc 设备到达 Fisc agent。Fisc agent 根据挂载点与 Fisc proxy 之间的映射随机选择一个 Fisc proxy。如果这是对某个文件的打开（open）操作，则会使用该文件的文件句柄和 Fisc proxy 位置构建一条与该已打开文件关联的路由表项。之后，该文件后续的读/写请求将根据该路由表项进行路由。存储感知路由优化的更多细节见 §4.2。

## 4 设计与实现

### 4.1 轻量级 Fisc 客户端

我们采用轻量级 Fisc 客户端设计，将其大部分功能卸载到计算服务器 DPU 中的 Fisc agent 和存储节点上的 Fisc proxy。通过这种两层功能聚合，Fisc 实现了高水平的资源复用。此外，我们还引入了一种统一的基于 RPC 的方法来简化 Fisc 客户端的实现，以及一种类似 Protocol Buffers（PB）的机制来保持其不同版本之间的兼容性。

#### 4.1.1 函数卸载与聚合权衡

典型的重型文件系统客户端 [5–7] 提供四类功能：（1）文件接口与结构（例如 API 和文件句柄）；（2）存储相关协议（例如复制可靠性、数据一致性和失败处理）；（3）安全与认证（例如授权检查）；以及（4）网络相关协议（例如与数据节点或元数据节点之间的 RPC）。我们有一个关键观察：在云原生应用中，用户只关心第一类功能，其他功能的实现对用户是透明的。因此，我们可以将后三类功能移出 Fisc 客户端，并对它们进行聚合，以实现高水平的资源复用。然而，这些功能的聚合位置（即 Fisc agent 或 Fisc proxy）会极大影响复用效果。下面详细说明我们对不同功能的卸载设计。

**将网络相关功能卸载到 Fisc agent。** 我们将传统客户端的网络相关功能卸载到计算服务器 DPU 中的 Fisc agent。其动机是近期基于 DPU 的高性能网络栈（例如 Luna/Solar [10] 和 Nitro SRD [28]）在 CSP 物理域中取得的成功。具体而言，Fisc agent 扩展了 Luna/Solar 网络栈，并聚合同一计算服务器上多个 Fisc 客户端的网络连接。这大幅减少了每个客户端为网络相关操作所需预留的 CPU 和内存资源。

**将安全相关功能卸载到 Fisc agent。** 我们采用提前检查的设计，在 Fisc agent 收到 Fisc 客户端请求时执行安全检查（例如认证和授权）。与在网络网关代理处处理恶意流量的方法不同，该设计可阻止恶意流量消耗后端存储集群的资源。

**将存储协议功能卸载到 Fisc proxy。** 我们选择将存储协议功能卸载到存储集群中的 Fisc proxy，而不是 Fisc 客户端，原因有三点。第一，计算服务器中的 DPU 资源有限。在将资源用于网络相关功能、安全相关功能以及 virtio-Fisc 设备的裸金属虚拟化之后，DPU 没有足够资源来实现复杂的存储协议。第二，将这些功能卸载到存储集群，有助于让计算服务器与存储集群之间的存储流量经由存储集群内部的后端网络传输，从而节省计算存储分离架构中稀缺的网络资源。第三，这使我们能够在存储集群中采用面向存储的优化和硬件辅助加速，以提高整体系统性能并降低成本。

#### 4.1.2 简化与兼容性

实现文件系统客户端并保持其在不同版本软件库之间的兼容性颇具挑战，因为典型文件系统客户端拥有大量 API（例如 HDFS 客户端拥有 100 多个 API [29]）。我们引入了一种统一的基于 RPC 的方法来简化 Fisc 客户端的实现，以及一种类似 Protocol Buffers 的机制来维护兼容性。

**使用 RPC 简化客户端实现。** 我们使用 RPC stub 实现 Fisc 客户端中的 API。当应用调用某个 API 时，Fisc 客户端将该 API 的参数传给对应的 RPC stub。stub 将这些参数、文件句柄和租户信息编码为一个 RPC 请求。该请求通过 virtio-Fisc 设备（§4.3.1）发送到 DPU 中的 Fisc agent。Fisc agent 检查租户授权，并在其路由表（§4.2.1）中查找文件句柄，以将 RPC 请求转发到相应的 Fisc proxy。收到请求后，Fisc proxy 对其进行解析，并调用该 API 对应的 RPC 服务，从而完成该 API，并将其返回值编码到 RPC 响应中。响应沿 RPC 请求的反向路径返回给 Fisc 客户端，并由客户端解析。该设计使在 Fisc 客户端中实现和新增 API 更加容易。

**使用基于 PB 的机制维护兼容性。** 在基于 RPC 的 API 实现之上，我们引入一种基于 PB 的机制，以保持 Fisc 客户端在不同版本之间的兼容性。直接应用 PB 协议 [30] 会引入额外的（反）序列化数据中心税 [31]，浪费 DPU 中有限的资源。为此，我们将 Fisc API 分为数据相关 API（例如 read 和 append）与元数据相关 API（例如 create、delete、open 和 close）。尽管前者的 API 数量较少，但其使用频率高于后者。因此，对于数据相关 API，我们采用若干精心设计的高效数据结构来维护其兼容性。对于元数据 API，我们按原样使用 PB 协议。这样，我们便能在性能与兼容性之间取得平衡。

### 4.2 存储感知分布式网关

SaDGW 是一种分布式网关，它在 Fisc agent 与 Fisc proxy 之间建立直接连接，论文中称之为“直连高速通道”（direct highways）。因此，Fisc 可以在这些直连高速通道上采用高性能网络栈，并进一步利用存储语义构建文件粒度存储感知路由。它通过存储感知失败处理提高可用性，并通过局部性优化提高读吞吐量。

#### 4.2.1 Agent 与 Proxy 之间的直连高速通道

![图 3：Fisc 的路由过程](assets/Fisc/figure-03.png)

**图 3：** Fisc 的路由过程。

**直连高速通道。** 在 DPU 的帮助下，Fisc 在 Fisc agent 与 Fisc proxy 之间建立直连高速通道，无需网络网关。考虑到一个存储集群包含数千个节点，这可以显著节省成本。在这些高速通道上，我们采用 Luna/Solar [10] 的高性能网络栈，而不是 TCP/IP 栈，且该网络栈对云原生应用透明。我们采用原始数据结构 [32]，以消除 Fisc agent 与 proxy 之间的（反）序列化开销。

**文件粒度路由表。** SaDGW 通过集中式控制机制（§3.3）管理高速通道。如图 4 所示，Fisc agent 采用文件粒度路由表，将文件请求路由到 Fisc proxy；该路由表记录文件句柄信息以及为该文件提供服务的 Fisc proxy 位置。对于路由表，文件首次被打开时就会插入一个表项。当 Fisc agent 收到文件 open 请求时，它从 proxy 映射中随机选择一个 Fisc proxy。成功打开文件的响应返回时，会构造一个表项。该表项包含返回的文件句柄、所选 proxy 的位置以及下文提到的 SLA 相关属性。之后，当 I/O 请求到达 Fisc agent 时，它会使用请求中的文件句柄在路由表中查找 proxy，然后将请求发送给该 proxy。由于 DPU 内存稀缺，Fisc 使用 LRU 策略控制路由表的大小。

#### 4.2.2 存储感知失败处理

**增强的路由表项。** 在文件粒度路由表的基础上，Fisc 进一步利用存储语义来提高可用性。对于存储协议的失败处理，主要考虑三个因素：重试超时、重试目的地和高速通道质量。1）重试超时是指 Fisc agent 对失败请求进行重试的最大次数，它与用户设置的请求超时以及高速通道质量有关；2）重试目的地表示表项中的 proxy 位置，如果发生重试超时，该位置将被新的 proxy 替换；3）高速通道质量通过平均延迟来衡量，用于估计到 proxy 的网络质量。因此，我们增强了路由表以支持失败处理。除文件句柄和 proxy 位置外，每个路由表项还扩展了三个项目：重试次数、重试超时和平均延迟，分别记录 agent 何时重置连接、agent 在何种条件下放弃，以及请求的平均延迟。我们利用这些项目实现存储感知失败处理。

**失败处理。** Fisc 在 Fisc agent 中利用多种机制进行失败处理。

- **重试。** 当检测到失败请求时，Fisc agent 会多次重试该请求，直到收到成功响应或超过用户定义的超时时间。由于用户通常为其请求设置相对较大的超时时间，Fisc agent 最初会设置一个较小的经验超时值（即平均延迟的十倍）来检测失败请求。当发现此类请求时，agent 会将超时时间加倍后执行重试。该机制可处理临时故障（例如网络抖动和突发 proxy 负载）。
- **黑名单。** 一旦检测到请求连续失败或到某个 Fisc proxy 的平均延迟异常大，Fisc agent 就会将该 Fisc proxy 加入黑名单。后台线程会定期 ping 这些 proxy，并将 ping 成功的 proxy 从黑名单中移除。元数据路径中的元数据请求在选择 Fisc proxy 时会排除黑名单中的 proxy。数据路径中的数据操作将涉及下述重新打开机制。
- **重新打开。** 如果请求的目标 Fisc proxy 位于黑名单中，Fisc agent 将选择一个新的 Fisc proxy 来重新打开文件，并更新路由表项。否则，对于失败请求，它会采用重试次数阈值，以确保重试之后仍有剩余时间。在剩余时间内，它通过将请求重试到新的 Fisc proxy 来重新打开文件。该操作提供了使用新 proxy 完成请求的机会，并避免请求失败。

这些机制对云原生应用透明。它为 CSP 提供了升级失败处理策略的灵活性，并有助于保持 Fisc 客户端轻量。

#### 4.2.3 局部性感知读

对于读操作，其请求首先发送到 Fisc proxy，随后由该 proxy 发送到存储有所读取数据的 Pangu chunkserver。带有待读取数据的读响应沿相反路径返回：从 chunkserver 到 proxy，再到客户端。这会导致读流量两次放大，从而消耗额外带宽，并使整个集群的读吞吐量减半。考虑到每个存储节点都部署了一个 Fisc proxy 进程和一个 chunkserver 进程，我们设计了局部性感知读：让 Fisc agent 记录文件块的位置，并将读请求发送到同时部署了持有所需数据块的 chunkserver 的 proxy。

**范围表中的预测位置。** 当 open 或 read 响应返回给 Fisc agent 时，文件块的位置信息会被捎带返回，如图 5 所示。proxy 会通过 Pangu 的读预测机制返回不久的将来可能读取的块信息。根据经验，预测块的数量设置为 16。然后，这些位置信息被编码为范围与位置对，并插入范围表。范围表的每个表项对应一个文件，且由于 DPU 资源稀缺，每个表项中的范围对总数限制为 64。对于 64 MB 的块大小，其覆盖的范围为 4 GB，足以覆盖文件中的大范围空间。文件对应范围表表项的索引作为 read hint 属性存储在路由表项中。

![图 4：局部性感知读的设计](assets/Fisc/figure-04.png)

**图 4：** 局部性感知读的设计。

**以共享内存代替跨节点通信。** 当请求到达 Fisc agent 时，Fisc agent 会查找其路由表项并找到 read hint，即范围表的索引。借助该索引，Fisc agent 随后查找范围表，找到匹配的范围与位置对。如果某个范围与位置对命中，读请求将被发送到该对中的位置。在某些情况下，读取范围（偏移量加上待读取长度）大于命中对的范围。在这种情况下，由于 CPU 资源有限，我们不会将读请求拆分为多个请求，以避免在 DPU 中执行分段、合并和失败处理等复杂操作。当该位置的 Fisc proxy 收到读请求后，它会调用 Pangu 客户端完成请求。由于 Pangu 客户端发现 chunkserver 与该 proxy 位于同一物理节点，它会使用共享内存通信而不是网络。因此，待读取数据只通过网络传输一次，从而增加存储集群的总读吞吐量。

### 4.3 基于 DPU 的软硬件协同设计

Fisc 采用 X-Dragon DPU [33] 构建一种新颖的 virtio-Fisc 设备，以加速从用户虚拟域到 CSP 物理域的安全直通。为满足云原生应用的需求，DPU 中采用了快速路径，并采用了许多优化来缓解 DPU 资源稀缺所带来的影响。

#### 4.3.1 基于 DPU 的 Virtio-Fisc 设备

virtio-Fisc 设备是遵循 virtio 标准的 PCIe 设备。它由两部分组成：VM/容器中的前端，以及 DPU 中的后端。Fisc 客户端通过前端将请求放入 virtio 硬件队列，运行在 DPU 处理器上的 Fisc agent 处理这些硬件队列中的请求。agent 将请求发送到 Fisc proxy，并将返回的响应放入 virtio 硬件队列，由前端消费。Fisc 采用了两代 virtio-Fisc 设备：

**基于 virtio-block 的 Virtio-Fisc 设备。** 我们采用 virtio-block 设备，是因为它兼容主流操作系统，并且大多数 VM/容器无需修改即可使用。使用 virtio-block 接口时，前端与标准 virtio-block 设备相同，并通过块读写操作为 Fisc 客户端实现一个轻量级通信库。然而，后端相当不同；如 [20] 所述，硬件队列中的请求由 Fisc agent 处理，而不是由传统的 virtio-block 软件处理。实际上，它只利用 virtio-block 接口，并作为 virtio-Fisc 设备工作。

**基于定制设计的 Virtio-Fisc 设备。** 我们设计了一种新颖的 virtio-Fisc 设备，以消除 virtio-block 的限制。例如，在大多数操作系统中，virtio-block 队列深度被限制为 128。这对 virtio-block 来说已经足够，但对 Fisc 的非阻塞请求而言则不够。这种新型 virtio 设备更像一个 NIC 设备。我们进一步将其接口提升到 RPC 层，从而适合 FaaS 等云原生服务。它利用 virtio 队列传输 RPC 请求命令并接收响应。我们在阿里巴巴发布的 OS 中配备了该设备驱动。

![图 5：快速路径的设计](assets/Fisc/figure-05.png)

**图 5：** 快速路径的设计。

#### 4.3.2 快速路径

我们在 DPU 的 FPGA 中采用路由表缓存，从而生成一条快速路径来加速文件请求处理。如图 6 所示，文件句柄与网络连接之间的映射被缓存在 FPGA 中。借助该缓存，当带有文件句柄的请求到达 FPGA 中的定制 virtio-Fisc 设备时，FPGA 会从请求中解析文件句柄并查找该表。如果命中，请求将直接被封装为网络数据包并传输到对应的网络连接。否则，请求将通过慢路径发送给 Fisc agent。缓存表项由 Fisc agent 在软件中控制和更新，以减轻 FPGA 缓存实现的复杂性。为控制网络传输带宽，Fisc agent 还会在缓存表项中设置和更新每条连接的传输窗口。

![图 6：抽象后的 vRPC](assets/Fisc/figure-06.png)

**图 6：** 抽象后的 vRPC。

#### 4.3.3 资源优化

针对 DPU 资源稀缺的问题，我们对其 CPU、内存和网络进行了优化。

**CPU 优化。** 我们利用两种方法优化 DPU 中的 CPU 使用率。1）批处理操作。Fisc 将多个请求合并为一个请求，以共享 Fisc 客户端与 agent 之间 virtio 协议的处理过程。2）手动 PB（反）序列化。Fisc 采用手动 PB（反）序列化方法。这些方法针对 Fisc 的特定数据类型定制，比编译器生成的实现更高效。根据我们对手动方法的实验，在 DPU 的一个处理器核上处理 4 KB 请求时，IOPS 可提高约 1.5%。

**内存优化。** 路由表和范围表占用 Fisc agent 中的大部分内存。为节省内存，Fisc 压缩其表项的内存空间。由于存储节点数量少于 100 万，我们采用 20 位而不是通常的 32 位（即 4 字节）来表示位置 IP。对于一个块的 3 个副本位置，总共消耗 8 字节。一个用于局部性感知读、包含 64 个预测块的文件占用 512 字节。将文件句柄和租户信息计算在内，Fisc agent 中一个文件所占用的内存空间总计不超过 1 KB。因此，1 GB 内存最多可容纳 100 万个文件。

为进一步节省内存，我们将范围表作为提示传递给 Fisc 客户端。这样，DPU 中的范围表无需存储大量用于局部性读的位置；这些位置可以存储在 Fisc 客户端中。Fisc 客户端知道块的范围，并能够找到与其读请求对应的位置。当 Fisc 客户端发送请求时，该请求会附带提示。随后，Fisc agent 首先使用 DPU 中的路由表检查文件句柄和租户信息。对于通过检查的请求，Fisc agent 根据提示将请求发送到 Fisc proxy。出于安全考虑，传递给 Fisc 客户端的位置提示使用索引编码，对用户没有实际意义。为防止应用恶意修改提示，Fisc agent 和 Fisc proxy 会检查该索引。如果检查失败，Fisc agent 将在一段时间内禁止该租户使用局部性读机制，随后回退到使用 DPU 中位置较少的路由表。因此，借助提示，Fisc 可以节省大量内存，并在 DPU 中支持更多范围表表项。

**网络优化。** SaDGW 会谨慎处理直连高速通道的连接数量。首先，它采用共享连接机制 [13] 来减少 Fisc agent 与 Fisc proxy 之间的连接。其次，它通过定期拆除空闲连接来回收网络连接资源。第三，与区域内网络带宽相比，跨区域 Tbps 级网络带宽较窄，因此 Fisc agent 只连接不同区域中的部分 proxy，而这些区域可能包含数千个存储节点。这样既可满足跨区域网络吞吐需求，又能减少连接数量。

### 4.4 大规模部署

Fisc 谨慎处理易用性、负载均衡和 QoS，以支持运行在超过 300 万个 CPU 核上的应用。

#### 4.4.1 vRPC

如图 7 所示，我们从 Fisc 中抽象出 vRPC 服务。它类似于传统的 RPC client 与 RPC server 机制。位于容器中的客户端通过 Fisc 客户端中的 vRPC stub 调用 RPC 请求，该请求由 Fisc proxy 中的 vRPC Server 处理。对于云原生服务，开发者只需关注容器中客户端的 RPC stub 及其后端集群中服务端的 RPC 服务。vRPC 的实现细节（例如 virtio 设备和 SaDGW）对客户端和服务端均透明，这与传统 RPC 存在以下不同。第一，它通过高效的硬件辅助 virtio 设备提供从虚拟域到物理域的安全直通。第二，其 RPC 请求可以在 Fisc agent 中重试，这对 vRPC 客户端透明，并且还可以透明地采用高性能网络栈。第三，它使开发者有机会为服务采用适配器，该适配器可以集成到 Fisc agent 中，以提高服务的可用性。vRPC 不仅可以支持 Fisc FS，还可以支持其他云原生服务。

#### 4.4.2 负载均衡

Fisc 引入两种机制，用于在存储集群中数千个 Fisc proxy 之间实现负载均衡。

**文件粒度调度。** 传统负载均衡依赖网络网关基于连接的调度，其重点是均衡各 proxy 之间的网络连接数量。然而，网络连接数量与文件数量之间存在鸿沟。这意味着连接数量可能已经均衡，但每个 proxy 中的文件数量可能仍有显著差异。为解决该问题，Fisc 消除了这一鸿沟，并提出文件粒度调度来实现负载均衡。Fisc agent 根据文件名的哈希值以及访问时间等其他信息，将每个文件转发到随机的 Fisc proxy。这样，文件便均匀分布在各 Fisc proxy 之间。借助局部性感知读优化，由于 Pangu 会将文件块均匀分布到各数据服务器，这也使读请求均匀均衡到当前与存储节点中的数据服务器共同部署的 Fisc proxy。

**集中式重新调度。** Fisc proxy master 会定期收集各 proxy 的负载，因此可以将部分文件从高负载 Fisc proxy 调度并迁移到低负载 Fisc proxy。该迁移对租户的应用透明，Fisc agent 会在迁移后相应地重新打开这些文件。同时，Fisc proxy master 还会将负载信息推送给 Fisc agent。收到信息后，Fisc agent 会降低高负载 Fisc proxy 的哈希权重，并提高低负载 Fisc proxy 的哈希权重。这样，Fisc 便实现了集中式重新调度。

### 4.4.3 端到端 QoS

Fisc 支持在线实时应用与离线批处理应用的混合文件访问，这两类应用的需求分别由高优先级和低优先级表示。

**基于硬件的 QoS。** virtio-Fisc 设备、NIC 和网络采用基于硬件的 QoS 机制。virtio-Fisc 设备与 NIC 利用其高、低优先级的硬件队列。我们通过网络库在 IP 包头中设置 DSCP 值，以利用网络交换机中的优先级队列。

**基于软件的 QoS。** Fisc client、Fisc agent 和 Fisc proxy 采用基于软件的 QoS 机制，分别为高优先级请求和低优先级请求使用独占线程的混合线程模型。采用混合线程模型，是为了避免队头阻塞（HOL blocking）问题。为了节省 DPU 上稀缺的 CPU 资源，大型离线请求不会被拆分为多个较小的请求，以避免复杂的请求合并和故障处理。因此，如果高优先级请求和低优先级请求位于同一线程中，它们之间就可能出现 HOL 阻塞问题。另一个原因是网卡缺少类似 Intel CPU 上 CAT [34] 的缓存隔离能力。如果基于 DPDK 的轮询线程 [35] 停止轮询网络包，网卡的缓冲缓存就可能被低优先级数据包填满。因此，如果高优先级和低优先级网络数据包在同一线程中处理，网卡的低优先级队列就应持续轮询；否则，缓冲缓存可能被填满，并最终影响高优先级流量。然而，在同一线程中不间断地轮询低优先级请求，会使高优先级请求很难得到保证。

除 Fisc 模块外，后端 Pangu 也针对 NVMe SSD 采用基于软件的 QoS，因为当前 SSD 缺少硬件级 QoS 机制。因此，Fisc 实现了端到端的优先级分类。

## 5 评估

我们通过测试平台中的大量实验评估 Fisc，并展示其在生产环境中的性能。我们重点关注以下指标：

- Fisc 轻量级客户端的效率（§5.2）。
- Fisc 中 I/O 请求的性能（§5.3）。
- Fisc 中 I/O 请求的可用性（§5.4）。
- QoS 方案对多应用的影响（§5.5）。
- Fisc 中负载均衡的有效性（§5.6）。

### 5.1 测试平台设置

我们的测试平台是一个解耦集群，由一台计算服务器和一个包含 43 台商用存储服务器的存储集群组成。计算服务器配备一块 DPU。存储集群配备 Pangu 存储系统 [6]。我们使用 FIO [36] 在计算服务器中生成不同的 I/O 工作负载，并记录客户端的 CPU 与内存消耗。发起 I/O 请求的线程数记为 numjobs。在途 I/O 数量记为 iodepth。为简洁起见，图中使用 njmd 表示 numjobs = n、iodepth = m 的工作负载。

### 5.2 轻量级客户端

我们首先比较 Fisc client 的资源消耗与传统 FS client 的资源消耗；前者记为 LC，后者记为 TC。TC 集成了存储相关协议（例如三副本）和网络相关协议栈（例如 RPC 与 TCP/IP）。

**微基准测试。** 为了测试客户端在不同数据大小下的资源利用率，我们以 4 KB 粒度向文件系统写入数据，并以 128 KB 粒度读取文件。图 7 表明，无论写操作还是读操作，LC 的 CPU 利用率和内存消耗均显著低于 TC。例如，在使用 8j32d（即 numjobs = 8、iodepth = 32）写入数据时，LC 和 TC 分别消耗 0.3 个和 0.46 个 CPU 核心。在另一项实验中，我们让一个 FIO 作业以 1.75 GB/s 的固定速率向存储集群写入数据，LC 消耗的 CPU 和内存资源分别比 TC 少 69% 和 20%。

![图 7：LC 与 TC 的资源消耗](assets/Fisc/figure-07.png)

**图 7：LC 与 TC 向存储集群写入/读取数据时的资源消耗。** (a) 客户端 CPU 利用率。(b) 客户端内存消耗。(c) 客户端 CPU 利用率（读）。(d) 客户端内存消耗（读）。

**生产环境。** 我们还在一个生产系统中评估 Fisc。该系统由数千台服务器组成，提供 Swift 服务，这是一种类似于 Kafka [37] 的分布式流式服务。图 8 展示了一个月内 Swift 向远程存储集群写入数据时的带宽以及 CPU 和内存消耗。Swift 最初使用 TC，并在第 18 天切换到 LC。切换后，LC 保持了与 TC 相同的高带宽性能，但 CPU 和内存消耗分别比 TC 少 16% 和 57%。具体而言，当我们仅将纠删码卸载到 Fisc proxy 时，容器的 CPU 和内存消耗分别降低了 9% 和 40%。

![图 8](assets/Fisc/figure-08.png)

**图 8：一个月内的带宽、CPU 利用率和内存消耗。结果以 [0, 100] 范围给出。**

测试平台和生产环境中的这些结果证明，Fisc 轻量级客户端在支撑云原生应用时既高效又有效，能够提供高性能，同时消耗显著更少的资源。

### 5.3 延迟

为了评估 Fisc 中 I/O 请求的延迟，我们首先将 Fisc 与一种基于网络网关的负载均衡方案 [38]（记为 LB）进行比较。随后，我们在测试平台中验证局部性感知读的有效性。

**微基准测试。** 我们首先在计算服务器上启动不同的 FIO 任务，并测量 I/O 请求的端到端延迟。图 9(a) 显示，在发起数据大小为 8 KB 的 I/O 请求时，Fisc 的写延迟和读延迟分别比 LB 低 63% 和 61%。在下一项实验中，我们让 Fisc 和 LB 使用 64 个作业，以 8 KB 数据大小和 100 MB/s 的固定带宽写入文件。图 9(b) 显示，与 LB 相比，Fisc 将平均延迟和 P999 尾延迟分别降低了 76% 和 92%。这一延迟改进来自两项优化：(1) SaDGW 提供一跳通信，而不是集中式网络网关中的两跳通信；(2) SaDGW 透明地采用高性能网络栈，以替代低效的 TCP/IP 协议栈。

![图 9](assets/Fisc/figure-09.png)

**图 9：Fisc 与 LB 的延迟比较。** (a) 单个作业在 8 KB 数据大小下的写延迟和读延迟。(b) 64 个作业、8 KB 数据大小和 100 MB/s 固定带宽下的写延迟。

为了验证局部性感知读带来的收益，我们进一步比较了数据大小为 16 KB 和 256 KB 的顺序读与随机读场景中 FIO 任务的延迟。如图 10 所示，两种场景下的读请求延迟均有下降（例如，随机读取 256 KB 文件时降低了 25%）。这表明范围表中的局部性信息能够有效帮助将读请求直接路由到目标存储服务器，从而降低端到端延迟。

![图 10](assets/Fisc/figure-10.png)

**图 10：局部性感知读的有效性。** (a) 顺序读延迟。(b) 随机读延迟。

**生产环境。** 我们绘制了某个在线搜索工作负载在 30 天内的平均写延迟。如图 11 所示，即使工作负载达到数百万级 IOPS，平均延迟仍稳定在约 500 µs。该结果表明，Fisc 为云原生应用提供了低延迟的文件系统服务。相比之下，当通过 LB 提供文件系统服务时，该延迟会升至数毫秒。

![图 11](assets/Fisc/figure-11.png)

**图 11：一个月内的平均写延迟和 IOPS。**

### 5.4 可用性

我们使用 P999 尾延迟作为关键指标，衡量 Fisc 存储感知故障处理机制在保证文件系统服务可用性方面的有效性。

**微基准测试。** 为了验证 proxy 故障对尾延迟的影响，我们在一个包含 80 台存储服务器的存储集群中随机杀死一些 proxy 进程，并记录所有 I/O 请求的尾延迟。如图 13 所示，我们在 t1 时刻杀死一个 proxy，随后在 t2 时刻杀死五个 proxy 进程。我们观察到，尾延迟会在短时间内升高到 <40 ms，并很快恢复到此前水平。该结果表明，存储集群中的 proxy 故障对尾延迟影响有限。这是因为 Fisc 可以通过其存储感知故障处理方法重试失败的 I/O 请求。因此，此类故障对应用的影响有限。

![图 13](assets/Fisc/figure-13.png)

**图 13：微基准测试中的写 P999 尾延迟。**

**生产环境。** 图 12 展示了同一 30 天期间在线搜索任务的 P999 尾延迟。大多数情况下，该延迟保持在 30 ms 以下。我们分析了图中的尖峰。尖峰 t1、t2、t3 和 t4 由 FS 升级导致，在升级期间，我们在存储集群中启动/停止了一些 proxy。其他尖峰由网络抖动和存储节点故障造成。然而，在每次尖峰之后，借助 Fisc 的存储感知故障处理机制，P999 尾延迟都会迅速恢复到较低水平。

![图 12](assets/Fisc/figure-12.png)

**图 12：生产环境中一个月内的写 P999 尾延迟。**

### 5.5 QoS

我们通过测量生产环境中在线搜索任务的延迟和离线 AI 训练任务的吞吐量，展示 Fisc 跨不同应用保证 QoS 的能力。这两类任务部署在同一个计算集群中，并共享同一个存储集群。图 14 显示，在线搜索任务的延迟保持稳定，几乎不受波动的离线 AI 训练任务影响。这是因为 Fisc 为在线搜索等延迟关键型任务分配高优先级，并通过端到端 QoS 机制保证相应的 QoS。

![图 14](assets/Fisc/figure-14.png)

**图 14：一个月内在线任务与后台离线任务共同运行时的延迟。**

### 5.6 负载均衡

为了研究 Fisc 的负载均衡能力，我们从存储集群中随机选择六台存储服务器，并测量它们在七天内的归一化读 IOPS。我们计算这些节点的变异系数，作为衡量 Fisc 负载均衡能力的指标 [39]。如图 15 所示，读 IOPS 的变异系数 <5%。该结果表明，读请求被均匀分布到各 Fisc proxy 之间，并证明 Fisc 达到了与 Google 内部负载均衡器 Maglev [39] 相近的负载均衡质量；后者的变异系数为 6–7%。这一效果源于 Fisc 细粒度的存储感知负载均衡策略。具体而言，Fisc agent 以文件为粒度转发 I/O 请求。相比之下，基于网络的负载均衡方法以网络连接为粒度转发 I/O 请求，导致转发到不同存储节点的文件数量不均衡。

![图 15](assets/Fisc/figure-15.png)

**图 15：六台存储服务器在一周内的读 IOPS 负载分布。**

## 6 讨论

**不仅仅是迁移。** Fisc 的两层聚合将网络相关功能和存储协议卸载到 DPU 中的 Fisc agent 以及存储节点中的 Fisc proxy。问题在于，Fisc 是否只是将资源消耗从用户容器转移到 CSP 的 DPU 和后端存储集群，而没有降低总资源消耗。答案是：Fisc 不仅在空间上迁移资源，还能显著降低资源消耗，因为它按租户、应用和工作负载，对用于处理存储协议和网络协议栈的资源进行了“聚合”。例如，容器中的某个应用通常会预分配 I/O 线程，并预留内存和网络连接，而这些资源无法与其他容器中的应用共享。然而，在 Fisc 中，这些资源被“迁移”并“聚合”到 Fisc agent 和 Fisc proxy 中，并由多个应用高效共享，从而实现高资源利用率。此外，借助功能卸载，Fisc 可以利用现代硬件辅助加速来处理这些存储协议，并采用先进的网络相关协议栈来提高效率。例如，纠删码和 CRC 操作可以由存储集群中的硬件加速。

随着云原生应用的发展，更多云原生服务应在其容器之间聚合与服务相关的资源。在传统 VM 资源聚合的基础上，这将进一步提升 CSP 的资源效率。

**生态系统服务。** 生态系统对云原生应用至关重要。Fisc 从两个方面扩展其生态系统：与 HDFS 生态系统的兼容性，以及面向不同操作系统的 virtio-Fisc 设备。对于前者，Fisc Client 采用 Java 原生接口（JNI）方式使用其 C 语言轻量级客户端，并引入了许多优化，以实现 HDFS 与 Pangu 之间的语义兼容。对于后者，我们将 virtio-Fisc 设备抽象为更通用的 virtio-RPC 设备，使其适用于更多云原生服务。同时，我们在已发布的操作系统中开发了 virtio-Fisc 驱动，并将把它提交给开源社区。

**DPU 中的资源。** DPU 中的资源稀缺，Fisc 还必须与其他虚拟化服务（例如虚拟网络和块服务）共享这些资源。因此，如 §4.3.3 所述，Fisc 采用多种优化技术来节省资源使用。随着 Intel IPU [40] 和 Nvidia DPU [41] 等 DPU 的发展，DPU 嵌入式处理器的处理能力已大幅提升。同时，压缩等更多硬件加速功能也已被集成。这些新特性有助于 Fisc agent 采用更复杂的策略来处理故障处理和局部性感知读机制。值得注意的是，当吞吐量从 25 Gbps 提升到 100 Gbps 或 200 Gbps 时，仍然需要进行细致的资源优化。

## 7 相关工作

**面向云原生应用的基础设施支持。** 许多研究 [4, 42–51] 探讨了如何为新兴云原生应用（例如微服务、容器和无服务器计算）提供高效的基础设施支持，包括状态管理 [43–45]、运行时 [46]、数据存储 [47]、容错 [4] 和性能优化 [48–51]。一些工作 [52, 53] 还研究了为云原生应用设计高效服务接口的问题。例如，LogBook [52] 为有状态无服务器应用提供日志接口，并使用 metalog 解决日志顺序、读一致性和容错问题。Fluid [53] 为云原生深度学习应用提供统一的数据抽象。本文设计了 Fisc，一种为云原生应用提供高性能文件系统服务的大规模文件系统。

**高性能分布式文件系统。** 许多分布式文件系统已被设计和部署（例如 pNFS [54]、NAS [15]、Facebook Tectonic [7]、Google Colossus [5] 和阿里巴巴 Pangu [6]），以为应用提供高性能存储服务。然而，它们不适合云原生应用，因为它们使用重量级客户端和集中式网络网关。为此，一些研究（例如 OFC [55]、FaaSCache [56]、FLASHCUBE [57] 和 Pocket [58]）提出在持久化层增加缓存以提高性能。然而，它们仍受资源复用水平较低的困扰。相比之下，Fisc 提出轻量级客户端和存储感知网关的设计，并借助软硬件协同设计，为云原生应用提供高性能文件系统服务。

**云中的裸金属 DPU。** 云计算社区正在越来越多地开发和部署云中的裸金属 DPU（例如 Nitro [19]、BM-Hive [20]、ELI [59]、Splinter [60] 和 Bluebird [61]）。一些研究也使用 DPU 加速文件系统服务（例如 LineFS [62]、Gimbal [63] 和 Leapio [64]）。然而，它们并非为在租户与 CSP 之间提供跨域文件系统服务而设计。相比之下，Fisc 利用计算服务器中的 X-Dragon DPU，并引入一种新的 virtio 设备，以提供安全、高性能的跨域文件系统服务。

## 8 结论

云原生趋势为 CSP 重新审视其文件系统服务带来了新的挑战和机遇。本文提出了 Fisc，一种面向大规模云原生应用的文件系统。它采用两层聚合机制来复用容器间文件客户端的资源，并采用分布式存储感知网关来提高 I/O 请求的性能、可用性和负载均衡能力。Fisc 还采用带有 DPU 的 virtio-Fisc 设备，实现从用户虚拟域到 CSP 物理域的高性能、安全直通。Fisc 已在生产 DCN 中部署超过三年，并为云原生应用提供大规模文件系统服务。

## 致谢

我们非常感谢我们的指导者 Liuba Shrira，以及匿名 FAST’23 审稿人提供的宝贵反馈。我们也感谢 Yuxin Wang、Ridi Wen 和 Haohao Song 在论文准备期间给予的帮助。Lulu Chen 和 Jie Wu 部分获得国家重点研发计划 2021YFC3300600 以及阿里巴巴创新研究奖的资助。Qiao Xiang 部分获得阿里巴巴创新研究奖、NSFC 资助项目 62172345、之江实验室开放研究项目 2022QA0AB05 以及 NSF-Fujian-China 2022J01004 的资助。Xiaoliang Wang 获得 NSFC 资助项目 62172204 的资助。

## 参考文献

> 参考文献按学术惯例保留英文书目信息。

1. Qifan Pu, Shivaram Venkataraman, and Ion Stoica. Shuffling, Fast and Slow: Scalable Analytics on Serverless Infrastructure. In NSDI’19, pages 193–206. USENIX Association, 2019.
2. Jiawei Jiang, Shaoduo Gan, Yue Liu, Fanlin Wang, Gustavo Alonso, Ana Klimovic, Ankit Singla, Wentao Wu, and Ce Zhang. Towards Demystifying Serverless Machine Learning Training. In SIGMOD’21, pages 857–871. ACM, 2021.
3. Swaroop Kotni, Ajay Nayak, Vinod Ganapathy, and Arkaprava Basu. Faastlane: Accelerating Function-as-a-Service Workflows. In ATC’21, pages 957–971. USENIX Association, 2021.
4. Haoran Zhang, Adney Cardoza, Peter Baile Chen, Sebastian Angel, and Vincent Liu. Fault-Tolerant and Transactional Stateful Serverless Workflows. In OSDI’20, pages 1187–1204. USENIX Association, 2020.
5. Google. A peek into Google’s scalable storage system. https://cloud.google.com/blog/products/storage-data-transfer/a-peek-behind-colossus-googles-file-system, 2022.
6. Pangu. The High Performance Distributed File System by Alibaba Cloud. https://www.alibabacloud.com/blog/, 2022.
7. Satadru Pan, Theano Stavrinos, Yunqiao Zhang, Atul Sikaria, Pavel Zakharov, Abhinav Sharma, Mike Shuey, Richard Wareing, Monika Gangapuram, Guanglei Cao, et al. Facebook’s Tectonic Filesystem: Efficiency from Exascale. In FAST’21, pages 217–231. USENIX Association, 2021.
8. Amazon. AWS Elastic File System. https://docs.aws.amazon.com/efs/latest/ug/whatisefs.html, 2022.
9. Microsoft. Azure Data Lake Storage Gen2. https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction, 2022.
10. Rui Miao, Lingjun Zhu, Shu Ma, Kun Qian, Shujun Zhuang, Bo Li, Shuguang Cheng, Jiaqi Gao, Yan Zhuang, Pengcheng Zhang, Rong Liu, Chao Shi, Binzhang Fu, Jiaji Zhu, Jiesheng Wu, Dennis Cai, and Hongqiang Harry Liu. From Luna to Solar: The Evolutions of the Compute-to-Storage Networks in Alibaba Cloud. In SIGCOMM’22, pages 753–766. ACM, 2022.
11. Qiang Li, Qiao Xiang, Yuxin Wang, Haohao Song, Ridi Wen, Wenhui Wang, Yuanyuan Dong, Shuqi Zhao, Shuo Huang, Zhaosheng Zhu, Huayong Wang, Shanyang Liu, Lulu Chen, Zhiwu Wu, Haonan Qiu, Derui Liu, Gexiao Tian, Chao Han, Shaozong Liu, Yaohui Wu, Zicheng Luo, Yuchao Shao, Junping Wu, Zheng Cao, Zhongjie Wu, Jinbo Wu, Jiwu Shu, and Jiesheng Wu. Deployed System: More Than Capacity, Performance-oriented Evolution of Pangu in Alibaba. In FAST’23. USENIX Association, 2023.
12. Hdfs. Hadoop HDFS. https://hadoop.apache.org/docs/r1.2.1/hdfs_design.html, 2022.
13. Yixiao Gao, Qiang Li, Lingbo Tang, Yongqing Xi, Pengcheng Zhang, Wenwen Peng, Bo Li, Yaohui Wu, Shaozong Liu, Lei Yan, et al. When Cloud Storage Meets RDMA. In NSDI’21, pages 519–533. USENIX Association, 2021.
14. Alibaba cloud. Object Storage Service. https://www.alibabacloud.com/help/en/object-storage-service, 2022.
15. Alibaba cloud. Apsara File Storage NAS. https://www.aliyun.com/product/nas, 2022.
16. Alibaba. Maxcompute. https://www.alibabacloud.com/product/maxcompute, 2022.
17. Alibaba cloud. The exploration of cloud-native. https://developer.aliyun.com/article/721889, 2021.
18. Zijun Li, Jiagan Cheng, Quan Chen, Eryu Guan, Zizheng Bian, Yi Tao, Bin Zha, Qiang Wang, Weidong Han, and Minyi Guo. RunD: A Lightweight Secure Container Runtime for High-density Deployment and High-concurrency Startup in Serverless Computing. In ATC’22, pages 53–68. USENIX Association, 2022.
19. Amazon. AWS nitro system. https://aws.amazon.com/cn/ec2/nitro/, 2022.
20. Xiantao Zhang, Xiao Zheng, Zhi Wang, Hang Yang, Yibin Shen, and Xin Long. High-density Multi-tenant Bare-metal Cloud. In ASPLOS’20, pages 483–495. ACM, 2020.
21. Xiantao Zhang, Xiao Zheng, and Justin Song. High-density Multi-tenant Bare-metal Cloud with Memory Expansion SoC and Power Management. In HotChips’20, pages 1–18. IEEE, 2020.
22. Yuyu Luo, Chengliang Chai, Xuedi Qin, Nan Tang, and Guoliang Li. Visclean: Interactive cleaning for progressive visualization. Proceedings of the VLDB Endowment, 13(12):2821–2824, 2020.
23. Michael Vrable, Stefan Savage, and Geoffrey M Voelker. Bluesky: A Cloud-backed File System for the Enterprise. In FAST’12, pages 1–14. USENIX Association, 2012.
24. Alysson Bessani, Miguel Correia, Bruno Quaresma, Fernando André, and Paulo Sousa. Depsky: Dependable and Secure Storage in a Cloud-of-Clouds. ACM Transactions on Storage, 9(4):1–33, 2013.
25. Yilong Li, Seo Jin Park, and John Ousterhout. MilliSort and MilliQuery: Large-Scale Data-Intensive Computing in Milliseconds. In NSDI’21, pages 593–611. USENIX Association, 2021.
26. Amazon. AWS storage gateway. https://aws.amazon.com/cn/blogs/storage/deploy-a-highly-available-aws-storage-gateway-on-a-vmware-vsphere-cluster/, 2022.
27. Digitalocean. DigitalOcean. https://www.digitalocean.com/community/tutorials/how-to-create-a-high-availability-setup-with-heartbeat-and-reserved-ips-on-ubuntu-14-04, 2022.
28. Leah Shalev, Hani Ayoub, Nafea Bshara, and Erez Sabbag. A Cloud-optimized Transport Protocol for Elastic and Scalable HPC. Micro, 40(6):67–73, 2020.
29. Apache. HDFS APIs. https://github.com/apache/hadoop/blob/trunk/hadoop-common-project/hadoop-common/src/main/java/org/apache/hadoop/fs/FileSystem.java, 2022.
30. Google. Protocol Buffers. https://developers.google.com/protocol-buffers, 2022.
31. Svilen Nikolaev Kanev. Efficiency in Warehouse-scale Computers: A Datacenter Tax Study. PhD thesis, Harvard University, pages 1–24, 2017.
32. John Biddiscombe, Anton Bikineev, Thomas Heller, and Hartmut Kaiser. Zero Copy Serialization Using RMA in the HPX Distributed Task-based Runtime. In Proceedings of the International Conference on WWW/Internet 2017 and Applied Computing, pages 1–8. IADIS, 2017.
33. Shuangchen Li, Dimin Niu, Yuhao Wang, Wei Han, Zhe Zhang, Tianchan Guan, Yijin Guan, Heng Liu, Linyong Huang, Zhaoyang Du, et al. Hyperscale FPGA-as-a-Service Architecture for Large-scale Distributed Graph Neural Network. In ISCA’22, pages 946–961. IEEE, 2022.
34. Intel. Introduction to Cache Allocation Technology. https://www.intel.com/content/www/us/en/developer/articles/technical/introduction-to-cache-allocation-technology.html, 2022.
35. DPDK. DPDK Poll Mode Driver. https://doc.dpdk.org/guides/prog_guide/poll_mode_drv.html, 2022.
36. Flexible i/o tester. Flexible I/O tester. https://fio.readthedocs.io/en/latest/, 2022.
37. Apache. Kafka. https://kafka.apache.org/intro, 2022.
38. What is ALB. Server Load Balancer. https://www.alibabacloud.com/help/en/server-load-balancer/latest/what-is-application-load-balancer, 2022.
39. Daniel E Eisenbud, Cheng Yi, Carlo Contavalli, Cody Smith, Roman Kononov, Eric Mann-Hielscher, Ardas Cilingiroglu, Bin Cheyney, Wentao Shang, and Jinnah Dylan Hosein. Maglev: A Fast and Reliable Software Network Load Balancer. In NSDI’16, pages 523–535. USENIX Association, 2016.
40. Intel. Intel® Infrastructure Processing Unit (Intel® IPU). https://www.intel.com/content/www/us/en/products/details/network-io/ipu.html, 2022.
41. Nvidia. NVIDIA BlueField Data Processing Units. https://www.nvidia.com/en-us/networking/products/data-processing-unit/, 2022.
42. Sadjad Fouladi, Francisco Romero, Dan Iter, Qian Li, Shuvo Chatterjee, Christos Kozyrakis, Matei Zaharia, and Keith Winstein. From Laptop to Lambda: Outsourcing Everyday Jobs to Thousands of Transient Functional Containers. In ATC’19, pages 475–488. USENIX Association, 2019.
43. Zijun Li, Linsong Guo, Quan Chen, Jiagan Cheng, Chuhao Xu, Deze Zeng, Zhuo Song, Tao Ma, Yong Yang, Chao Li, and Minyi Guo. Help Rather than Recycle: Alleviating Cold Startup in Serverless Computing through Inter-Function Container Sharing. In ATC’22, pages 69–84. USENIX Association, 2022.
44. Vikram Sreekanti, Chenggang Wu, Xiayue Charles Lin, Johann Schleier-Smith, Jose M Faleiro, Joseph E Gonzalez, Joseph M Hellerstein, and Alexey Tumanov. Cloudburst: Stateful Functions-As-A-Service. arXiv preprint arXiv:2001.04592, pages 1–15, 2020.
45. Zhe Wang, Teng Ma, Linghe Kong, Zhenzao Wen, Jingxuan Li, Zhuo Song, Yang Lu, Guihai Chen, and Wei Cao. Zero Overhead Monitoring for Cloud-native Infrastructure using RDMA. In ATC’22, pages 639–654. USENIX Association, 2022.
46. Dong Du, Qingyuan Liu, Xueqiang Jiang, Yubin Xia, Binyu Zang, and Haibo Chen. Serverless Computing on Heterogeneous Computers. In ASPLOS’22, pages 797–813. ACM, 2022.
47. Zijun Li, Yushi Liu, Linsong Guo, Quan Chen, Jiagan Cheng, Wenli Zheng, and Minyi Guo. FaaSFlow: Enable Efficient Workflow Execution for Function-as-a-Service. In ASPLOS’22, pages 782–796. ACM, 2022.
48. Ashraf Mahgoub, Edgardo Barsallo Yi, Karthick Shankar, Sameh Elnikety, Somali Chaterji, and Saurabh Bagchi. ORION and the Three Rights: Sizing, Bundling, and Prewarming for Serverless DAGs. In OSDI’22, pages 303–320. USENIX Association, 2022.
49. Yanan Yang, Laiping Zhao, Yiming Li, Huanyu Zhang, Jie Li, Mingyang Zhao, Xingzhen Chen, and Keqiu Li. INFless: A Native Serverless System for Low-latency, High-Throughput Inference. In ASPLOS’22, pages 768–781. ACM, 2022.
50. Rohan Basu Roy, Tirthak Patel, and Devesh Tiwari. IceBreaker: Warming Serverless Functions Better with Heterogeneity. In ASPLOS’22, pages 753–767. ACM, 2022.
51. Hong Zhang, Yupeng Tang, Anurag Khandelwal, Jingrong Chen, and Ion Stoica. Caerus: NIMBLE Task Scheduling for Serverless Analytics. In NSDI’21, pages 653–669. USENIX Association, 2021.
52. Zhipeng Jia and Emmett Witchel. Boki: Stateful Serverless Computing with Shared Logs. In SOSP’21, pages 691–707. ACM, 2021.
53. Rong Gu, Kai Zhang, Zhihao Xu, Yang Che, Bin Fan, Haojun Hou, Haipeng Dai, Li Yi, Yu Ding, Guihai Chen, et al. Fluid: Dataset Abstraction and Elastic Acceleration for Cloud-native Deep Learning Training Jobs. In ICDE’22, pages 2182–2195. IEEE, 2022.
54. Dave Hitz, James Lau, and Michael A Malcolm. File System Design for an NFS File Server Appliance. In WTEC’94, pages 1–23. USENIX Association, 1994.
55. Djob Mvondo, Mathieu Bacou, Kevin Nguetchouang, Lucien Ngale, Stéphane Pouget, Josiane Kouam, Renaud Lachaize, Jinho Hwang, Tim Wood, Daniel Hagimont, et al. OFC: An Opportunistic Caching System for FaaS Platforms. In EuroSys’21, pages 228–244. ACM, 2021.
56. Alexander Fuerst and Prateek Sharma. FaasCache: Keeping Serverless Computing Alive with Greedy-Dual Caching. In ASPLOS’21, pages 386–400. ACM, 2021.
57. Zhen Lin, Kao-Feng Hsieh, Yu Sun, Seunghee Shin, and Hui Lu. FlashCube: Fast Provisioning of Serverless Functions with Streamlined Container Runtimes. In PLOS’21, pages 38–45. ACM, 2021.
58. Ana Klimovic, Yawen Wang, Patrick Stuedi, Animesh Trivedi, Jonas Pfefferle, and Christos Kozyrakis. Pocket: Elastic Ephemeral Storage for Serverless Analytics. In OSDI’18, pages 427–444. USENIX Association, 2018.
59. Abel Gordon, Nadav Amit, Nadav Har’El, Muli Ben-Yehuda, Alex Landau, Assaf Schuster, and Dan Tsafrir. ELI: Bare-Metal Performance for I/O Virtualization. SIGPLAN, 47(4):411–422, 2012.
60. Chinmay Kulkarni, Sara Moore, Mazhar Naqvi, Tian Zhang, Robert Ricci, and Ryan Stutsman. Splinter: Bare-metal Extensions for Multi-tenant Low-latency Storage. In OSDI’18, pages 627–643. USENIX Association, 2018.
61. Manikandan Arumugam, Deepak Bansal, Navdeep Bhatia, James Boerner, Simon Capper, Changhoon Kim, Sarah McClure, Neeraj Motwani, Ranga Narasimhan, Urvish Panchal, Tommaso Pimpo, Ariff Premji, Pranjal Shrivastava, and Rishabh Tewari. Bluebird: High-performance SDN for Bare-metal Cloud Services. In NSDI’22, pages 355–370. USENIX Association, 2022.
62. Jongyul Kim, Insu Jang, Waleed Reda, Jaeseong Im, Marco Canini, Dejan Kostić, Youngjin Kwon, Simon Peter, and Emmett Witchel. LineFS: Efficient SmartNIC Offload of a Distributed File System with Pipeline Parallelism. In SOSP’21, pages 756–771. ACM, 2021.
63. Jaehong Min, Ming Liu, Tapan Chugh, Chenxingyu Zhao, Andrew Wei, In Hwan Doh, and Arvind Krishnamurthy. Gimbal: Enabling Multi-tenant Storage Disaggregation on SmartNIC JBOFs. In SIGCOMM’21, pages 106–122. ACM, 2021.
64. Huaicheng Li, Mingzhe Hao, Stanko Novakovic, Vaibhav Gogte, Sriram Govindan, Dan RK Ports, Irene Zhang, Ricardo Bianchini, Haryadi S Gunawi, and Anirudh Badam. Leapio: Efficient and Portable Virtual NVMe Storage on ARM SoCs. In ASPLOS’20, pages 591–605. ACM, 2020.
