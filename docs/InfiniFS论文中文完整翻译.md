# InfiniFS：面向大规模分布式文件系统的高效元数据服务

> **完整中文翻译**  
> 原文：*InfiniFS: An Efficient Metadata Service for Large-Scale Distributed Filesystems*  
> 会议：20th USENIX Conference on File and Storage Technologies（FAST 2022），pp. 313–328  
> 作者：Wenhao Lv、Youyou Lu、Yiming Zhang、Peile Duan、Jiwu Shu  
> 单位：清华大学计算机科学与技术系、BNRist；厦门大学信息学院；阿里巴巴集团  
> 原文 PDF：[FAST_2022_046_InfiniFS...pdf](<../papers/usenix/FAST/2022/FAST_2022_046_InfiniFS_An_Efficient_Metadata_Service_for_Large_Scale_Distributed_Filesystems.pdf>)  
> 说明：本文按原论文章节完整翻译，技术名词首次出现时保留英文，图表均使用论文原始示意图。

## 论文信息

- Wenhao Lv†
- Youyou Lu†
- Yiming Zhang‡
- Peile Duan↟
- Jiwu Shu∗†‡

† 清华大学计算机科学与技术系、BNRist  
‡ 厦门大学信息学院  
↟ 阿里巴巴集团

通讯作者：Jiwu Shu（shujw@tsinghua.edu.cn）

---

## 摘要

现代数据中心倾向于使用一个覆盖整个数据中心、能够支持数十亿文件的单一文件系统实例。在这种场景下，文件系统元数据维护面临一些独特挑战，包括在保持局部性的同时实现负载均衡、长路径解析，以及近根目录热点。

为解决这些挑战，我们提出了 InfiniFS，一种面向超大规模分布式文件系统的高效元数据服务。它包含三项关键技术。第一，InfiniFS 将目录的**访问元数据**与**内容元数据**解耦，使目录树在分区时既能保持良好的元数据局部性，又能实现负载均衡。第二，InfiniFS 设计了**推测式路径解析**来并行遍历路径，从而显著降低元数据操作延迟。第三，InfiniFS 在客户端引入**乐观访问元数据缓存**，以缓解近根目录热点问题，并有效提升元数据操作吞吐量。大量评测表明，InfiniFS 在延迟和吞吐量两方面均优于当前先进的分布式文件系统元数据服务，并且对于包含多达 1000 亿文件的超大规模目录树能够提供稳定性能。

## 1 引言

快速扩张业务的现代数据中心通常包含海量文件，其数量很容易超过现有分布式文件系统单个实例的容量 [23, 27, 35, 36, 39, 42]。目前，一个数据中心通常被划分为多个相对较小的集群，每个集群分别运行一个分布式文件系统实例。然而，更理想的方式是用一个单一文件系统实例管理整个数据中心，因为这可以提供全局数据共享、高资源利用率和低运维复杂度。例如，Facebook 提出了 Tectonic 分布式文件系统，将多个小型存储集群整合为一个包含数十亿文件的单一实例 [28]。

可扩展且高效的元数据服务对于分布式文件系统至关重要 [14, 22, 23, 25, 28, 31–33, 36, 41]。现代数据中心往往包含数百亿甚至数千亿文件，因此，用一个超大规模文件系统管理全部文件会给元数据服务带来严峻挑战。第一，随着目录树扩张和工作负载多样化，目录树分区很难同时实现高元数据局部性和良好负载均衡。第二，在超大规模文件系统中文件深度较深，路径解析延迟可能很高。第三，超大规模文件系统通常需要服务大量并发客户端，因此客户端元数据缓存的一致性维护开销会变得难以承受。

本文提出 InfiniFS，一种面向超大规模分布式文件系统的高效元数据服务。为了解决上述挑战，InfiniFS 通过以下设计来分布文件系统目录树并加速元数据操作。

第一，我们提出**访问元数据与内容元数据解耦分区方法**，同时实现高元数据局部性和良好负载均衡。其核心思想是将目录的访问元数据（名称、ID 和权限）与内容元数据（目录项列表和时间戳）解耦，并进一步在细粒度上对这些元数据对象进行分区。具体而言，我们首先将每个目录的访问元数据与其父目录放在一起，将目录的内容元数据与其子节点放在一起，从而获得较高的元数据局部性。然后，我们使用基于目录 ID 的一致性哈希，将这些细粒度元数据组分配到不同元数据服务器，从而保证良好的负载均衡。

第二，我们设计了**推测式路径解析**来并行遍历目录树，从而显著降低元数据操作延迟。其核心思想是为每个目录分配可预测的 ID，使客户端能够推测路径上所有中间目录的 ID，然后并行发出针对多级路径的 lookup 请求。

第三，我们引入**乐观访问元数据缓存**来缓解近根目录热点，从而实现可扩展的路径解析。其核心思想是在客户端缓存目录访问元数据，以吸收对近根目录的频繁查询；同时在元数据服务器上以低开销惰性地使失效缓存项失效。具体而言，目录 rename 和目录 set_permission 操作会把缓存失效通知发送给元数据服务器，而不是数量庞大的客户端，这样每台服务器在处理客户端元数据请求时即可惰性验证缓存是否已经失效。

总结而言，本文作出以下贡献：

- 我们识别出大规模场景下损害元数据服务性能的挑战（§2）。
- 我们提出一种可扩展且高效的分布式元数据服务 InfiniFS，其核心机制包括访问元数据与内容元数据解耦分区（§3.2）、推测式路径名解析（§3.3）以及乐观访问元数据缓存（§3.4）。
- 我们实现并评测了 InfiniFS，证明它在元数据操作延迟和吞吐量两方面均优于当前先进的分布式文件系统，并且对于包含多达 1000 亿文件的超大规模目录树能够提供稳定性能（§5）。

## 2 背景与动机

本节首先说明为什么需要一个覆盖整个数据中心的单一文件系统实例（§2.1）。然后讨论在这种包含数十亿以上文件的场景中，高效元数据服务所面临的独特挑战（§2.2）。最后分析真实数据中心工作负载中的元数据访问特征（§2.3）。

### 2.1 大规模文件系统

文件系统通常为用户提供层级命名空间，也就是目录树，用于管理文件。在目录树中，每个文件/目录都拥有元数据信息。元数据操作通常包含两个关键步骤：路径解析和元数据处理。当用户通过路径名访问文件时，例如 `/home/Alice/paper.tex`，元数据访问流程如下：首先，文件系统执行路径解析来定位目标文件并检查用户是否具有正确权限；然后执行元数据处理，以原子方式更新相应元数据对象。

元数据服务是大规模分布式文件系统的可扩展性瓶颈 [22, 32, 36]。分布式文件系统是数据中心的重要基础设施组件 [2, 12, 35, 39]。随着数据中心内文件数量快速增长，元数据服务成为分布式文件系统的扩展瓶颈。目前，数据中心通常由一组文件系统集群构成。例如，阿里云维护着接近一千个盘古（Pangu）分布式文件系统，以共同支持数据中心内多达数百亿的文件 [2]。Facebook 也需要多个 HDFS 集群才能存储单个数据中心内的数据集 [28]，因为受元数据限制，每个 HDFS 集群最多支持 1 亿文件 [36]。

然而，一个覆盖整个数据中心的大规模文件系统更理想。例如，Facebook 提出了 Tectonic 分布式文件系统，将小型存储集群整合为单一实例 [28]。每个数据中心使用一个大规模文件系统，相比由多个小型文件系统集群组成的方案，具有以下优势：

- **全局数据共享。** 单一大规模文件系统提供全局命名空间，使整个数据中心内能够更好地共享数据。相比之下，将不同数据集存放在彼此独立的集群中效率低下，需要专门的数据放置策略，并导致数据搬迁。同时，相关数据可能被拆分到不同文件系统中，这也会使计算服务逻辑变得复杂。
- **高资源利用率。** 全局数据共享可以消除独立集群之间的重复数据，从而提高磁盘容量利用率。进一步说，单一文件系统允许更好地共享资源。相比之下，在多个集群方案中，一个文件系统集群的空闲资源无法重新分配给其他集群。
- **低运维复杂度。** 单一大规模文件系统可以显著降低运维复杂度，因为只需要维护一个系统。相比之下，在大型数据中心（例如阿里云）中维护数千个文件系统集群需要大量人力，并且容易出错。

### 2.2 可扩展元数据面临的挑战

覆盖整个数据中心的单一大规模文件系统需要支持数十亿文件并服务大量客户端。这会给分布式文件系统的元数据服务带来严峻挑战，具体如下。

**挑战 1：随着目录树扩张和工作负载多样化，目录树分区很难同时实现高元数据局部性和良好负载均衡。**

元数据局部性对于高效元数据处理非常重要。一个文件系统操作往往会处理多个元数据对象。例如，文件创建首先会锁定父目录，以便与目录列举操作串行化 [25]，然后原子地更新三个元数据对象：文件元数据、目录项列表以及目录时间戳。借助元数据局部性，我们可以避免分布式锁和分布式事务，从而实现低延迟、高吞吐的元数据操作。

负载均衡对于实现高可扩展性非常重要。元数据操作往往会使目录树出现负载不均衡。对于真实数据中心工作负载尤其如此，因为相关文件通常会聚集在子树中 [4, 41]。来自连续子树的文件和目录可能在短时间内被大量访问，从而存储该子树的元数据服务器会成为性能瓶颈。

现有分区策略在超大规模场景中无法同时实现高局部性和良好负载均衡。在数据中心管理全部文件会使目录树在深度和广度两个方向快速扩张。同时，由于文件系统要支撑数据中心的所有服务，它会面对各种不同特征的工作负载，这对现有目录树分区策略构成挑战。细粒度分区，例如将元数据对象直接哈希到服务器 [25, 37]，能够实现负载均衡；但是，它会牺牲局部性，并经常造成分布式锁，引入昂贵的协调开销，最终导致高延迟和低吞吐 [8, 20]。粗粒度分区，例如将连续子树放到同一台服务器上 [4, 41]，能够保留局部性并避免跨服务器操作；但是，它容易受到工作负载倾斜的影响，从而产生负载不均衡。

![图 1：真实文件系统工作负载访问文件深度分布，以及路径解析延迟随文件深度增长的情况](assets/InfiniFS/figure-01.png)

**图 1：** (a) 真实分布式文件系统工作负载中被访问文件的深度分布。(b) 路径解析延迟随文件深度增加而快速上升。

**挑战 2：超大规模文件系统中的文件深度较深，路径解析延迟可能很高。**

在超大规模文件系统中，文件深度越来越深。以往的文件系统通常假设目录树中大多数文件深度小于 10 [7, 10]。然而，我们发现，当把所有服务整合到单一文件系统之后，文件深度会快速增加。图 1(a) 展示了真实工作负载中被访问文件的深度分布（§2.3）。可以看到，几乎一半被访问文件的深度超过 10。

较深的目录层级会对文件系统性能产生很大影响。我们基于 Tectonic [28] 的设计实现了一个朴素路径解析机制，并评测路径解析延迟随深度增长的变化。图 1(b) 表明，路径解析延迟会随文件深度线性增长。Tectonic 根据目录 ID 将目录划分到不同元数据服务器，因此解析深度为 N 的路径需要解析 N−1 个中间目录，从而产生 N−1 次串行网络请求。

**挑战 3：超大规模文件系统通常需要服务大量并发客户端，因此客户端元数据缓存的一致性维护开销会变得难以承受。**

路径解析需要从根目录开始遍历目录树，并依次检查路径内所有中间目录的权限。即使元数据操作负载本身是均衡的，这也会导致近根目录被大量读取。随后，文件系统吞吐量会被存储近根目录的服务器限制。本文称这种现象为**近根热点**。许多分布式文件系统依赖客户端元数据缓存来缓解近根热点 [13, 23, 30, 31]。

我们观察到，在拥有大量客户端的超大规模场景中，已有客户端缓存机制表现不佳。例如，基于 lease（租约）的机制会为每个缓存项授予一个固定时长后过期的 lease。lease 到期后，相应缓存项会自动失效。lease 机制被 NFS v4 [30]、PVFS [13]、LocoFS [23] 和 IndexFS [31] 广泛使用。然而，lease 机制会因近根目录上的缓存续约而产生负载不均衡。这是因为所有客户端都必须为路径解析反复续约近根目录的缓存项。随着客户端数量增加，近根目录上的这种负载不均衡最终会成为性能瓶颈，并损害整体吞吐量。

### 2.3 真实工作负载特征

为了理解超大规模分布式文件系统的特征，我们分析了真实工作负载中元数据操作的相对频率。我们跟踪了阿里云生产部署中的元数据操作。阿里云是最大的云服务提供商之一。我们采集了三个盘古文件系统实例的工作负载，它们分别支持不同服务：数据处理与分析服务、对象存储服务和块存储服务。我们把这些不同服务的工作负载合并起来，用以代表覆盖整个数据中心的大规模文件系统负载。元数据操作的相对频率见表 1。

| 文件操作 | 占比 | 目录操作 | 占比 |
| --- | ---: | --- | ---: |
| 文件操作总计 | 95.8% | 目录操作总计 | 4.2% |
| open/close | 54.9% | readdir | 93.3% |
| stat | 12.9% | statdir | 6.6% |
| create | 10.0% | mkdir | 0.1% |
| delete | 12.4% | rmdir | 0.1% |
| rename | 9.7% | rename | 0.0% |
| set_permission | 0.1% | set_permission | 0.0% |

**表 1：** 已部署系统真实工作负载中不同操作的占比。文件操作和目录操作分别展示相对比例。

由此可以观察到：

- 文件操作约占全部操作的 95.8%。
- 目录 `readdir` 是最频繁的目录操作，约占全部目录操作的 93.3%。
- 目录 `rename` 和目录 `set_permission` 操作很少发生，仅占全部元数据操作的约 0.0083%。

这些观察进一步指导了 InfiniFS 的设计。

## 3 设计与实现

InfiniFS 的设计围绕以下三个核心思想：

- **解耦目录元数据。** InfiniFS 将目录元数据划分为两类：一类是目录自身的访问状态，包括名称、ID 和权限；另一类是与子节点相关的内容状态，包括目录项列表和时间戳。这样，系统可以在细粒度上进行分区以实现负载均衡，同时对于 create、delete、readdir 等常见操作仍然保留良好的元数据处理局部性。
- **在路径解析中推测目录 ID。** InfiniFS 基于父目录 ID、目录名称和版本号的密码学哈希，为每个目录生成可预测 ID。这使客户端能够推测目录 ID，并并行发起针对多级路径的 lookup。
- **惰性使客户端缓存失效。** InfiniFS 在客户端缓存目录访问元数据，以避免根目录附近的热点，从而实现可扩展的路径解析。客户端在路径解析时直接使用缓存项，而不关心其是否过期。元数据服务器在处理客户端元数据请求时惰性验证缓存是否失效。

### 3.1 概述

InfiniFS 是一种面向超大规模分布式文件系统的高效元数据服务。图 2 展示了 InfiniFS 的架构，其中包含以下组件。

- **客户端。** InfiniFS 提供由客户端共享的全局文件系统目录树。客户端通过用户态库或 FUSE 用户级文件系统访问 InfiniFS。客户端通过推测式路径解析（§3.3）遍历目录树，通过预测目录 ID 并并行执行 lookup 来最小化延迟。客户端在路径解析期间使用乐观元数据缓存（§3.4），以缓解近根目录上过高的读负载。
- **元数据服务器。** 文件系统目录树通过访问-内容解耦分区（§3.2）分布在多台元数据服务器上，从而同时实现高元数据局部性和良好负载均衡。每台服务器在本地键值存储（KV Store）中管理元数据对象。该存储通常将元数据缓存在内存中，并把更新日志写入 NVMe SSD，以获得高性能。元数据服务器使用失效列表（Inv. List）惰性验证客户端元数据请求。
- **重命名协调器。** 系统使用一个中心化重命名协调器处理目录 rename 和目录 set_permission 操作。它通过重命名图检查并发目录 rename，防止形成孤儿环（§4.1），并向各元数据服务器的失效列表广播修改信息。

![图 2：InfiniFS 架构](assets/InfiniFS/figure-02.png)

**图 2：** InfiniFS 的架构。

![图 3：目录元数据解耦与分组](assets/InfiniFS/figure-03.png)

**图 3：** (a) 文件系统目录树由目录元数据（圆形）和文件元数据（方形）组成。(b) 目录元数据被解耦为两部分：访问元数据（实心圆）包含名称、ID 和权限；内容元数据（半圆）包含时间戳、目录项列表（dirent）等。(c) 目录访问元数据与父目录分组；目录内容元数据与子节点分组。这些按目录划分的元数据组通过哈希目录 ID 分区到各元数据服务器（MSn）。

### 3.2 访问元数据与内容元数据解耦分区

本节首先解释为什么要解耦访问元数据和内容元数据；然后说明如何通过分组实现元数据局部性，以及如何通过分区实现负载均衡；最后说明如何以键值对形式存储元数据。

**解耦目录元数据。** 如 §2.2 所述，已有细粒度和粗粒度分区都未能同时实现高元数据局部性和良好负载均衡。根本原因是它们把目录元数据当作一个整体。因此，在对目录树分区时，它们不得不把目录与其父目录或子节点拆分到不同服务器，从而无意中破坏了相关元数据的局部性。

我们分析目录元数据的组成后发现，目录元数据由两个相互独立的部分构成：访问元数据和内容元数据。如图 3(b) 所示，访问元数据包含目录名称、ID 和权限，用于访问目录树；内容元数据包含目录项列表、时间戳等，与子节点相关。因此，我们提出将目录元数据解耦为访问元数据和内容元数据，从而分别对两部分进行分组和分区，以同时获得元数据局部性和负载均衡。

**为局部性而分组。** 我们把相关元数据对象分到同一台元数据服务器，以提高元数据处理阶段的局部性。首先分析各类元数据操作在元数据处理阶段需要哪些元数据对象。我们把元数据操作分为以下三类：

1. 只处理目标文件/目录元数据的操作，例如 open、close 和 stat。例如，文件 stat 只读取目标文件的元数据。
2. 处理目标文件/目录及其父目录元数据的操作，例如 create、delete 和 readdir。例如，文件创建首先插入文件元数据，然后锁定并更新父目录的目录项列表和时间戳。
3. rename 操作较为特殊，因为它会处理两个文件/目录及其父目录的元数据。

我们观察到，大多数元数据操作（第 1 类和第 2 类）在元数据处理阶段只需要目标文件/目录及父目录附近的元数据。借助目录元数据解耦，我们把每个目录的内容元数据与其子目录的访问元数据以及该目录下文件的元数据放在一起，如图 3(c) 所示。这样，我们把目录树拆分成彼此独立的“每目录元数据组”，供后续分区使用，同时保留目录 readdir 以及文件 create/delete/open/close/stat/set_permission 等操作的元数据局部性。根据表 1 的元数据操作相对频率，这些操作约占全部操作的 90%。因此，InfiniFS 对大多数元数据操作实现了较高局部性。

**为负载均衡而分区。** 我们进一步在细粒度上划分目录树，以实现良好负载均衡。基于局部性感知的元数据分组，我们把目录树拆分为独立的每目录元数据组，然后通过哈希目录 ID 将这些组分配到不同元数据服务器。这种细粒度哈希分区能够有效均衡元数据操作负载 [28]。

图 3(c) 展示了这种分区方式。包含 C 的内容元数据以及 f1、f2 元数据的元数据组被分区到元数据服务器 1。这样，在 C 下创建文件只需要在元数据服务器 1 上执行本地事务：插入新文件元数据，然后更新 C 的目录项列表和时间戳。对 C 执行 readdir 也只涉及元数据服务器 1：先锁定目录项列表以实现隔离，然后从目录项列表中读取文件名。

InfiniFS 还利用一致性哈希 [29] 将这些细粒度元数据组映射到服务器，从而尽量减少集群扩容或缩容时的数据迁移。

**存储。** 我们使用 KV 存储作为后端，实现访问元数据与内容元数据解耦分区。键值索引模式详见表 2，共包含三类键值对：两类分别用于目录访问元数据和内容元数据，一类用于文件元数据。

| 元数据对象 | Key | Value | 分区依据 |
| --- | --- | --- | --- |
| 目录访问元数据 | `pid, name` | `id, permission` | `pid` |
| 目录内容元数据 | `id` | `entry list, timestamps, etc.` | `id` |
| 文件元数据 | `pid, name` | `file metadata` | `pid` |

**表 2：** InfiniFS 以键值对形式存储元数据对象。`pid` 表示父目录 ID，`id` 表示目录 ID。

为了解析 `/A/B/file`（假设 `/`、`A` 和 `B` 的 ID 分别为 0、1、2），我们首先使用 `⟨0,A⟩` 作为 key 获取 A 的访问元数据，发现 A 的 ID 为 1；然后使用 `⟨1,B⟩` 获取 B 的访问元数据，发现 B 的 ID 为 2；最后使用 `⟨2⟩` 获取 B 的内容元数据，并使用 `⟨2,file⟩` 获取文件元数据。

### 3.3 推测式路径解析

本节首先介绍如何生成可预测的目录标识符（§3.3.1），然后说明如何通过推测来并行化路径解析（§3.3.2）。

#### 3.3.1 可预测目录 ID

这里介绍 InfiniFS 如何生成并维护目录 ID，使其之后能够从路径名中预测出来。

**1）创建。** 创建新目录时，我们通过哈希该目录的**出生三元组** `⟨父目录 ID, 目录名, 名称版本⟩` 生成目录 ID，如图 4(a) 所示。创建目录时所在的父目录称为该目录的**出生父目录**。我们使用版本号保证出生三元组的全局唯一性。

**2）重命名。** 将目录重命名到其他位置时，只需更新其访问元数据的 key；目录的内容元数据和 ID 保持不变，因此该目录下所有后代的元数据都保持完整，无需迁移。

当目录自创建以来第一次被重命名时，其出生父目录会记录一个**重命名列表（rename-list，RL）**：`⟨目录名, 名称版本⟩`；目录自身则记录一个**反向指针（back-pointer，BP）**：`⟨出生父目录 ID, 名称版本⟩`。目录的 RL 记录了在该目录中出生、但之后被移动到其他位置的子目录。被重命名目录的 BP 指向其出生父目录。创建目录时，我们根据父目录的 RL 确定名称版本。例如，图 4(b) 展示了 B 第一次被重命名时的 `rename(/A/B,/B)`。B 的访问元数据 key 从 `2:B` 更新为 `1:B`，但 B 的 ID 保持不变。A 在其内容元数据所在的同一台服务器上记录 RL `⟨B,0⟩`；B 在其访问元数据中记录 BP `⟨2,0⟩`。此时如果在 `/A` 下创建新的 B，其名称版本应为 1，因为 `/A` 的 RL 表明这里曾经出生过一个名为 B、但已经被重命名的目录。

当目录再次被重命名时，只需更新其访问元数据的 key，而内容元数据、BP 以及出生父目录的 RL 均保持不变。删除某个被重命名目录的出生父目录时，出生父目录的访问元数据和内容元数据会被删除，但其 RL 仍保留。只有当这些被重命名目录被删除时，才会通过对应 BP 删除该 RL。

**3）删除。** 删除一个被重命名过的目录时，我们使用该目录的 BP 删除其出生父目录的 RL，如图 4(c) 所示。此时如果在 `/A` 下创建新的 B，其名称版本恢复为默认值 0。

**ID 唯一性。** 这里首先说明可预测目录 ID 具有全局唯一性，然后说明哈希冲突非常罕见，而且 InfiniFS 能够检测并正确处理冲突。目录 ID 通过哈希出生三元组生成，因此只要每个出生三元组全局唯一，除非发生哈希冲突，目录 ID 也应当全局唯一。文件系统语义要求同一父目录内任意时刻都不能存在两个同名目录。若没有目录重命名，`⟨出生父目录 ID, 目录名⟩` 就足以保证全局唯一。当目录被重命名到其他位置后，系统允许在同一父目录内创建同名新目录。为此，我们如前所述使用版本号解决目录重命名问题，从而保证每个出生三元组全局唯一。

![图 4：可预测目录 ID 的创建、重命名和删除过程](assets/InfiniFS/figure-04.png)

**图 4：** (a) 创建目录时，以父目录 ID、目录名和名称版本为输入进行哈希，生成目录 ID。(b) 重命名目录时，目录自身记录反向指针（BP），出生父目录的 rename-list（RL）中新增一项。BP 和 RL 用于保证目录 ID 唯一性。(c) 删除被重命名目录时，同时删除 RL 和 BP。

我们使用密码学哈希（例如 SHA-256）生成 ID，因此发生冲突的概率极小。由于目录 ID 是每个目录内容元数据的 key，在创建目录并插入新内容元数据时，我们可以容易地检测哈希冲突。处理哈希冲突的方式与处理重命名相同，均利用版本号、RL 和 BP。在 InfiniFS 中，冲突与重命名对后续目录创建具有相同影响，并且可以通过 RL 条目格式加以区分。

#### 3.3.2 并行路径解析

基于可预测目录 ID，客户端可以通过以下步骤并行执行路径解析：

1. **预测目录 ID。** 客户端使用路径或子路径的根 ID 预测所有中间目录 ID。它首先以 0 作为版本号重建出生三元组，然后重新计算哈希结果。利用推测出的目录 ID，客户端为所有路径分量重建 key。
2. **并行 lookup。** 客户端并行发送所有中间目录的 lookup 请求。每个 lookup 请求都会检查访问权限，并将推测 ID 与元数据服务器中存储的 ID 进行比较。如果推测 ID 与服务器上的 ID 不一致，lookup 请求会把真实 ID 返回给客户端。
3. 重复步骤 1 和步骤 2，直到解析完成。

图 5 展示了推测式路径解析机制。如果某个中间目录曾经被重命名到当前位置，那么该被重命名目录的推测 ID 会是错误的（即 `h(2,X,0) ≠ 12`）。但是，lookup 请求仍能使用正确 key `2:X` 找到 X 的访问元数据，并把目录的真实 ID 返回给客户端。客户端拿到 X 的真实 ID 后，继续解析 X 下的子路径。

![图 5：推测式路径解析及重命名后的两轮解析](assets/InfiniFS/figure-05.png)

**图 5：** (a) 若预测正确，推测式路径解析（S-PR）可将路径解析延迟降低到接近一个网络往返时间。(b) 将目录 `/X` 重命名为 A 的子目录后，解析 `/A/X/Y/Z` 需要两轮，耗时约两个网络往返时间。

### 3.4 乐观访问元数据缓存

本节首先说明 InfiniFS 如何在客户端缓存中组织目录访问元数据，然后介绍客户端如何乐观使用缓存项，以及元数据服务器如何惰性使失效缓存项失效。

**缓存组织。** InfiniFS 只在客户端缓存目录访问元数据，即目录名称、ID 和权限。缓存命中可以消除对近根目录的 lookup 请求，从而避免根目录附近的热点并保证路径解析可扩展。如图 6 所示，InfiniFS 按文件系统层级以树结构组织缓存项，并将叶节点链接为最近最少使用（LRU）列表。发生缓存替换时，最近最少使用的叶缓存项会被逐出，从而保证近根目录始终保留在缓存中。

![图 6：客户端访问元数据缓存的树形组织](assets/InfiniFS/figure-06.png)

**图 6：** 客户端访问元数据缓存的组织方式。缓存项按树结构组织，叶节点链接为最近最少使用（LRU）列表。

**惰性失效。** 目录 rename 或目录 set_permission 操作会使大量缓存项过期。如果每次目录 rename 都直接让所有相关客户端上的过期缓存项失效，并不现实，因为客户端成员关系难以管理，而且客户端数量可能非常庞大，远超元数据服务器数量。

惰性失效通过把失效信息广播到元数据服务器来解决这一问题。元数据服务器数量显著少于客户端，因此每台服务器可以在处理客户端请求时惰性验证缓存是否过期。具体而言，目录 rename 会联系中心化重命名协调器以防形成孤儿环（§4.1），然后将重命名信息广播到元数据服务器。根据 §2.3 的真实工作负载研究，目录 rename 很少发生（仅约 0.0083%），因此一个单一协调服务器应当足以处理这些低频操作。

如图 7(a) 所示，InfiniFS 通过以下步骤处理目录 rename：

1. InfiniFS 将目录 rename 操作发送给重命名协调器，以检测该目录 rename 是否会与在途重命名共同造成孤儿环。之后，协调器为每个目录 rename 操作分配一个递增版本号。
2. InfiniFS 通过锁定目标目录，使目录 rename 与其他操作串行化，从而在 rename 完成前阻塞对该子树的新访问。随后，它并行向元数据服务器广播带版本号的重命名信息，并等待确认。元数据服务器按版本号排序，将重命名信息保存在失效列表中。
3. InfiniFS 将目录的访问元数据从源服务器移动到目标服务器；如果该目录是第一次被重命名，还会更新 RL 和 BP。

如图 7(b) 所示，InfiniFS 在服务器端通过以下方式惰性验证缓存是否过期：

1. InfiniFS 客户端不关心缓存是否过期，在路径解析期间乐观使用本地缓存项。每个客户端都有一个本地版本号，表示该客户端缓存已经更新到该版本之前的 rename 操作。客户端联系元数据服务器时，会随请求发送路径名和版本号。
2. 元数据服务器通过将路径名与失效列表中的 rename 操作进行比较，验证缓存是否过期。只需比较请求版本号与失效列表最新版本号之间的操作。如果服务器发现请求的路径名有效，就正常处理并返回请求。
3. 如果服务器发现请求路径无效，就中止请求并返回这些新 rename 操作的信息。客户端随后更新缓存和版本号。

![图 7：目录重命名广播与服务器端惰性缓存验证](assets/InfiniFS/figure-07.png)

**图 7：** (a) 目录 rename 将修改信息广播给所有元数据服务器 (MSn)。(b) 客户端发出元数据请求时，元数据服务器惰性验证缓存是否过期。`ver` 表示 version，`op` 表示 rename 操作。

## 4 一致性

本节介绍 InfiniFS 如何防止目录 rename 操作造成孤儿环（§4.1），以及如何实现事务化元数据操作（§4.2），从而保证文件系统目录树的一致性。

### 4.1 孤儿环

并发目录 rename 可能导致孤儿环，从而造成服务器数据丢失。图 8 展示了两个目录 rename 造成的孤儿环。如图 8(a) 所示，文件系统目录树应当连通且无环。在图 8(b) 和图 8(c) 中，Client1 尝试把 E 重命名为 C 的子目录，同时 Client2 尝试把 B 重命名为 F 的子目录。两个 rename 所需的元数据对象彼此完全独立，因此原本允许并行执行。但它们最终会形成一个破坏目录树的孤儿环，如图 8(d) 所示。此时任何客户端都无法访问孤儿环内的文件。

![图 8：并发目录重命名导致孤儿环](assets/InfiniFS/figure-08.png)

**图 8：** 并发目录 rename 造成的孤儿环。在 T1 时刻，Client1 尝试把 E 重命名为 C 的子目录，Client2 尝试把 B 重命名为 F 的子目录，最终在 T2 时刻形成孤儿环。每次 rename 所需的元数据对象用蓝色标出。

InfiniFS 使用中心化重命名协调器在执行每个目录 rename 之前进行检查，以解决孤儿环问题。重命名协调器维护一个**重命名图**，跟踪当前在途目录 rename 的源路径和目标路径。在允许新的目录 rename 继续执行前，协调器首先验证它是否会与在途 rename 共同导致孤儿环。目录 rename 的源路径和目标路径会在整个重命名过程中保存在重命名图中，并在 rename 完成后删除。

根据 §2.3 的真实工作负载研究，目录 rename 很少发生（占比低于约 0.0083%）。因此，单个重命名协调器应当足以处理目录 rename 操作。

### 4.2 事务化元数据操作

InfiniFS 中的操作可以分为以下三类：

**1）单服务器操作。** 这些操作包括目录 readdir 以及文件 create/delete/open/close/stat/set_permission，它们也是最频繁的操作。这类操作处理同一台元数据服务器内的元数据对象。单服务器操作利用键值存储后端的事务机制保证原子性。当元数据服务器崩溃后重启时，它会恢复元数据操作事务，并咨询重命名协调器以更新其失效列表。

**2）双服务器操作。** 这些操作包括目录 mkdir/rmdir/statdir 和文件 rename。它们处理跨两台元数据服务器的元数据对象，需要分布式事务来保证正确行为。InfiniFS 采用两阶段提交协议 [21, 24, 31] 来保证跨服务器更新的原子性。由于客户端不可靠且难以跟踪，系统选择两台元数据服务器之一作为事务协调者。为了支持故障恢复，协调者和参与者都使用预写日志（write-ahead logging）记录事务的部分状态。

**3）目录 rename 操作。** 目录 rename 和目录 set_permission 操作很少发生。这些操作被委托给重命名协调器处理。协调器检测孤儿环，向所有元数据服务器广播修改，并跨两台服务器处理目标目录元数据。这类操作采用与双服务器操作类似的分布式事务实现，区别在于选择重命名协调器作为事务协调者，并在提交阶段开始时广播修改。如果重命名协调器在广播期间崩溃，它会在重启后通过重新开始广播来恢复事务，确保修改至少送达所有服务器一次。

## 5 评估

本节使用一组微基准评测 InfiniFS，试图回答以下问题：

- 与其他分布式文件系统相比，InfiniFS 的元数据性能如何？（§5.2）
- InfiniFS 采用的设计特性对整体性能贡献如何？（§5.3）
- 对于超大规模目录树（最多 1000 亿文件），InfiniFS 的性能如何？（§5.4）
- 与 lease 机制相比，InfiniFS 的缓存效率如何？（§5.5）
- InfiniFS 中目录 rename 和文件 rename 的性能如何？（§5.6）
- 当发生错误预测时，推测式路径解析的开销如何？（§5.7）

### 5.1 实验设置

#### 5.1.1 硬件配置

实验在本地环境进行，使用 32 个客户端节点和 32 个服务器节点，所有节点采用相同硬件配置，如表 3 所示。每个节点有两个物理端口，绑定到单一 IP 地址。所有节点通过双层交换机网络拓扑连接。客户端节点最多可并行运行 2048 个客户端进程，足以打满被测文件系统的元数据服务。

| 项目 | 配置 |
| --- | --- |
| CPU | Intel Xeon Platinum 2.50GHz，96 核 |
| 内存 | Micron DDR4 2666MHz 32GB × 16 |
| 存储 | RAMdisk |
| 网络 | ConnectX-4 Lx Dual-port 25Gbps |

**表 3：** 硬件配置。

实验中，分布式文件系统部署在 RAMdisk 上。因此，评测反映不同设计的纯性能，不受磁盘 I/O 速度影响。实际上，在生产部署中（例如 Pangu 和 HDFS），文件系统元数据通常放在 DRAM 中，并使用独立日志器把元数据更新持久化到 NVMe SSD（延迟为数十微秒）。因此，元数据操作延迟主要受网络 RPC 影响（延迟数百微秒），而不是受本地存储设备（NVMe SSD 或 RAMdisk）影响。

#### 5.1.2 软件配置

每个节点运行 CentOS 7，Linux 内核版本为 4.9.151。

**对比系统。** 我们选择四个当前先进的分布式文件系统进行对比：LocoFS [23]、IndexFS [31]、CephFS [39] 和 HopsFS [25]。CephFS 使用 12.2.13 版本，部署多个 active MDS daemon，并与 32 个服务器节点上的 OSD daemon 共存。HopsFS 使用 3.2.0.0 版本，在 12 个服务器节点上以 diskless 模式部署 MySQL NDB Cluster（7.5.3 版本）。Tectonic [28] 因闭源而未参与对比。IndexFS 的吞吐量未被纳入对比，因为其元数据服务器总是因错误而终止。

InfiniFS 使用 Thrift RPC 库 [3] 进行网络通信，并使用 RocksDB [5] 作为后端 KV 存储。Thrift 使用 Linux TCP/IP 网络栈，往返时间约为 60 µs。对于 InfiniFS、LocoFS 和 IndexFS，我们将其元数据服务器设置为 Thrift 非阻塞服务器，使用 8 个工作线程；元数据缓存设置为 8MB；KV 存储采用异步写模式。

**基准测试。** 我们使用 mdtest [1] 基准评测上述分布式文件系统的元数据性能。使用 OpenMPI 3.0.6 在客户端节点上生成并行 mdtest 进程。我们修改 mdtest，使其使用各分布式文件系统提供的客户端库（例如 CephFS 的 libcephfs）。

与既有工作 [16, 23, 25, 31, 43, 46] 一样，实验创建零长度文件，因为本文重点是理解元数据性能。对于 HopsFS 和 CephFS 这类完整分布式文件系统，我们保证实验期间不访问其数据路径，以确保对比公平。

### 5.2 整体性能

本节比较上述分布式文件系统的整体元数据性能。我们使用 mdtest 生成四阶段工作负载，分别测量目录 mkdir、文件 create、文件 stat 和文件 delete 操作性能。这些客户端操作一棵深度为 10 的共享目录树。每个客户端负责 10 万个目录和 10 万个文件，它们均匀分布在这棵共享目录树中。每个阶段开始时启动客户端。

#### 5.2.1 吞吐量

本节评测不同分布式文件系统元数据操作的吞吐量可扩展性。我们将元数据服务器数量从 1 扩展到 32，并测量每个文件系统能够提供的峰值吞吐量。为获得峰值吞吐量，我们逐步增加客户端数量，直到吞吐量不再上升。使用 2048 个客户端进程时，客户端在实验期间处理约 5 亿个文件。

图 9 展示了不同分布式文件系统中目录 mkdir、文件 create、文件 stat 和文件 delete 元数据操作的吞吐量可扩展性。

![图 9：元数据操作的吞吐量可扩展性](assets/InfiniFS/figure-09.png)

**图 9：** 元数据操作（mkdir、create、stat 和 delete）的吞吐量可扩展性，共 5 亿个文件。

从图中可以得出以下观察：

1. 当元数据服务器数量从 1 扩展到 32 时，InfiniFS 在 mkdir、create、stat 和 delete 元数据操作上呈现接近线性的吞吐量可扩展性。InfiniFS 通过优化元数据操作的两个关键步骤——路径解析和元数据处理——实现了较高可扩展性。
   - **路径解析方面：** InfiniFS 在客户端缓存近根访问元数据，以吸收近根目录上的读负载，因此路径解析引起的近根热点不会损害可扩展性。此外，InfiniFS 通过哈希目录 ID 将文件/目录元数据分区到多台服务器。细粒度哈希分区策略有效均衡了元数据访问负载，从而实现高可扩展性。
   - **元数据处理方面：** InfiniFS 解耦目录元数据，把目录访问元数据与父目录分组，把目录内容元数据与子节点分组。这样，文件 create、stat 和 delete 的元数据处理只需访问一台服务器，无需跨服务器协调，因此可扩展。目录 mkdir 的元数据处理为保证原子性只需在两台服务器间协调，随着服务器数量增加也能良好扩展。
2. 根据图 9(a) 和 9(b)，InfiniFS 中 mkdir 吞吐量远低于 create 吞吐量。原因是文件创建使用本地事务协议，不需要跨服务器协调；目录创建则需两阶段锁和两阶段提交协议。这些分布式协议需要昂贵的服务器间协调，因此吞吐量较低。
3. 仅使用一台元数据服务器时，InfiniFS 的文件 create 吞吐量为 18 万 ops/s，略低于 LocoFS 的 20 万 ops/s。原因是 LocoFS 使用基于哈希的 KV 存储，其性能高于 RocksDB，但不支持 scan 操作。LocoFS 还将文件元数据解耦为两个更细粒度的键值对，以获得高吞吐。随着元数据服务器数量增加，InfiniFS 超过 LocoFS。使用 32 台服务器时，InfiniFS 的目录 mkdir 和文件 stat 吞吐量分别比 LocoFS 高 18 倍和 4 倍。原因是 InfiniFS 把目录元数据分区到多台服务器，而 LocoFS 在单一目录元数据服务器中管理全部目录元数据。随着客户端数量增加和目录树扩张，LocoFS 的单一目录元数据服务器成为吞吐瓶颈。
4. InfiniFS 的元数据操作吞吐量高于 HopsFS 和 CephFS。对于文件 create 操作，InfiniFS 吞吐量分别比 HopsFS 和 CephFS 高 73 倍和 23 倍。原因是 InfiniFS 通过并行推测式路径解析降低元数据操作延迟，因此基础吞吐量高于 HopsFS 和 CephFS。

#### 5.2.2 延迟

本节评测不同分布式文件系统中元数据操作的延迟。评测使用 32 台元数据服务器，并测量客户端发起的每种元数据操作延迟。

![图 10：不同分布式文件系统的元数据操作延迟](assets/InfiniFS/figure-10.png)

**图 10：** 元数据操作延迟。

图 10 展示了被测分布式文件系统中不同元数据操作的平均延迟。由此可以得出以下观察：

1. 对于文件 create、文件 stat 和文件 delete 操作，InfiniFS 达到与 LocoFS 相当的低延迟。原因是 InfiniFS 的推测式路径解析和乐观访问元数据缓存降低了路径解析延迟，并且元数据处理在单台服务器内完成。InfiniFS 的 mkdir 延迟高于 LocoFS，因为 InfiniFS 把目录元数据分区到多台元数据服务器，使目录创建成为分布式事务。相反，LocoFS 在单一目录元数据服务器上管理全部目录元数据，因此所有目录元数据操作都能在接近一个往返时间（RTT）内完成。
2. InfiniFS 的延迟低于 IndexFS、CephFS 和 HopsFS。原因是当缓存未命中时，IndexFS 和 HopsFS 需要递归 RPC 来解析路径名，慢于本文的并行化方法。此外，CephFS 和 HopsFS 通过外部分布式对象存储和 MySQL NDB Cluster 存储元数据，增加了软件栈并导致高延迟。

### 5.3 因素分析

本节通过拆解 Baseline 与 InfiniFS 之间的性能差距，分析各设计特性对延迟和吞吐量的贡献。我们逐步把设计特性叠加到 Baseline 上，并在 32 台元数据服务器上测量文件 create 和目录 mkdir 的延迟与吞吐量。对于延迟拆解评测，我们启动一个 mdtest 客户端，在深度 10 处创建空文件，并分别测量路径解析和元数据处理耗时。对于吞吐量拆解评测，我们启动 1024 个 mdtest 客户端。每个客户端创建 10 万个文件或目录，它们均匀分布在一棵深度为 10 的共享目录树上。

**Baseline。** 我们在 InfiniFS 框架上实现 Baseline，它像 IndexFS、HopsFS 和 Tectonic 一样以每目录为粒度对目录树进行分区，但不包含三项设计特性。如图 11 中柱状部分所示，路径解析占整体元数据操作延迟的 72%，约 9 个 RTT。原因是路径解析需要串行遍历路径中所有中间目录并检查权限。元数据处理占延迟的 28%，约 3 个 RTT。原因是文件创建和目录创建都需要创建目标元数据并修改父目录的时间戳和目录项列表，因此需要跨服务器协调。如图 11 中折线所示，Baseline 的元数据操作吞吐量很低。原因是所有元数据操作在路径解析期间都要访问近根目录，导致整体吞吐量受存储近根目录的服务器限制。

![图 11：各设计特性对延迟和吞吐量的贡献](assets/InfiniFS/figure-11.png)

**图 11：** 各设计特性对 InfiniFS 延迟（左 Y 轴）和吞吐量（右 Y 轴）的贡献。柱状图中的不同区段表示拆解后的延迟；设计特性逐步累加。

**+Speculating（推测式路径解析）。** 加入推测式路径解析后，路径解析延迟降至 Baseline 的 26%。客户端利用异步 RPC 并行化网络请求，但 Linux TCP/IP 网络栈内的请求处理开销会持续累积，因此推测式路径解析延迟仍高于一个 RTT。推测式路径解析仍然面临近根瓶颈，所以元数据操作吞吐量几乎不变。

**+AM-Cache（乐观访问元数据缓存）。** 加入乐观访问元数据缓存后，路径解析对近根目录的大量读负载可由客户端缓存吸收。因此，近根热点不再损害文件系统吞吐量。这使文件 create 和目录 mkdir 的整体吞吐量提升到 100 万 ops/s 以上。此外，缓存命中进一步加快路径解析，使路径解析延迟低于一个 RTT。

**+Decoupling（访问-内容解耦）。** 文件 create 和目录 mkdir 的元数据处理涉及三个元数据对象：新文件/目录元数据、目录项列表以及父目录时间戳。如果没有目录元数据解耦，目录树分区后这些元数据对象通常位于不同元数据服务器，因此元数据处理涉及昂贵的跨服务器协调。借助解耦，我们把每个目录的目录项列表和时间戳与该目录下的文件分组在一起。这样，文件 create 可以在单台服务器内处理相关元数据，无需跨服务器协调。解耦使文件 create 吞吐量提升到 330 万 ops/s，并使其延迟降到接近一个 RTT。然而，目录 mkdir 的吞吐量和延迟保持不变，因为它仍涉及跨两台服务器的元数据对象。

### 5.4 大规模目录树

本节证明 InfiniFS 能够高效支持大规模目录树。实验中，我们在 32 台元数据服务器上部署 InfiniFS，并启动 1024 个客户端。我们逐步把目录树规模扩大到 1000 亿文件。每次先向目录树插入 10 亿文件，然后生成三阶段工作负载以测量当前性能。具体而言，我们测量文件 create、对新文件执行文件 stat，以及对实验开始时创建的旧文件执行文件 stat 的吞吐量。

![图 12：InfiniFS 在 1000 亿文件规模下的吞吐量](assets/InfiniFS/figure-12.png)

**图 12：** InfiniFS 在 1000 亿文件规模下的吞吐量。

评测结果如图 12 所示。由此可以得出以下观察：

1. 即使目录树扩展到 1000 亿文件这一巨大规模，InfiniFS 仍能为文件 create 和文件 stat 操作提供稳定性能（约 350 万 ops/s）。在真实数据中心中，Facebook 的 Tectonic 管理 107 亿文件 [28]，阿里云数据中心维护多达数百亿文件。因此，我们认为 InfiniFS 能够支持 1000 亿文件并保持稳定性能，符合真实场景需求。
2. 对旧文件执行 stat 的吞吐量低于对新文件执行 stat。原因是 InfiniFS 将元数据存储在 RocksDB 中，而 RocksDB 会把键值对保存在多层 SSTable 中。当旧键值对被下沉到更低层级时，性能会略有下降。层级越低，容量越大，因此性能下降速度会放缓（在 1000 亿文件规模下仅约 20%）。

### 5.5 缓存效率

本节评测惰性失效机制的效率。为了与 lease 机制进行比较，我们实现了一个使用 lease 维护缓存一致性的 InfiniFS 版本。实验中，我们在 32 台元数据服务器上部署 InfiniFS，并启动 2048 个客户端执行文件 stat。

![图 13：惰性失效机制与 lease 机制的缓存效率比较](assets/InfiniFS/figure-13.png)

**图 13：** 惰性失效与 lease 机制的比较。lease 过期时间分别设置为 1 秒、5 秒和 10 秒。

评测结果如图 13 所示。由此可以得出以下观察：

1. 惰性失效机制优于 lease 机制。原因是 lease 机制中的缓存项不管缓存大小都会周期性过期。增大 lease 过期时间可以提高吞吐量，但也会增加所有修改操作的延迟。
2. 随着缓存大小增加，惰性失效机制的吞吐量提升比 lease 机制更明显。原因是 lease 机制会因近根目录上的缓存续约而产生负载不均衡。所有客户端在路径解析过程中都必须反复续约近根目录上的缓存项。由于客户端数量庞大，这种负载不均衡最终会成为性能瓶颈，损害整体吞吐量。

### 5.6 重命名

本节评测 InfiniFS 中文件 rename 和目录 rename 操作的延迟与吞吐量。实验中，我们扩展元数据服务器数量并测量峰值吞吐量。我们拆解 rename 操作，以测量每个阶段的耗时。

1. 我们发现文件 rename 的延迟远低于目录 rename。此外，随着服务器数量增加，文件 rename 延迟保持稳定，而目录 rename 延迟缓慢上升。原因是目录 rename 操作更复杂，涉及以下四个步骤：(1) 解析源路径和目标路径；(2) 检测是否会导致孤儿环；(3) 向元数据服务器广播修改信息以维护缓存一致性；(4) 跨两台服务器处理相关元数据。目录 rename 延迟随着服务器数量增加而缓慢上升，因为广播消息是并行发送给各服务器的。

![图 14：文件 rename 与目录 rename 的延迟和吞吐量](assets/InfiniFS/figure-14.png)

**图 14：** 文件 rename 和目录 rename 的延迟（左 Y 轴）与吞吐量（右 Y 轴）。柱状图中的不同区段表示拆解后的延迟。

2. 我们发现文件 rename 的吞吐量随服务器数量扩展，而目录 rename 的吞吐量无法扩展（保持在接近 1 万 ops/s）。原因是文件 rename 只需要与源元数据服务器和目标元数据服务器协调以保证原子性，因此可扩展良好。然而，目录 rename 操作需要中心化协调服务器进行孤儿环检测和广播，因此无法扩展。不过，根据 §2.3 的真实工作负载研究，这些操作很少发生（约占 0.0083%）。因此，单个协调服务器应当足以处理这些低频操作。

### 5.7 错误预测开销

本节评测错误预测造成的开销，包括延迟开销和网络开销。错误预测是指 InfiniFS 在推测式路径解析过程中猜错目录 ID。只有目录 rename 和哈希冲突会导致错误预测。

实验中，我们生成一条深度为 24 的目录路径，并通过在路径内加入更多已重命名目录来增加错误预测次数。被重命名目录均匀分布在路径名中。我们使用一个客户端在该路径下创建 1 万个文件，并测量路径解析期间的平均延迟和网络包数量。

![图 15：三种路径解析方法的延迟与网络开销](assets/InfiniFS/figure-15.png)

**图 15：** 三种不同路径解析方法的延迟和网络包数量。PR 表示 path resolution（路径解析）。

评测结果如图 15 所示。由此可以得出以下观察：

1. 错误预测会增加推测式路径解析延迟，但不会影响朴素方法。然而，除非路径中近一半中间目录都已被重命名（这种情况很少见），推测式路径解析仍优于朴素路径解析。此外，借助乐观访问元数据缓存，客户端可以缓存已重命名目录的真实 ID，从而避免未来再次错误预测。
2. 错误预测会增加推测式路径解析所需的网络包数量。然而，用额外网络带宽换取更低的元数据操作延迟是值得的，因为网络带宽并不是性能瓶颈。例如，25-Gbps 的 CX4 网卡每秒可处理 1230 万个数据包 [19]。因此，32 台元数据服务器每秒共可处理 3.936 亿个数据包，远高于元数据操作的峰值吞吐量（约 400 万 ops/s）。此外，InfiniFS 在客户端提供乐观访问元数据缓存，通过避免未来错误预测来消除额外数据包。

## 6 相关工作

高效分布式文件系统一直是重要研究课题。随着文件数量快速增长，元数据服务成为大规模分布式文件系统的性能瓶颈 [22, 32, 33, 36]。

**目录树分区。** 早期分布式文件系统，例如 GFS [12]、HDFS [35]、Farsite [11] 和 QFS [27]，把文件数据分布到多个数据服务器，但把全部元数据集中在一台专用元数据服务器上管理。然而，它们在包含数十亿文件的超大规模场景中会失效，因为元数据数量超过单台服务器容量，并且受有限资源限制，元数据操作吞吐量会成为瓶颈。

一些分布式文件系统把目录树划分为子树，例如 AFS Volumes [15]、Sprite Domain [26] 和 HDFS Federation [9, 35]。基于子树的分区可以实现较高元数据局部性，但会因负载不均衡和数据迁移而具有较低可扩展性。一些分布式文件系统把目录树划分成用户可见分区，并禁止跨分区 rename。随着目录树扩张，组织和维护静态分区方案会变得不切实际。

CephFS [6, 39–41] 也把元数据划分成子树，但当检测到负载不均衡时，它会在元数据服务器之间迁移热子树。Mantle [34] 提供可编程接口，用于针对不同元数据工作负载调整 CephFS 的均衡策略。然而，当工作负载多样且频繁变化时，它们会承受频繁元数据迁移带来的高开销。

一些分布式文件系统以每目录为粒度划分目录树，例如 IndexFS [31, 46]、HopsFS [25] 和 Tectonic [28]。由于分区细粒度，它们可以实现负载均衡和良好可扩展性。然而，它们牺牲了元数据局部性，导致频繁分布式锁和分布式事务。这些分布式协议带来昂贵的协调开销，造成高延迟和低吞吐 [8, 20]。

**路径解析。** LocoFS [23] 把所有目录元数据存储在单台元数据服务器上，以降低路径解析延迟；然而，它会遭遇单节点瓶颈。一些分布式文件系统使用完整路径名或对完整路径名进行哈希来索引文件，例如 BetrFS [17, 18, 44, 45]、Giraffa [37] 和 CalvinFS [38]。BetrFS 使用完整路径名在本地文件系统中索引文件。Giraffa 使用完整路径名作为文件元数据主键。CalvinFS 通过哈希完整路径名定位文件元数据。然而，这些方案使层级语义难以实现。例如，目录 rename 操作会变得极其昂贵，因为它会改变所有后代的完整路径名，导致所有后代元数据都必须迁移到新位置。

**客户端元数据缓存。** HopsFS 在服务器端缓存元数据位置信息，以并行执行路径解析。然而，它仍会遭遇近根热点，因为所有元数据操作都需要读取近根目录以进行路径遍历和权限检查。LocoFS [23]、IndexFS [31] 和 NFS v4 [30] 利用 lease 机制在客户端缓存目录项和权限。然而，lease 机制会因近根目录上的缓存续约而产生负载不均衡。随着客户端数量增加，近根目录上的这种负载不均衡会成为性能瓶颈，损害整体吞吐量。

## 7 结论

本文提出了 InfiniFS，一种面向超大规模分布式文件系统的高效元数据服务。InfiniFS 解耦目录的访问元数据和内容元数据，使目录树在分区时既能保持高元数据局部性，又能实现良好负载均衡；随后通过推测来并行化路径解析，显著降低元数据操作延迟；最后在客户端乐观缓存访问元数据，并采用惰性失效机制。大量评测表明，InfiniFS 能够为大规模文件系统目录树提供高性能元数据操作。

## 致谢

我们衷心感谢论文指导者 Brent Welch 以及匿名审稿人提供的宝贵反馈。我们也感谢阿里巴巴集团的 Wenhui Yao，以及清华大学的 Qing Wang、Xiaojian Liao、Youmin Chen 和 Zhe Yang 对本文工作的帮助。本工作得到国家自然科学基金（项目号 61832011、62022051）支持，并得到阿里巴巴集团通过阿里巴巴创新研究计划（Alibaba Innovative Research Program）的支持。

## 参考文献

> 参考文献属于书目信息，以下保留论文原文，以便检索与引用。

1. Mdtest HPC Benchmark. https://sourceforge.net/projects/mdtest/, 2014.
2. Pangu: The High Performance Distributed File System by Alibaba Cloud. https://www.alibabacloud.com/blog/pangu-the-high-performance-distributed-file-system-by-alibaba-cloud_594059, 2018.
3. Apache Thrift. https://thrift.apache.org/, 2021.
4. HDFS Federation. https://hadoop.apache.org/docs/current/hadoop-project-dist/hadoop-hdfs/Federation.html, 2021.
5. RocksDB. http://rocksdb.org/, 2021.
6. Abutalib Aghayev, Sage Weil, Michael Kuchnik, Mark Nelson, Gregory R. Ganger, and George Amvrosiadis. File Systems Unfit as Distributed Storage Backends: Lessons from 10 Years of Ceph Evolution. In Proceedings of the 27th ACM Symposium on Operating Systems Principles, SOSP ’19, page 353–369, New York, NY, USA, 2019. Association for Computing Machinery.
7. Nitin Agrawal, William J. Bolosky, John R. Douceur, and Jacob R. Lorch. A Five-Year Study of File-System Metadata. ACM Trans. Storage, 3(3):9–es, oct 2007.
8. James Cowling and Barbara Liskov. Granola: Low-Overhead Distributed Transaction Coordination. In 2012 USENIX Annual Technical Conference (USENIX ATC 12), pages 223–235, Boston, MA, June 2012. USENIX Association.
9. Dipayan Dev and Ripon Patgiri. Dr. Hadoop: an infinite scalable metadata management for Hadoop—How the baby elephant becomes immortal. Frontiers of Information Technology & Electronic Engineering, 17(1):15–31, 2016.
10. John R. Douceur and William J. Bolosky. A large-scale study of file-system contents. In Proceedings of the 1999 ACM SIGMETRICS International Conference on Measurement and Modeling of Computer Systems, SIGMETRICS ’99, page 59–70, New York, NY, USA, 1999. Association for Computing Machinery.
11. John R. Douceur and Jon Howell. Distributed Directory Service in the Farsite File System. In Proceedings of the 7th Symposium on Operating Systems Design and Implementation, OSDI ’06, page 321–334, USA, 2006. USENIX Association.
12. Sanjay Ghemawat, Howard Gobioff, and Shun-Tak Leung. The Google File System. In Proceedings of the Nineteenth ACM Symposium on Operating Systems Principles, SOSP ’03, page 29–43, New York, NY, USA, 2003. Association for Computing Machinery.
13. Ibrahim F. Haddad. PVFS: A Parallel Virtual File System for Linux Clusters. Linux J., 2000(80es):5–es, nov 2000.
14. Dean Hildebrand and Denis Serenyi. Colossus under the hood: a peek into Google’s scalable storage system. https://cloud.google.com/blog/products/storage-data-transfer/a-peek-behind-colossus-googles-file-system, 2021.
15. John H. Howard, Michael L. Kazar, Sherri G. Menees, David A. Nichols, M. Satyanarayanan, Robert N. Sidebotham, and Michael J. West. Scale and performance in a distributed file system. ACM Trans. Comput. Syst., 6(1):51–81, feb 1988.
16. Mahmoud Ismail, Salman Niazi, Mikael Ronström, Seif Haridi, and Jim Dowling. Scaling HDFS to More than 1 Million Operations per Second with HopsFS. In Proceedings of the 17th IEEE/ACM International Symposium on Cluster, Cloud and Grid Computing, CCGrid ’17, page 683–688. IEEE Press, 2017.
17. William Jannen, Jun Yuan, Yang Zhan, Amogh Akshintala, John Esmet, Yizheng Jiao, Ankur Mittal, Prashant Pandey, Phaneendra Reddy, Leif Walsh, Michael Bender, Martin Farach-Colton, Rob Johnson, Bradley C. Kuszmaul, and Donald E. Porter. BetrFS: A Right-Optimized Write-Optimized File System. In Proceedings of the 13th USENIX Conference on File and Storage Technologies, FAST’15, page 301–315, USA, 2015. USENIX Association.
18. William Jannen, Jun Yuan, Yang Zhan, Amogh Akshintala, John Esmet, Yizheng Jiao, Ankur Mittal, Prashant Pandey, Phaneendra Reddy, Leif Walsh, Michael A. Bender, Martin Farach-Colton, Rob Johnson, Bradley C. Kuszmaul, and Donald E. Porter. BetrFS: Write-Optimization in a Kernel File System. ACM Trans. Storage, 11(4), nov 2015.
19. Anuj Kalia, Michael Kaminsky, and David G. Andersen. Datacenter rpcs can be general and fast. In Proceedings of the 16th USENIX Conference on Networked Systems Design and Implementation, NSDI’19, page 1–16, USA, 2019. USENIX Association.
20. Robert Kallman, Hideaki Kimura, Jonathan Natkins, Andrew Pavlo, Alexander Rasin, Stanley Zdonik, Evan P. C. Jones, Samuel Madden, Michael Stonebraker, Yang Zhang, John Hugg, and Daniel J. Abadi. H-Store: A High-Performance, Distributed Main Memory Transaction Processing System. Proc. VLDB Endow., 1(2):1496–1499, aug 2008.
21. Bradley C. Kuszmaul, Matteo Frigo, Justin Mazzola Paluska, and Alexander Sandler. Everyone Loves File: File Storage Service (FSS) in Oracle Cloud Infrastructure. In Proceedings of the 2019 USENIX Conference on Usenix Annual Technical Conference, USENIX ATC ’19, page 15–31, USA, 2019. USENIX Association.
22. Andrew W. Leung, Shankar Pasupathy, Garth Goodson, and Ethan L. Miller. Measurement and Analysis of Large-Scale Network File System Workloads. In USENIX 2008 Annual Technical Conference, ATC’08, page 213–226, USA, 2008. USENIX Association.
23. Siyang Li, Youyou Lu, Jiwu Shu, Yang Hu, and Tao Li. LocoFS: A Loosely-Coupled Metadata Service for Distributed File Systems. In Proceedings of the International Conference for High Performance Computing, Networking, Storage and Analysis, SC ’17, New York, NY, USA, 2017. Association for Computing Machinery.
24. Youyou Lu, Jiwu Shu, Youmin Chen, and Tao Li. Octopus: an RDMA-enabled distributed persistent memory file system. In 2017 USENIX Annual Technical Conference (USENIX ATC 17), pages 773–785, Santa Clara, CA, July 2017. USENIX Association.
25. Salman Niazi, Mahmoud Ismail, Seif Haridi, Jim Dowling, Steffen Grohsschmiedt, and Mikael Ronström. HopsFS: Scaling hierarchical file system metadata using NewSQL databases. In 15th USENIX Conference on File and Storage Technologies (FAST 17), pages 89–104, Santa Clara, CA, February 2017. USENIX Association.
26. J. K. Ousterhout, A. R. Cherenson, F. Douglis, M. N. Nelson, and B. B. Welch. The Sprite network operating system. Computer, 21(2):23–36, 1988.
27. Michael Ovsiannikov, Silvius Rus, Damian Reeves, Paul Sutter, Sriram Rao, and Jim Kelly. The quantcast file system. Proceedings of the VLDB Endowment, 6(11):1092–1101, 2013.
28. Satadru Pan, Theano Stavrinos, Yunqiao Zhang, Atul Sikaria, Pavel Zakharov, Abhinav Sharma, Shiva Shankar P, Mike Shuey, Richard Wareing, Monika Gangapuram, Guanglei Cao, Christian Preseau, Pratap Singh, Kestutis Patiejunas, JR Tipton, Ethan Katz-Bassett, and Wyatt Lloyd. Facebook’s Tectonic Filesystem: Efficiency from Exascale. In 19th USENIX Conference on File and Storage Technologies (FAST 21), pages 217–231. USENIX Association, February 2021.
29. Swapnil Patil and Garth Gibson. Scale and Concurrency of GIGA+: File System Directories with Millions of Files. In Proceedings of the 9th USENIX Conference on File and Storage Technologies, FAST’11, page 13, USA, 2011. USENIX Association.
30. Brian Pawlowski, David Noveck, David Robinson, and Robert Thurlow. The NFS version 4 protocol. In Proceedings of the 2nd International System Administration and Networking Conference (SANE 2000), 2000.
31. Kai Ren, Qing Zheng, Swapnil Patil, and Garth Gibson. IndexFS: Scaling File System Metadata Performance with Stateless Caching and Bulk Insertion. In Proceedings of the International Conference for High Performance Computing, Networking, Storage and Analysis, SC ’14, page 237–248. IEEE Press, 2014.
32. Drew Roselli, Jacob R. Lorch, and Thomas E. Anderson. A Comparison of File System Workloads. In Proceedings of the Annual Conference on USENIX Annual Technical Conference, ATEC ’00, page 4, USA, 2000. USENIX Association.
33. Margo Seltzer and Nicholas Murphy. Hierarchical File Systems Are Dead. In Proceedings of the 12th Conference on Hot Topics in Operating Systems, HotOS’09, page 1, USA, 2009. USENIX Association.
34. Michael A. Sevilla, Noah Watkins, Carlos Maltzahn, Ike Nassi, Scott A. Brandt, Sage A. Weil, Greg Farnum, and Sam Fineberg. Mantle: A Programmable Metadata Load Balancer for the Ceph File System. In Proceedings of the International Conference for High Performance Computing, Networking, Storage and Analysis, SC ’15, New York, NY, USA, 2015. Association for Computing Machinery.
35. Konstantin Shvachko, Hairong Kuang, Sanjay Radia, and Robert Chansler. The Hadoop Distributed File System. In 2010 IEEE 26th Symposium on Mass Storage Systems and Technologies (MSST), pages 1–10, 2010.
36. Konstantin V. Shvachko. HDFS Scalability: The limits to growth. ;login: the magazine of USENIX & SAGE, 35(2):6–16, 2010.
37. Konstantin V. Shvachko and Yuxiang Chen. Scaling Namespace Operations with Giraffa File System. USENIX; login, 2017.
38. Alexander Thomson and Daniel J. Abadi. CalvinFS: Consistent WAN Replication and Scalable Metadata Management for Distributed File Systems. In Proceedings of the 13th USENIX Conference on File and Storage Technologies, FAST’15, page 1–14, USA, 2015. USENIX Association.
39. Sage A. Weil, Scott A. Brandt, Ethan L. Miller, Darrell D. E. Long, and Carlos Maltzahn. Ceph: A Scalable, High-Performance Distributed File System. In Proceedings of the 7th Symposium on Operating Systems Design and Implementation, OSDI ’06, page 307–320, USA, 2006. USENIX Association.
40. Sage A. Weil, Andrew W. Leung, Scott A. Brandt, and Carlos Maltzahn. RADOS: A Scalable, Reliable Storage Service for Petabyte-Scale Storage Clusters. In Proceedings of the 2nd International Workshop on Petascale Data Storage: Held in Conjunction with Supercomputing ’07, PDSW ’07, page 35–44, New York, NY, USA, 2007. Association for Computing Machinery.
41. Sage A. Weil, Kristal T. Pollack, Scott A. Brandt, and Ethan L. Miller. Dynamic Metadata Management for Petabyte-Scale File Systems. In Proceedings of the 2004 ACM/IEEE Conference on Supercomputing, SC ’04, page 4, USA, 2004. IEEE Computer Society.
42. Brent Welch, Marc Unangst, Zainul Abbasi, Garth Gibson, Brian Mueller, Jason Small, Jim Zelenka, and Bin Zhou. Scalable Performance of the Panasas Parallel File System. In Proceedings of the 6th USENIX Conference on File and Storage Technologies, FAST’08, USA, 2008. USENIX Association.
43. Lin Xiao, Kai Ren, Qing Zheng, and Garth A. Gibson. Shardfs vs. indexfs: Replication vs. caching strategies for distributed metadata management in cloud storage systems. In Proceedings of the Sixth ACM Symposium on Cloud Computing, SoCC ’15, page 236–249, New York, NY, USA, 2015. Association for Computing Machinery.
44. Jun Yuan, Yang Zhan, William Jannen, Prashant Pandey, Amogh Akshintala, Kanchan Chandnani, Pooja Deo, Zardosht Kasheff, Leif Walsh, Michael A. Bender, Martin Farach-Colton, Rob Johnson, Bradley C. Kuszmaul, and Donald E. Porter. Optimizing every operation in a write-optimized file system. In Proceedings of the 14th USENIX Conference on File and Storage Technologies, FAST’16, page 1–14, USA, 2016. USENIX Association.
45. Yang Zhan, Alex Conway, Yizheng Jiao, Eric Knorr, Michael A. Bender, Martin Farach-Colton, William Jannen, Rob Johnson, Donald E. Porter, and Jun Yuan. The Full Path to Full-Path Indexing. In 16th USENIX Conference on File and Storage Technologies (FAST 18), pages 123–138, Oakland, CA, February 2018. USENIX Association.
46. Qing Zheng, Kai Ren, and Garth Gibson. BatchFS: Scaling the File System Control Plane with Client-Funded Metadata Servers. In Proceedings of the 9th Parallel Data Storage Workshop, PDSW ’14, page 1–6. IEEE Press, 2014.
