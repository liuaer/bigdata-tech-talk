# EBS Glory 背后的故事：构建云块存储的演进与经验

> **完整中文翻译**  
> 会议：22nd USENIX Conference on File and Storage Technologies（FAST 2024）  
> 原文 PDF：[FAST_2024_106_What_s_the_Story_in_EBS_Glory_Evolutions_and_Lessons_in_Building_Cloud_Block_Store.pdf](<../papers/usenix/FAST/2024/FAST_2024_106_What_s_the_Story_in_EBS_Glory_Evolutions_and_Lessons_in_Building_Cloud_Block_Store.pdf>)  
> 说明：按原文章节完整翻译，保留图表、实验数据和参考文献。

Weidong Zhang、Erci Xu\*、Qiuping Wang、Xiaolu Zhang、Yuesheng Gu、Zhenwei Lu、Tao Ouyang、Guanqun Dai、Wenwen Peng、Zhe Xu、Shuo Zhang、Dong Wu、Yilei Peng、Tianyun Wang、Haoran Zhang、Jiasheng Wang、Wenyuan Yan、Yuanyuan Dong、Wenhui Yao、Zhongjie Wu、Lingjun Zhu、Chao Shi、Yinhu Wang、Rong Liu、Junping Wu、Jiaji Zhu、Jiesheng Wu

阿里巴巴集团

\*通讯作者。

## 摘要

本文以定性和定量相结合的方式，讨论过去十年间我们在阿里云构建弹性块存储（Elastic Block Storage，EBS）时的设计选择、生产经验与教训。为应对硬件进步和用户需求，我们将关注点从 EBS1 的设计简洁性，转向 EBS2 的高性能与空间效率，最终转向降低 EBS3 中的网络流量放大。

除架构演进外，我们还将开发经验总结为四个主题，包括：（i）在延迟、吞吐量、IOPS 和容量方面实现高弹性；（ii）通过尽量缩小单点、区域和全局故障事件的影响范围来提高可用性；（iii）识别各种硬件卸载方案的动机与关键权衡；（iv）识别替代方案的优缺点，并解释为什么看似有前景的想法在实践中行不通。

## 1 引言

弹性块存储（EBS）服务是当今云计算的基石 [16,18,19]。在 EBS 中，存储服务以虚拟块设备的形式提供，并具备高性能、高可用性和高弹性。EBS 架构最突出的特征是计算与存储分离：虚拟机（计算端）和磁盘（存储端）并非物理上共置，而是通过数据中心网络互连。

本文首先回顾阿里云三代 EBS 背后的演进过程 [16]。EBS1 是我们采用计算与存储分离理念的第一步。EBS1 有两个值得注意的设计选择：从虚拟磁盘（VD）到物理磁盘的原地更新，以及对虚拟磁盘的独占管理。首先，EBS1 将虚拟机（VM）内的一个 VD 直接映射为后端存储服务器中的一系列 64 MiB Ext4 文件。此外，EBS1 使用一组无状态的 BlockServer 来管理 VD，其中每个 VD 都由一个 BlockServer 独占处理。尽管 EBS1 已成功部署在 300 多个采用 HDD 的集群上，但其局限性也逐渐显现。这种直接的虚拟化方式导致了严重的空间放大和性能瓶颈。

随后，我们开发了 EBS2，并作出两项重大改变：日志结构设计和 VD 分段。首先，我们采用 Pangu [35] 分布式文件系统作为存储后端，并重新设计 BlockServer，将 VD 的所有写入转换为顺序追加。通过切换到日志结构布局，EBS2 对传入写入仍使用三副本，但可以在垃圾回收（GC）期间于后台透明地执行数据压缩和纠删码（EC）。此外，EBS2 将 VD 拆分为更细的段（每段 32 GiB），从而将 VD 与 BlockServer 之间的映射从 VD 级转移到段级。借助上述两项改变，EBS2 得以将现场平均空间效率从 EBS1 中的 3（即三副本）降至 1.29。此外，在使用 SSD 加持后，由 EBS2 支持的 VD 可以达到最高 1 M IOPS 和 4,000 MiB/s 吞吐量，平均延迟处于 100 µs 级。遗憾的是，EBS2 也面临一项重大挑战，即流量放大系数增至 4.69，也就是 3（前台副本写入）加 1（后台 GC 读取）加 0.69（后台 EC/压缩写入）。

因此，我们构建了 EBS3，通过 Fusion Write Engine（FWE）和基于 FPGA 的硬件压缩这两项技术，实现在线（即前台）EC/压缩，以降低流量放大。必要时，FWE 会聚合来自不同段的写请求，以满足 EC 和压缩对数据大小的要求。此外，EBS3 将计算密集型的压缩卸载到定制 FPGA 上加速。最终，EBS3 可以在保持与 EBS2 相近性能的同时，将存储放大系数从 1.29 降至 0.77（压缩后），并将流量放大系数从 4.69 降至 1.59。自发布以来，EBS3 已部署在 100 多个集群上，服务超过 500K 个 VD。

图 1 概述了阿里云 EBS 自 2012 年以来的时间演进。我们标出了主要版本的发布时间（即 EBS1 到 EBS3）、关键技术的集成时间（例如 Luna，我们的用户态 TCP 协议栈 [46]），以及先进硬件的采用时间（例如 EBSX 中持久内存的使用）。EBS 的演进体现了关注点从性能和空间效率向流量效率的转变。

![图 1](assets/EbsGlory/figure-01.png)

*图 1：阿里云 EBS 时间线。*

尽管如此，仅改变高层架构仍然不够。接下来，我们将从弹性、可用性、硬件卸载和替代方案四个角度，进一步讨论构建高性能且健壮 EBS 的经验。

云块存储的一个代表性特征是弹性，即为 VD 提供不同级别的性能和容量。这里有两个关键方面：识别边界并实现细粒度调节。首先，我们发现平均延迟和尾延迟分别由不同因素主导：前者是硬件开销，后者是软件处理。因此，我们构建了相应解决方案，包括由持久内存支持、用于最小化平均延迟的一跳架构 EBSX，以及使用专用线程处理 I/O 来缓解尾延迟。此外，我们认识到吞吐量和 IOPS 受到相似机制的约束。在前端 BlockClient 中，我们通过将处理路径从内核移到用户态、再进一步卸载到 FPGA 硬件来优化协议栈。在后端 BlockServer 中，我们利用高并行度实现高效的吞吐量/IOPS 控制。在空间弹性方面，EBS 不仅提供宽泛的存储空间范围（即从 1 GiB 到 64 TiB），还支持灵活扩容和快速克隆等功能。

接着，我们讨论 EBS 面临的可用性威胁，尤其是在大规模部署下。我们首先将故障事件分为三个层级：单点、区域和全局；它们可能导致集群中的一个、多个或所有 VD（暂时）停止服务。自 EBS2 引入 VD 分段和段迁移以来，现场诊断表明区域事件变得更加频繁，而单点事件如今很容易级联为区域乃至全局事件。因此，在控制平面上，我们开发了 Federated BlockManager，将 VD 组织为小组，并使用 CentralManager 进行协调。此外，在数据平面上，我们构建了逻辑故障域，以限制段迁移的目的地。

在第三个主题中，我们强调将关键控制/数据路径卸载到硬件以加速的重要性。我们以 BlockClient 和 BlockServer 的卸载演进为例，讨论不同方案之间的权衡。具体而言，BlockClient 最初采用 FPGA 卸载来加速存储/网络虚拟化。然而，受大规模部署下 FPGA 不稳定的影响（例如 22% 的停机由 FPGA 相关问题导致），我们的 BlockClient 放弃了基于 FPGA 的方案，转而采用基于 ASIC 的方案。相反，最初同样选择 FPGA 来加速 EC/压缩的 BlockServer，由于灵活性和成本要求，选择多核 ARM CPU 作为下一站。

最后一个主题以一系列“如果……会怎样？”问题组织（§6）。通过三组问答，我们解释为什么一些看似有前景的想法最终失败，例如在 EBS1 中引入分段但不采用日志结构设计；并讨论替代方案的可能性，例如使用开源软件构建 EBS。本文最后简要讨论相关工作并给出结论。

## 2 架构演进：关注点的转移

### 2.1 EBS1：初步探索

EBS1 是我们基于分离式架构提供弹性块存储的第一步。通过将计算和存储置于不同集群，并通过数据中心网络连接，该设计在部署、扩展和演进方面提供了灵活性。这一理念已被许多厂商广泛采用，例如 Microsoft Azure [25] 和 Google 数据中心 [30]。

#### 计算端

图 2 给出了 EBS1 的高层概览。一个计算集群由多台服务器组成，每台服务器运行一个块客户端（BlockClient），并可承载多个 VM。此外，一个 VM 可以挂载一个或多个 VD。用户可以像访问普通块设备一样访问 VD，宿主服务器则通过 BlockClient 将 I/O 请求转发到存储集群。

![图 2](assets/EbsGlory/figure-02.png)

*图 2：EBS1 的系统架构（§2.1）。VD：虚拟磁盘。VM：虚拟机。BlockManager 和 ChunkManager 均运行三实例 Paxos 组。每个 VM 可以承载多个 VD。*

#### 存储端

EBS1 使用另一组专用服务器提供存储。首先，我们构建了 BlockManager（一组由 Paxos 支持的三节点）和一组 BlockServer。BlockManager 维护 VD 的元数据，例如容量和快照版本。BlockServer 处理由 BlockManager 分配的多个 VD 的 I/O 请求。注意，BlockManager 可以在故障转移期间将某个 VD 重新分配给另一个 BlockServer。其次，我们进一步引入一种称为 chunk 的数据抽象。用户 VD 的逻辑块地址（LBA）空间被划分为一系列 64 MiB 的 chunk。类似地，ChunkManager（一组由 Paxos 支持的三节点）管理 chunk 的元数据。ChunkServer 将一个 64 MiB chunk 存储为一个 64 MiB Ext4 文件（称为 DataFile），并针对写请求对 chunk 执行原地更新。每个 chunk 在三台不同的 ChunkServer 上保存三副本。为提高效率，我们使用精简置备，即仅在用户向 VD 写入数据时才分配空间。

#### 网络

EBS1 中主要有两组网络。前端网络连接计算集群和存储集群。存储集群内部的后端网络连接 BlockServer 和 ChunkServer。两者都采用 Clos 拓扑，并依赖 10 Gbps 网络和内核 TCP/IP 协议栈。

#### 数据流

当 VM 向其 VD 发出新的写请求时，BlockClient 首先联系 BlockManager，以定位该请求对应的 BlockServer（图 2 中的第 ① 步）。然后，BlockClient 将写请求转发给 BlockServer（第 ② 步）。BlockServer 进一步请求 ChunkManager 确定三个 ChunkServer（第 ③ 步），并据此持久化数据（第 ④ 步）。在实践中，BlockClient 会缓存 VD 到 BlockServer 的映射，BlockServer 会缓存 chunk 到 ChunkServer 的映射（即跳过第 ① 步和第 ③ 步）。

#### 局限性

EBS1 于 2012 年发布，已在数百个部署集群中服务超过 100 万个 VD，存储了数百 PB 数据。其直接且成熟的设计（例如原地更新，以及 VD 与 BlockServer 之间的 N 对 1 映射）虽然加快了开发和部署，却限制了性能和效率。例如，为降低空间开销，我们希望使用数据压缩和 EC。然而，压缩会非确定性地改变数据大小，破坏原地更新的直接映射。此外，EC 有最小大小要求（例如当条带单元为 4 KiB 时，EC(4,2) 至少需要 16 KiB），因此会导致显著的写放大，尤其是对于小 I/O 请求。另一个限制是，在 N 对 1 映射下，一个 VD 的性能最终受对应 BlockServer 的性能约束，而后者在突发工作负载下可能出现热点问题。此外，在使用 HDD 和传统内核 TCP/IP 协议栈时，我们发现难以量化并向用户保证 SLO。

### 2.2 EBS2：以空间效率实现加速

#### 概览

图 3 展示了 EBS2 的高层架构。最重要的变化是，EBS2 不再直接处理数据持久化，也不再管理共识协议。相反，它构建在一个名为 Pangu [35] 的分布式存储系统之上，该系统提供仅追加文件语义和分布式锁服务（基于定制 Raft 协议）。BlockServer 采用日志结构设计 [38]，将 VD 的写请求转换为 Pangu 的仅追加写入，从而能够在后台垃圾回收期间高效执行数据压缩和 EC。

我们还将 VD 地址空间拆分为固定大小的段，使一个 VD 可以由多个 BlockServer 服务。同时，借助分段，故障转移不再以整个 VD 为粒度，而是以段为粒度：BlockManager 将受影响的段迁移到另一个 BlockServer。此外，BlockManager 直接使用 Pangu 分布式锁服务，而不是 Paxos，来进行领导者选举。

因此，我们修改了 I/O 流程，具体如下。收到 VD 的请求后，BlockClient 首先从 BlockManager 获取该段的地址（图 3 中的第 ① 步，可通过缓存跳过），然后将 I/O 请求转发到目标 BlockServer（第 ② 步）。BlockServer 使用日志结构块设备（LSBD）核心将 I/O 请求转换为 Pangu API，然后调用内嵌的 Pangu 客户端来持久化或获取数据（第 ③ 步）。注意，自 EBS2 起，BlockServer 和 Pangu 的 ChunkServer 虽然共置于同一台物理服务器，但在逻辑上是独立进程，并依赖后端网络传输数据（即不强制本地性）。

![图 3](assets/EbsGlory/figure-03.png)

*图 3：EBS2 概览。LSBD：日志结构块设备。REP.DataFile：使用三副本的 DataFile。EC.DataFile：使用 EC(8,3) 编码的 DataFile。*

#### 磁盘分段

图 4 说明了 EBS2 如何将 VD 的 LBA 划分为若干个 128 GiB 的段组，每个段组又包含多个 32 GiB 的段。EBS2 中的 BlockServer 以段为粒度工作。进一步地，EBS2 将段组组织为一系列数据扇区，并以轮询方式将它们分配给各个段。最后，EBS2 将一个段与多个 DataFile（默认 512 MiB）关联，以支持并发写入。DataFile 本质上是一个 Pangu 文件，用于持久化某个段的部分数据。这些不同层级的并行性帮助 EBS2 缓解 VD 中的热点访问。

![图 4](assets/EbsGlory/figure-04.png)

*图 4：EBS2 的磁盘分段设计（§2.2）。*

#### 日志结构块设备

在 EBS2 中，我们开发了 LSBD 核心来支持底层 Pangu 的仅追加语义，从而将流量分为前端（即客户端 I/O）和后端（即 GC 与压缩）。图 5 展示了前端 I/O 流程，包括将用户数据持久化为一系列 4 KiB 数据块和 64B 元数据对（第 ① 步）、向用户返回响应（第 ② 步）、在事务文件中记录更新（第 ③ 步），以及更新内存索引映射（第 ④ 步）。该索引映射本质上是一棵日志结构合并树（LSM-tree），通过存储从 VD 的 LBA 到对应 DataFile ID、偏移量和长度的映射来加速定位过程。TxnFile 可在段迁移时加速索引映射重建。EBS 可以通过从 TxnFile 读取最新 I/O 的 LBA 到 DataFile 映射来恢复内存索引映射，而无需对 DataFile 中的数据块进行尾部扫描。注意，DataFile、TxnFile 以及 LSM-tree 中的 SSTable 都是 Pangu 文件。

![图 5](assets/EbsGlory/figure-05.png)

*图 5：LSBD 的数据组织与持久化格式。TxnFile：事务文件。*

#### 带 EC/压缩的 GC

EBS2 以 DataFile 为粒度运行 GC（见图 6）。当 DataFile 中的陈旧数据达到阈值时，EBS2 会从同一段下最脏的 DataFile 中收集有效数据，并将其合并为新的 DataFile，从而启动 GC。EBS2 通过更新 TxnFile 和内存索引映射来完成 GC。在 GC 期间，我们还会将采用副本方式的“REP.DataFiles”转换为采用 (8,3) EC 和 LZ4 压缩、更具空间效率的“EC.DataFiles”。

鉴于压缩会改变数据大小，我们将 EC.DataFile 组织为三个主要组成部分：DataFile Header、一系列 CompressedBlock，以及 Offset Table。压缩 DataFile 的 Header 包含魔数（标记 DataFile 的起点）、版本和校验和。每个 CompressedBlock 包含 CompressionHeader（CmpHdr）和 CompressionBody（CmpBdy）。CmpHdr 记录时间戳、压缩算法（默认 LZ4）、CmpBdy 的大小和校验和。CmpBdy 包含压缩后的数据与元数据（即压缩前的 4 KiB + 64B）。在压缩 DataFile 的末尾，我们将 VD 中原始 LBA 到压缩 DataFile 中位置的映射作为 OffsetTable 附在文件中。读取压缩数据时，EBS2 首先通过查询 OffsetTable 定位数据，然后读取并解压数据。

我们利用 GC 的机会执行纠删码和压缩转换。如有需要，EBS2 可以调度特殊类型的 GC 任务，优先选择“Rep.DataFiles”（采用副本、未压缩的数据），而非已有的“EC.DataFiles”（经过纠删码和压缩的数据），以便为传入写入腾出更多存储空间。生产环境中触发 GC 的垃圾百分比阈值会根据集群存储使用率和工作负载而变化。我们部署了一系列优化来提高 GC 效率（例如基于推断块失效时间的放置策略 [39]）。在生产环境中，对于压力最大的集群，由 GC 造成的写放大（即 BlockServer 和 GCWorker 写入的字节数除以 BlockServer 写入的字节数）小于 1.5。

![图 6](assets/EbsGlory/figure-06.png)

*图 6：EBS2 中的垃圾回收。*

#### 更高可用性的 BlockManager

Pangu 的集成增强了 EBS2 控制平面的可用性。第一，通过 Pangu 锁服务，即使三个节点中有两个发生故障，BlockManager 仍可继续为客户端提供服务。第二，EBS2 现在将 VD 元数据存储在持久且带副本的键值存储中，并作为 Pangu 文件保存；而 EBS1 将 VD 元数据存储在本地磁盘上，一旦数据丢失，可能导致修复时间延长。

#### 网络

除两项根本差异外，EBS2 采用与 EBS1 类似的网络设置。第一，在前端网络中，我们在 2×25 Gbps 网络上用用户态 TCP 实现（称为 Luna [46]）替换内核 TCP。Luna 通过采用运行至完成（run-to-completion）线程模型和零拷贝内存模型，实现了高性能（吞吐量最高提升 3.5 倍，延迟降低 53%）。第二，在后端网络中，我们使用 2×25 Gbps RDMA 网络来满足严苛的 SLA [29]。注意，上述两项变化只影响数据路径。对于控制路径，我们仍使用内核 TCP（例如 BlockManager 与 BlockServer 之间的 RPC）。

#### 快照

EBS2 的架构变化也促进了 VD 快照的创建。借助异地更新（out-of-place update），在 EBS2 中创建快照不再阻塞前台流量。相反，收到快照请求时，BlockManager 只需记录一个时间戳，并要求 BlockServer 中的快照 worker 上传上一次快照时间戳到最新时间戳之间的更新。因此，在 EBS2 中为 20GB 新数据生成快照只需约 30 秒，远少于 EBS1 中平均 33 分钟的时间。

#### 其他后台 I/O

除 GC 外，一项重要的后台任务是数据清洗（data scrubbing），它会定期扫描以检测磁盘损坏和 CPU 静默数据错误等异常。为尽量减少性能影响，我们将清洗流量与 GC 任务分离，将清洗流量限制在 10 MiB/s（即每 15 天扫描所有 DataFile），并利用心跳机制监控清洗进度。

#### 部署

我们于 2015 年发布 EBS2，随后扩展到 500 多个集群、200 万个 VD。EBS2 可以为客户机操作系统提供平均写延迟 100 µs（相比 EBS1 降低 12 倍）、最高 1 M IOPS（提升 50 倍）和最高 4,000 MiB/s 吞吐量（提升 13 倍）的虚拟磁盘。在现场，LZ4 算法的压缩比介于 43.3%～54.7% 之间，平均压缩比为 50.1%。借助 GC 中的 Compress-EC，EBS2 可以将空间占用从 3 个副本降至 0.69 个副本。由于尚未经过 GC 的 DataFile 仍以三副本存储，EBS2 在现场的平均副本数为 1.29。为便于管理，我们还将集群规模从 EBS1 中的 700 台服务器缩减到 EBS2 中约 100 台。

#### 局限性

EBS2 成功提高了空间效率，却带来了严重的流量放大。与 EBS1 相比，EBS2 将总流量从 3（即来自三副本）增加到 4.69（即来自前端的 3 加上来自后端 GC 的 1.69），导致只有 15.5% 的网络带宽用于服务 VD 的请求。为缓解这一问题，一个有前景的解决方案是采用在线 EC/压缩，即以纠删码和压缩格式直接存储用户数据。

挑战有两方面。第一，纠删码要求原始数据块至少为 16 KiB，才能实现较高的压缩与编码效率。然而在现场，近 70% 的写请求小于 16 KiB。此外，EBS 的目标是提供 100 µs 写延迟，在如此短的时间间隔内累积足够的数据可能很困难。例如，为了对所有用户写入执行压缩和纠删码（即在每个 100 µs 间隔内累积 16 KiB 数据块），一个段需要具备超过 160 MiB/s 的写吞吐量，这超过了生产环境中 90% 的段。简单地填充零可能导致更高的流量/空间放大。第二，即使使用针对延迟优化的 LZ4 算法，在 CPU 上压缩一个 16 KiB 大小的数据块仍需 25 µs，而且这种开销会随数据块增大而显著上升，对我们的服务而言是不可接受的性能损失。

### 2.3 EBS3：前台 EC/压缩

#### 概览

EBS3 利用 Fusion Write Engine（FWE）合并小写入，并采用 FPGA 卸载压缩计算，从而实现在线 EC/压缩。具体而言，EBS3 首先利用 FWE 累积来自不同 VD 不同段的写入（即图 7 中的第 ① 步）。随后，FWE 将这些传入写入组合为 DataBlock，并发送到基于 FPGA 的加速器进行数据压缩（第 ② 步）。EBS3 接着调用 Pangu，以 EC(4,2) 将压缩后的 DataBlock 持久化为 JournalFile，即第 ③ 步。持久化 JournalFile 后，EBS3 向 VD 发送 ACK，表示 I/O 完成（第 ④ 步）。然后，EBS3 复制未压缩数据，并按段保存在 BlockServer 的内存中（即 SegmentCache，第 ⑤ 步）。当 SegmentCache 中的数据达到阈值（默认 512 KiB）时，EBS3 通过主机 CPU 压缩数据，将其以 EC(8,3) 追加到 DataFile，并更新 TxnFile 和内存索引映射（第 ⑥ 步）。

对于读请求，EBS3 首先查询 BlockServer 中的 SegmentCache，因为其中包含最新数据。如果未找到，EBS3 会进一步读取内存索引映射（即 LSM-tree）。注意，JournalFile 以 EC 方式存储来自不同 VD 不同段的压缩数据。直接从 JournalFile 获取数据会造成严重的读放大（即需要伴随大量扫描进行解压）。因此，JournalFile 在运行时是只写的，仅在故障转移时读取，以在崩溃后恢复尚未转储的数据。

![图 7](assets/EbsGlory/figure-07.png)

*图 7：EBS3 的架构与 I/O 流程。*

#### Fusion Write Engine

通常，收到一批小写请求时，FWE 会等待数据总量达到阈值（默认 16 KiB），然后形成一个 DataBlock，再发送给 FPGA 压缩。我们将等待超时设为 8µs（即网卡轮询之间的间隔）。此外，我们发现坚持合并更小的写入（例如 4 KiB）会导致更高的 99 分位尾延迟（即 220%）。因此，对于小写入不频繁的集群（例如某些集群平均只有 3.72% 的工作负载是 4 KiB 写入），我们不会聚合 4 KiB 写入，而是采用传统的三副本直接追加。

#### 基于 FPGA 的压缩卸载

我们采用定制 FPGA 加速（解）压缩，其中包含一个用于缓冲新形成 DataBlock 的提交队列，以及一个用于轮询硬件压缩结果的完成队列。我们在 FPGA 内实现一个调度器，将 DataBlock 拆分为固定大小（例如 4 KiB）的切片，并使用多个执行单元并行对这些切片执行（解）压缩任务。为确保数据完整性，我们在驱动程序中放置端到端 CRC 校验。FPGA 返回压缩数据后，EBS3 会立即解压数据，并通过 CRC 校验验证数据完整性。注意，这是必要的开销，因为在故障转移期间，JournalFile 是唯一的数据来源。

图 8 展示了基于 Silesia Compression Corpus [27] 的不同数据块大小下，FPGA 卸载和仅使用 CPU 压缩的延迟与最大吞吐量。FPGA 卸载的延迟分布范围为 29～65 µs。值得注意的是，当数据块大小为 16 KiB 时，FPGA 卸载的延迟相比仅使用 CPU 降低 78%。此外，FPGA 卸载达到最高 7.3 GiB/s 的吞吐量，而仅使用 CPU 压缩只有 3.5 GiB/s。随着数据块大小增加，FPGA 卸载方案带来更大的性能收益。

![图 8](assets/EbsGlory/figure-08.png)

*图 8：基于 Silesia Compression Corpus，使用 8 核压缩时 FPGA 卸载与仅使用 CPU 的压缩性能对比。*

#### 网络

EBS3 在前端和后端均采用更高链路速率（即 2×100 Gbps）的网络。此外，我们进一步开发了 Solar [36]，一种基于 UDP 的传输协议。通过利用数据处理单元（DPU）上的硬件卸载，Solar 可以将每个存储数据块打包为一个网络包，从而实现 CPU/PCIe 旁路、简便的接收端缓冲区管理和快速多路径恢复。

#### 部署

EBS3 自 2019 年发布以来，已部署在 100 多个存储集群中，服务超过 500K 个虚拟磁盘。EBS3 提供与 EBS2 相当的性能。EBS3 引入前台 EC/压缩后，除少数边缘情况外，所有数据都可以立即以高存储效率存储。因此，现场的空间效率（即每份数据对应的副本数）从 EBS2 中的 1.29 进一步降至 EBS3 中的 0.77。此外，基于 FPGA 的压缩卸载每张卡可实现 7.3 GiB/s 吞吐量，开销范围为 29～65 µs。总体流量放大从 EBS2 中的 4.69 降至 EBS3 中的 1.59（基于现场统计，由于不同工作负载的压缩比不同，数字可能略有变化）。

![图 9](assets/EbsGlory/figure-09.png)

*图 9：在多线程和 4 KiB I/O 下，各代 EBS 的随机写/随机读延迟。线程与核绑定意味着每个线程独占一个 CPU 核。*

### 2.4 评估

为定量展示架构演进带来的改进，我们进行了大量评估。

![图 10](assets/EbsGlory/figure-10.png)

图 10：各代 EBS 使用 YCSB 和 Sysbench 的吞吐量比较（以 EBS1 为基准归一化）。

## 3 弹性：四项指标的故事

常见块设备（例如 HDD 和 SSD）的能力（例如容量和吞吐量）通常受物理属性限制，例如封装形式或接口。借助云端能力，EBS 可以为 VD 提供高得多的灵活性。本节将分享我们在获得高弹性方面的经验，包括推高上限和实现细粒度控制。

### 3.1 延迟

VD 的延迟由架构决定，也就是由请求所经过的路径决定。例如，由 EBS2 支撑的 VD，其延迟受限于两跳网络（从 BlockClient 到 BlockServer，再到 ChunkServer）、软件栈处理（即 BlockClient、BlockServer 和 Pangu）以及 SSD I/O 的延迟。因此，延迟弹性本质上是粗粒度的，也就是不同架构（例如 EBS2 和 EBS3）对应不同级别的时间开销。下面我们进一步从平均延迟和尾延迟两个角度分析现状。

**平均延迟。** 在图 11a 中，我们测量了不同代际 EBS 在各自最繁忙的前 10% 生产集群中，8 KiB 随机读/写的平均延迟分解。我们选择不将 EBS1 纳入比较，因为它已不再部署，而且其许多硬件（例如 HDD 和 10 Gbps 网络）已经过时。从比较中首先可以看到，硬件处理——包括第一跳/第二跳网络（分别标记为橙色和粉色）以及磁盘 I/O（黄色）——在 EBS2 和 EBS3 的总延迟中都占主要部分。此外，尽管 EBS3 由于前端 EC/压缩需要更多时间处理数据，但数据量减少后反过来又减少了网络传输时间（即 EBS3 的第二跳延迟更低），最终使 EBS2 和 EBS3 的整体延迟相近。第三，读与写的主要差异在于磁盘 I/O 延迟。需要注意的是，EBS2 由基于 TLC 的 SSD 支撑，而 EBS3 由基于 QLC 的 SSD 支撑。

![图 11](assets/EbsGlory/figure-11.png)

图 11：EBS 的 8 KiB 平均延迟与尾延迟分解。第一跳：从计算端到存储端的网络延迟。第二跳：从 BlockServer 到 Pangu 的网络延迟。

显然，改善平均延迟的关键是降低硬件处理开销。因此，我们构建了面向延迟敏感场景的 EBSX。EBSX 在 BlockServer 内部安装持久内存（PMem），并以三副本方式直接将数据存储在 PMem 中。与 EBS2 和 EBS3 相比，EBSX 跳过了第二跳，并通过 PMem 大幅加快磁盘 I/O。图 11a 显示，EBSX 在读写两方面都达到了 30 µs 级延迟。需要注意的是，出于空间效率考虑，PMem 中的数据最终会被刷写到 Pangu；图 11a 中的读统计数据是缓存命中（即数据位于 PMem）时的性能。

**尾延迟。** 由于硬件故障 [43,44]、配置错误 [29,36]、软件 bug [23,32] 或单纯的资源竞争 [20]，用户请求并不总能被及时处理。图 11b 给出了 EBS3 集群中 99.999 分位延迟的分解，这一分位是定义尾延迟的常用阈值 [28]。我们收集了数百万个慢请求，并计算了每个过程的平均延迟。我们观察到，BlockServer 处理占尾延迟的大部分（写为 75.4%，读为 64.6%），例如 IO 线程中的非 I/O RPC 析构、后台周期性数据巡检以及索引压缩合并。

这一观察可能相当反直觉，因为硬件相关问题通常会被归咎为罪魁祸首 [42,45]。然而，在 EBS2 和 EBS3 中，我们已经采用了一系列简单技术来提高硬件处理的服务质量。例如，网络多路径传输允许用户请求在遭遇网络异常时自动将流量切换到其他路径，以避免慢 I/O [36]。另一个例子是，我们采用备用读写策略：如果某次 I/O 的耗时超过 99.9 分位延迟，就触发到另一位置的重新尝试。

我们的分析表明，尾延迟的主要驱动因素是 BlockServer 内 I/O 与后台任务（例如段状态统计和索引压缩合并）之间的竞争。在 EBS2 和 EBS3 中，I/O 与后台任务在同一线程上执行，导致后台任务触发时 I/O 被挂起。为了解决这个问题，我们将 I/O 流程与其他任务隔离，并放到独立线程上执行。经过这些增强后，EBS3 的 99.999 分位写延迟已降至 1 ms，读延迟降至 2.5 ms（即图 11b 中的 OptWrite/OptRead）。

**小结。** 第一，延迟弹性是粗粒度的——它由架构以及所用硬件定义（例如从 EBS2 到 EBSX）。第二，优化硬件导致的延迟通常较为直接。可以缩短路径（例如跳过一跳网络）、使用更快的设备（例如 PMem），或者简单地通过多路径或重试来抵消风险。第三，软件栈导致的尾延迟尚未获得足够关注，甚至可能被视为噪声。我们的分析表明，在高速网络和快速 SSD 下，软件导致的尾延迟可能成为主导因素。

### 3.2 吞吐量与 IOPS

在 EBS 的语境中，我们经常把吞吐量和 IOPS 的弹性放在一起讨论，因为这两项指标往往受同一组机制约束。EBS 通过优化关键数据路径上的两个组件——BlockClient 和 BlockServer——来实现吞吐量/IOPS 的高弹性。

**BlockClient。** 从 VD 发出的每个 I/O 首先都会经过 BlockClient。因此，吞吐量和 IOPS 受限于 BlockClient 的处理与转发能力。在 EBS1 中，BlockClient 以内核模块形式实现，所有 I/O 请求都由 CPU 处理。在 EBS2 中，我们引入用户态 TCP 栈来处理 I/O 请求，从而把 I/O 处理移到用户空间 [46]。在 EBS3 中，我们进一步把 I/O 处理卸载到硬件：由通用 FPGA 完全绕过 CPU，直接从 VM 搬运数据、计算数据块 CRC 并发送数据包 [36]。

在图 12 中，我们测量了不同优化下 BlockClient 的最大吞吐量和 IOPS。我们观察到，对于配备 2 × 25 Gbps 网络的 EBS2，吞吐量受网络能力约束。对于配备 2 × 100 G 网络的 EBS3，瓶颈转移到 PCIe 带宽。此外，只要网络带宽仍然可用，IOPS 就会随超线程（HT）数量增加而提高。

![图 12](assets/EbsGlory/figure-12.png)

图 12：BlockClient 在不同 HT 数量下的最大吞吐量和 IOPS 变化。

**BlockServer。** 与 BlockClient 不同，请求一旦到达 BlockServer，吞吐量和 IOPS 就受并行度约束。显然，一个请求能够被拆分并以并行方式服务的程度越高，吞吐量和 IOPS 就越高。从 EBS2 开始，我们引入了三个层次的并行——SegmentGroup、Segment 和 Data Sector——以增强虚拟磁盘性能。

回顾一下，Data Sector 大小（最初为 2 MiB）在分段设计中是可配置的。减小 Data Sector 大小，可以让一个 SegmentGroup 跨更多 BlockServer 扩展，从而获得更高的吞吐量/IOPS。在生产环境中，我们进一步把 Data Sector 大小降到 128 KiB，使 EBS2（以及 EBS3）能够为每 GiB 订阅容量提供 1,000 IOPS。需要注意的是，把 Data Sector 配置得更小可能适得其反，因为写请求会变得过于碎片化，即使对于小写也会产生过多子 I/O，并给第一跳网络带来过高的压力。

**Base+Burst 分配。** 在 BlockClient 和 BlockServer 优化带来高吞吐量/IOPS 后，下一步就是高效地把吞吐量/IOPS 分配给 VD。与延迟那种粗粒度弹性不同，用户可以在不改变容量的情况下按需订阅 VD 的吞吐量和 IOPS，这被称为自动性能等级（AutoPL）。然而，我们发现实践中的吞吐量/IOPS 经常被用户超额配置，以应对偶发的工作负载突发。为了提高资源效率，我们基于以下技术提出了 Base+Burst 策略。

- **基于优先级的拥塞控制。** 我们把 I/O 分为 baseIO 和 burstIO。baseIO 在创建虚拟磁盘时预先定义，而 burstIO 根据可用能力分配（即不保证提供）。当 BlockServer 无法满足所有 I/O 需求时，它会优先处理 baseIO，以保证延迟一致。目前，单个 VD 的最大 baseIO 容量为 50,000 IOPS，最大 burstIO 容量为 1,000,000 IOPS。
- **服务器级动态资源分配。** 突发工作负载也可能给 BlockServer 的处理能力带来沉重负担。因此，从 EBS2 开始，我们设计了动态资源分配，允许 BlockServer 从后台任务（例如 GCWorker）抢占资源（带宽、CPU 核心和内存），以应对工作负载尖峰。
- **集群级热点缓解。** 为了给 burstIO 留出足够余量，尤其是在多个突发同时落到同一 BlockServer 时，我们使用集群级负载均衡来消除热点。在这种情况下，BlockManager 会积极检查流量状态，并在 BlockServer 之间更频繁地迁移段。

**小结。** 这里的第一个经验是，VD 吞吐量/IOPS 的上限由客户端（即处理和转发能力）决定，因为后端可以很容易地通过并行度扩展。此外，高吞吐量/IOPS 通常令人向往，但并不总是必需。因此，使用 Base+Burst 策略应对工作负载尖峰，对用户和厂商都可能更具经济性。

### 3.3 容量

实现容量弹性是云块存储服务的基本要求。在 EBS 中，我们进一步提供了以下特性。

- **灵活的空间调整。** 分段设计使 EBS 能够无缝支持 VD 扩缩容（即增加或删除 SegmentGroup）。EBS 目前支持从 1 GiB 到 64 TiB 的虚拟磁盘大小。
- **快速克隆 VD。** 无服务器应用的一个突出特点是需要在短时间内分配大量资源（例如 VD）。为了支持这一点，EBS 使用 Pangu 文件的硬链接，使得只需下载一份快照，就能在存储集群内克隆多个磁盘。因此，EBS2 可以在 1 分钟内创建最多 10,000 个虚拟磁盘（每个 40 GiB）。

## 4 可用性：扩展的阴暗面

可用性一直是云服务的优先事项。在 EBS 中，我们尤其关注爆炸半径（blast radius）——其定义为发生故障时经历服务不可用的 VD 数量。下面我们对爆炸半径分类如下。

- **全局。** 面对此类事件时，整个集群的服务可用性都会受到影响。一个简单例子是 BlockManager 异常运行，导致整个集群以非预期方式运行（例如配置错误造成网络拥塞以及随后的重试风暴）。需要注意的是，EBS 服务按集群运行，这里不讨论数据中心级故障。
- **区域。** 对于区域事件，我们将其定义为导致一个或多个组件拒绝为若干 VD 提供服务的故障。例如，当某个 BlockServer 崩溃时，由它承载的 VD 会经历中断，直到相应段被迁移，或所有进入的 I/O 被转发出去。
- **个体。** 当个体事件发生时，只有一个 VD 受到影响。典型例子包括磁盘内部出现不可纠正错误（并随后进行读重试），以及软件 bug 导致写入失败并被重定向。

最小化爆炸半径的一个直接方案是设置更小的集群。在 EBS2 和 EBS3 中，我们把集群规模从 EBS1 的 700 个节点缩小到约 100 个节点。好处很明显：现在受全局事件影响的 VD 少得多。然而，这种方法虽然直接有效，却无法缓解区域和个体故障事件。

与此同时，由于两个趋势，区域事件可能变得更加严重。第一，EBS2 引入分段，把一个 VD 拆分成 32 GiB 的段，因此 EBS2（或 EBS3）中的一个 VD 由多个 BlockServer 支撑，而 EBS1 中只由一个 BlockServer 支撑。此外，从 EBS1 到 EBS2 和 EBS3，VD 的平均容量只略有增加（例如从 197 GiB 增至 220 GiB）。因此可以得出结论：在 EBS2 和 EBS3 中，一个 BlockServer 承载的 VD 数量远多于 EBS1。于是，当某个 BlockServer 崩溃时，会有更多 VD 受到影响。

此外，由于从 EBS2 开始段可以被迁移，个体事件可能级联成区域故障。例如，曾发生过一次内部事故：EBS2 集群中有数十个 BlockServer 持续崩溃并重启，导致整个集群容量下降，并影响了数千个 VD 的 I/O 质量。最初，一个有缺陷的段因代码逻辑 bug 导致其所在 BlockServer 崩溃——这是一个个体事件。随后，控制平面尝试把该段迁移到其他 BlockServer。然而，由于客户端不断重试失败请求，每个加载该段的 BlockServer 也随之崩溃，从而把个体事件变成了区域故障。如果不进行人工干预，这种故障很容易在短时间内升级为整个集群中断。需要注意的是，级联故障并非 EBS 独有（例如 HBase 中的案例 [4–6]）。

为了适应区域和个体事件的发展趋势，我们进一步在控制平面和数据平面提出技术来提升 EBS 的可用性。

### 4.1 控制平面：联邦式 BlockManager

在每个集群中，EBS2 的控制平面（在 §2 中称为 BlockManager）最初由一组三个节点组成，并利用 Pangu 提供的分布式锁服务进行领导者选举。组内的领导者节点为该集群处理所有控制平面请求，并把与 VD 相关的任何状态变更持久化到 Pangu 中存储的单一元数据表。

这种设置带来了两个挑战。第一，单个领导者用一个服务器为集群中的所有 VD 提供服务。随着 VD 密度增长，其服务中断的概率和规模都会升高。第二，单个元数据表承载集群中 VD 的元数据。一旦元数据表的某一部分损坏，BlockManager 可能无法把元数据加载到内存，并在元数据表修复之前无法为 VD 提供服务。在生产环境中，我们看到过去几年每个集群的 VD 密度持续上升，这促使我们解决这两个问题，以提供高可用性。具体来说，自 EBS2 首次尝试部署 100 节点集群以来，每个集群的平均 VD 数量已从 20,000 增加到 100,000。相应地，CPU 和内存消耗分别增加了 4.1 倍和 4.5 倍。

图 13 展示了联邦式 BlockManager 的架构——这是我们在控制平面可用性问题上的解决方案。现在每个集群都有多个 BlockManager，并由专门管理这些 BlockManager 的 CentralManager 负责协调。每个 BlockManager 进一步管理数百个 VD 级分区，每个分区对应一张只存储一小部分 VD 元数据的元数据表。VD 到分区的映射是静态的；给定一个 VD，我们使用哈希算法计算其对应分区。客户端并不知道分区的概念。对于给定 VD，客户端可以查询集群中的所有 BlockManager，找出负责该 VD 的 BlockManager，然后把所有控制平面请求发送给它。

![图 13](assets/EbsGlory/figure-13.png)

图 13：联邦式 BlockManager 架构。

需要注意的是，现在的每个 BlockManager 只有一个节点，而不是三个节点（一个领导者、两个备用节点）。当某个 BlockManager 发生故障时，CentralManager 会重新分配其分区给其他 BlockManager，后者随后把分区的元数据表从 Pangu 加载到内存，并开始为 VD 提供服务。由于一个分区中的 VD 数量相对较少，加载时间只有数百毫秒，因此不需要让备用节点持续获取最新元数据更新来实现快速领导者切换。为确保分区调度的可用性，CentralManager 基于 Pangu 的锁服务由三个节点组成。

拥有多个 BlockManager 有效降低了单领导者服务中断的爆炸半径，因为现在每个 BlockManager 只处理其管理分区中一部分 VD 的请求。对于单表问题，我们没有选择创建更多 BlockManager，而是采用分区设计，原因有两个。第一，通过分区，我们可以让单个元数据表中的 VD 数量保持较少。对于一个拥有 100,000 个 VD 的集群，我们需要 1,000 张表，才能把元数据表故障的爆炸半径降到 100 以下；而在 100 节点集群中创建 1,000 个 BlockManager 并不具备资源效率。第二，多个 BlockManager 的概念主要用于把工作负载分散到多台服务器，从而减少因 CPU 和内存资源限制导致服务中断的概率。需要注意的是，CentralManager 只管理 BlockManager 注册和分区调度，因此与系统可用性的关联较小。

在分布式存储系统控制平面中，工业界也能找到类似降低爆炸半径的设计。HDFS Federation [1] 与联邦式 BlockManager 类似，但它没有考虑元数据表故障模式。HDFS Federation 中的每组 NameNode 都把元数据持久化到本地磁盘；当本地磁盘中的数据损坏时，对该组 NameNode 的所有请求都会变得不可用。AWS Physalia [24] 部署称为 cell 的小型单元，每个单元由七个节点组成，运行 Paxos 算法，并为一组 VD 提供服务。不同之处在于，联邦式 BlockManager 采用两级 VD 管理方案，每一级分别强调单节点故障和单表故障的爆炸半径。

### 4.2 数据平面：逻辑故障域

EBS2 的数据平面由多个 BlockServer 组成，每个 BlockServer 承载数千个段，并处理这些段的 I/O 请求。当某个 BlockServer 崩溃时，控制平面会把段迁移到集群中的其他 BlockServer，使 I/O 服务能够在其他 BlockServer 上恢复。然而，这种机制意味着故障可能在 BlockServer 之间级联。具体来说，如果崩溃是由错误段引起的（例如回忆前面生产环境中的代码 bug 案例），迁移之后，BlockServer 恢复请求后会再次崩溃。讽刺的是，在这种情况下，为了更快恢复而优化段调度，反而可能导致更多 BlockServer 崩溃，甚至可能造成整个集群中断。

根据部署经验，我们得到了几点观察。第一，故障通常源自单个 VD 或段的请求，因此我们需要监控段的状态，而不是 BlockServer 的状态。第二，故障根因大多来自软件错误（例如 bug 或配置错误），因为硬件或机械故障不太可能随迁移的段一起移动。软件导致的故障可能很难定位罪魁祸首，更不用说构建自动恢复工具。相反，更实际的方法是主动降低影响。第三，如果不加干预，级联故障可能迅速传播到整个集群。作为分布式服务，偶尔经历少量 BlockServer 关机是可以接受的，但集群级中断不可接受。

基于这些观察，我们设计了逻辑故障域。核心思想是：把任何可疑段分组到少量 BlockServer 中进行隔离，避免其他 BlockServer 乃至整个集群受到影响。我们首先为每个段关联一个最大容量为三的独立令牌桶。每次迁移到新的 BlockServer 都会消耗一个令牌，令牌每 30 分钟补充一次。当令牌桶为空时，该段的后续迁移只能在三个预先指定的 BlockServer 中选择，这三个 BlockServer 被称为该段的逻辑故障域。令牌桶设计并不限制迁移次数，而是限制迁移范围。当段成功加载到某个 BlockServer，并且能够在数分钟内稳定地处理 I/O 请求后，我们就解除故障域约束。

段级故障域可以有效隔离错误段。然而，如果存在多个错误段（例如来自同一个 VD），甚至存在多个错误 VD，那么段级故障域不足以阻止多个级联故障同时发生。我们的解决方案是把故障域合并为一个。具体来说，当有多个段各自形成故障域时，我们选择第一个故障域作为全局故障域，从而确保级联故障最多隔离三个 BlockServer，同时不降低集群容量。之后任何令牌桶为空的段，都会共享同一个全局故障域。回顾一下，我们为每个段关联三个令牌。因此，一个正常段意外与错误段共享同一迁移路径的概率很小（注意集群规模为 100 个节点），这有效减少了漏判。这样一来，我们就能高效识别任何错误段，并对其他 VD 造成很小的影响。

部署逻辑故障域之后，我们成功防御了若干次可能由迁移引发的级联故障导致的中断。证据表明，一些开源存储系统也时常遭遇同样的问题。例如，HBase 社区报告了若干具有类似症状并导致系统中断的 bug [4–6]。然而，它们的处理方式侧重于解决 bug，并通过物理隔离来减小爆炸半径（类似于我们最初的尝试）；逻辑故障域则一劳永逸地防止级联故障造成集群级中断。

### 4.3 经验教训

第一，随着更高密度的 SSD（例如 QLC NAND）越来越容易获得，以及 CPU 或其他定制硬件（例如 DPU）处理能力不断增强，可以预见到分布式存储系统——不只是 EBS——中一个崩溃节点会影响越来越多的用户。因此，区域故障事件会变得更频繁和/或更严重。在这种情况下，联邦式 Manager 的关键优势在于：它能在不牺牲大规模集群灵活性的前提下获得更小的爆炸半径。

第二，在用户与底层服务之间设置转发层在分布式服务中很常见，例如分布式键值存储 [2] 和云存储服务 [22,25]。然而，这也意味着请求或某些数据结构在故障时会被重定向到其他目的地，使个体事件（例如 bug 或配置错误）变成区域甚至全局事件。我们并不以主动恢复或避免这些故障为目标，因为这类事件（例如 bug 或人为错误）无法预测。相反，逻辑故障域以反应式方式工作，把可疑对象限制在少数受控服务器中，并且不依赖人工干预。

## 5 EBS 将计算卸载给谁

为了获得更好性能或实现某些特性（例如裸金属服务器），把软件栈卸载到专用硬件上的做法，在云厂商 [10,11] 和硬件厂商 [8,12,13] 中都越来越流行。在 EBS 的演进过程中，我们也把 FPGA 同时用于前端 BlockClient（即运行基于 UDP 的定制协议 Solar [36]）和后端 BlockServer，以在 EBS3 中加速压缩/EC。在以下小节中，我们首先说明这两项卸载背后的动机。更重要的是，我们会讨论为什么这两项最终都放弃了基于 FPGA 的方案，却走上了不同道路——BlockClient 采用 ASIC，BlockServer 采用 ARM CPU。

### 5.1 卸载 BlockClient

从 EBS2 开始，随着后端 BlockServer 能够利用分段实现高吞吐量/IOPS，前端 BlockClient 成为瓶颈。BlockClient 一直受限于 CPU 密集型任务，包括计算 CRC、加密以及执行逐 I/O 表查找。我们的压力测试显示，在 BlockClient 中需要 4 个 CPU 核心才能跑满一块 2 × 25 Gbps 网卡。新出现的高速网络会要求核心数量翻倍甚至增加到四倍。更重要的是，与 BlockClient 同机部署的弹性计算服务（ECS，我们的 VM 服务）要求服务器具备裸金属条件（即所有 CPU 核心都分配给用户）。因此，把 BlockClient 处理卸载到定制硬件不仅值得推荐，而且是必须的。

我们最初为 BlockClient 构建了基于 FPGA 的方案，后来决定直接在生产系统中部署这个版本。原因是当时直接采用基于 ASIC 的方案需要长得多的开发周期。另一方面，采用 ASIC 方案在当时也不理想，因为其功耗更高且系统复杂度更高。

然而，在生产环境中运行数年后，我们发现 FPGA 实际上并不是 BlockClient 卸载的理想选择。主要缺点是稳定性不足。具体来说，在通过 CRC 不匹配识别出的数据损坏事件中，有 37% 是直接由 FPGA 引起的错误造成的，例如过热、信号干扰和时序问题。这是因为 FPGA 对环境条件敏感，并且要求精确时序，而温度波动和电噪声等多种因素都可能破坏时序。此外，与 FPGA 相关的问题占 BlockClient 运行停机时间的 22%。典型原因包括硬件故障、FPGA 逻辑中的软件 bug，以及与更新后的系统组件不兼容。除了可靠性问题，FPGA 的频率也相当有限（例如约 200 MHz 到 500 MHz），这限制了其适应高速网络的潜力。

因此，我们后来转向采用基于 ASIC 的方案。FPGA 版 BlockClient 的初步部署显著节省了我们向 ASIC 过渡的时间和精力（即 FPGA 方案与 ASIC 方案发布之间约间隔 12 个月）。与 FPGA 相比，基于 ASIC 的卸载只需要约 5% 的资本支出和约三分之一的功耗。此外，ASIC 针对特定任务在硬件层面进行了优化，能够更高效地利用资源并实现更高时钟周期。另一个关键推动因素是，BlockClient 的主要功能通常比较稳定，包括数据搬运、数据计算（例如 CRC 和加密）以及网络数据包处理。因此，我们不需要定期重新设计芯片。部署后的现场统计表明，ASIC 的故障率比 FPGA 低一个数量级。

### 5.2 卸载 BlockServer

卸载 BlockServer 的目标是在保持性能的同时降低成本。EBS3 在前台引入数据压缩，以减少流量和空间放大。然而，即使使用针对延迟优化的 LZ4 压缩算法，软件方案处理 16 KiB 数据块时压缩延迟仍高达 25 µs（占总写延迟的 25.6%），而且随着数据块增大，延迟会显著上升。此外，要达到 4,000 MiB/s 吞吐量，至少需要 8 个 CPU 核心，这会导致资源竞争加剧、性能下降。因此，必须进行卸载，以避免软件压缩带来的性能损失。

虽然基于 FPGA 的卸载表现出更优的性能指标（见图 8），但现场部署也暴露了其在可持续性和成本效益方面的局限。第一，BlockServer 也面临类似的 FPGA 不稳定问题。过去一年中，每 10,000 台已部署的生产 BlockServer 中，我们平均记录到约 150 次由 FPGA 异常导致的压缩卸载失败。第二，我们正在探索针对不同温度特征的数据块优化压缩算法，以尽量减少存储开销。例如，对分离出的冷数据块使用 ZSTD 算法，可以进一步实现平均 17% 的空间缩减。然而，FPGA 固有的资源限制使其无法动态适应多种压缩算法。最后，与 BlockClient 的规模相比，BlockServer 的规模仍不足以摊薄 FPGA 开发不断上升的成本。

基于这些考虑，我们正在把卸载目标重新转向服务器 CPU。这一转变的动因是多核 CPU 及其内置专用计算单元的出现，它们在保持相当性能指标的同时提供了更优的成本效率。值得注意的例子包括鲲鹏 920 ARM CPU [41] 和倚天 710 ARM CPU [9]，它们都配备了用于压缩加速的专用单元。测试结果表明，与基于 FPGA 的卸载相比，倚天 710 的平均 LZ4 压缩延迟仅高 1.3 µs，而 16 个 ARM 核心可以达到同等的压缩吞吐量。

与 BlockClient 不同，我们选择不为 BlockServer 使用 ASIC，原因有两个。第一，BlockServer 没有裸金属要求，因此使用 CPU 核心不受限制。此外，BlockServer 的功能（也称为算子）处于不断变化之中，例如会引入新的压缩和垃圾回收算法。在这种情况下，采用 ASIC 可能需要不时进行彻底改造，即使对云厂商规模而言，成本也可能高得令人望而却步。

### 5.3 现场经验与教训

第一，凭借高灵活性和有竞争力的性能，FPGA 无疑是许多硬件卸载场景的首选。我们也在 BlockClient 和 BlockServer 中采用了 FPGA 进行概念验证。然而，频繁的错误和高昂的资本支出让我们意识到，FPGA 可能不是大规模存储系统的理想加速选项。

第二，ASIC 和 ARM 都适合计算到存储架构，但适用方式不同。计算端由于规模庞大而对成本敏感，并且拥有稳定的算子，例如处理（例如加密）和转发，符合 ASIC 的特点。存储后端可能频繁升级（例如改进 GC 算法、为 ZNS SSD 优化主机 FTL），并且优先考虑任务之间的低干扰。因此，多核 ARM CPU 成为合适的选择。

## 6 假如？

演进 EBS 是一段漫长的旅程。在此过程中，我们曾经构想甚至尝试过一些后来被证明不切实际的有前景想法，这并不奇怪。下面我们把这类讨论总结为一系列“假如？”。

**问题 1：如果从未采用日志结构设计会怎样？**

开发 EBS2 时，我们最初尝试通过分段来扩展 EBS1，但后来由于工程投入过高而放弃了这个想法。需要注意的是，这个想法（即带分段的原地更新）如果继续开发下去，可以满足 EBS2 对高性能和空间效率的要求。然而，这个想法对 EBS3 仍然不够。前台 EC/压缩要求存储系统在持久化之前聚合足够多的数据，才能实现高效的数据缩减。例如，在 4 KiB 条带单元大小下，EC(8,3) 的一个条带需要 32 KiB 数据，而 16 KiB 的压缩单元可以获得更高压缩率。在 §2.2 中我们已经说明，小写（小于 16 KiB）占主导，同时低写延迟需求又阻止我们为单个段聚合 16 KiB 数据。日志结构设计可以通过允许来自不同 VD 的段合并在一起并刷写到日志，轻松解决这个问题。

我们认为 Ceph [3] 也面临类似问题，因为它缺少像 BlockServer 这样的日志结构层。要在 Ceph Block Device 和 CephFS 中使用 EC，使用 FileStore 的用户需要在纠删码池之前建立写回模式的缓存层。使用 BlueStore 时，Ceph 会对现有条带执行部分写（即读-改-写），而不聚合数据，从而产生额外网络开销；EBS3 则始终向 Pangu 写入完整 EC 条带。

**问题 2：如果用开源软件构建 EBS 会怎样？**

初看之下，人们可能认为可以用一系列开源软件构建云级块存储。例如，可以用 HBase [2]（一种日志结构分布式键值存储）和 HDFS [7]（一种分布式文件系统）分别替代块层（即 BlockServer 和 BlockManager）和文件层（即 Pangu）。然而，这两种设计存在显著差异。EBS 是块接口、软件和硬件的协同设计。在块层，索引专门针对块服务定制。对于每个段，键空间是确定的。具体来说，每个段表示一个由 4 KiB 块组成的 32 GiB 段地址空间，因此键空间只包含 800 万个数字。这种确定性特性允许为索引结构高效分配内存。为了实现低 I/O 平均延迟和尾延迟，EBS 采用硬件卸载（即把压缩算法卸载到 FPGA 和 ARM CPU）以及定制网络协议 [36]，并把非 I/O 活动从关键 I/O 路径中解耦，例如使用独立 GCWorker 执行垃圾回收，以及把索引压缩合并过程移到后台线程。在文件层，Pangu 是一个高性能存储系统，它为高速存储设备（即 NVMe SSD）构建专用用户态文件系统，部署高速网络（即 RDMA），并集成各种硬件卸载技术 [35]。

**问题 3：如果 Pangu 和 EBS 从未分离会怎样？**

简短的回答是：这种一体化会显著阻碍 EBS 的发展。回顾一下，在 EBS1 中，BlockManager 和 BlockServer 与持久化层（即 ChunkServer 和 ChunkManager）集成在一起。随着工程团队规模扩大，这种组织方式变得越来越不可接受。第一，为了支持各种功能和性能优化，块层与 chunk 层之间的接口变得极其复杂——EBS1 一度有近 10 套持久化 API。维护如此复杂的代码库无疑会拖慢开发进度。例如，当时由于软件 bug 或组件之间不兼容造成的延迟，EBS 发布一次重大升级最多可能需要 10 个月。

把底层持久化层（即 Pangu）从 EBS 中解耦，并采用统一的日志结构接口，显然促进了开发和沟通。此外，独立的块层使段能够跨多个存储节点快速创建和迁移，而不受数据块位置影响。分离式架构还把单点故障的影响范围限制在各层内部。更重要的是，这种解耦还允许我们集成新兴技术（例如基于 FPGA 的加速器），并把 Pangu 扩展为面向其他服务（例如对象存储 [17] 和文件存储 [15]）的通用 DFS。

## 7 相关工作与结论

云块存储是大多数云厂商提供的一种流行服务 [14,18,19,25,30]。此外，学术界在构建和优化此类系统方面也付出了巨大努力，例如 Salus [40]、Ursa [34]、Blizzard [37] 和 LSVD [31]。本文与上述工作的不同之处在于，我们不仅按时间顺序回顾了 EBS 设计背后的演进，还全面总结了沿途获得的经验教训，包括弹性、可用性、硬件卸载以及失败或替代方案。

## 致谢

作者感谢我们的指导教授 George Amvrosiadis 和匿名审稿人认真细致的评审，感谢 Pangu 和 Kuafu 团队的大力支持，也感谢 Yikang Xu 在 EBS2 开发中的贡献。本研究部分得到阿里巴巴 ARF 计划和 NSFC（62102424）的支持。

## 参考文献

以下按原文顺序整理，书目信息保持英文；已合并断行、移除页眉页脚，并修复因换行产生的断词。共 46 条。

1. Apache Hadoop 3.3.6 - HDFS federation. https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/Federation.html.
2. Apache Hbase. https://hbase.apache.org/.
3. Erasure code – ceph documentation. https://docs.ceph.com/en/latest/rados/operations/erasure-code.
4. HBASE-14598. https://issues.apache.org/jira/browse/HBASE-14598.
5. HBASE-22072. https://issues.apache.org/jira/browse/HBASE-22072.
6. HBASE-22862. https://issues.apache.org/jira/browse/HBASE-22862.
7. HDFS architecture guide. https://hadoop.apache.org/docs/r1.2.1/hdfs_design.html.
8. The fungible DPU™: A new category of microprocessor for the data-centric era : Hot chips 2020. In Proc. of IEEE HCS, 2020.
9. Alibaba Cloud unveils new server chips to optimize cloud computing services. https://www.alibabacloud.com/blog/598159?spm=a3c0i.23458820.2359477120.113.66117d3fm03t9b, 2021.
10. AWS Nitro system. https://aws.amazon.com/ec2/nitro/, 2021.
11. A detailed explanation about Alibaba Cloud CIPU. https://www.alibabacloud.com/blog/599183?spm=a3c0i.23458820.2359477120.3.76806e9bESi3SD, 2021.
12. Intel Infrastructure Processing Unit. https://www.intel.com/content/www/us/en/products/details/network-io/ipu/e2000-asic.html, 2021.
13. NVIDIA BlueField Data Processing Units. https://www.nvidia.com/en-us/networking/products/data-processing-unit/, 2021.
14. About Google Persistent Disk. https://cloud.google.com/compute/docs/disks, 2023.
15. Alibaba Cloud Apsara File Storage NAS. https://www.alibabacloud.com/help/en/nas, 2023.
16. Alibaba Cloud Elastic Block Storage devices. https://www.alibabacloud.com/help/en/elastic-compute-service/latest/block-storage-overview-elastic-block-storage-devices, 2023.
17. Alibaba Cloud Object Storage Service. https://www.alibabacloud.com/help/en/object-storage-service, 2023.
18. Amazon Elastic Block Store. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AmazonEBS.html, 2023.
19. Introduction to Azure managed disks. https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview, 2023.
20. M. Ajdari, W. Lee, P. Park, J. Kim, and J. Kim. FIDR: A scalable storage system for fine-grain inline data reduction with efficient memory handling. In Proc. of IEEE/ACM MICRO, 2019.
21. J. Axboe. Flexible i/o tester. https://github.com/axboe/fio, 2017.
22. D. Beaver, S. Kumar, H. C. Li, J. Sobel, and P. Vajgel. Finding a needle in haystack: Facebook’s photo storage. In Proc. of USENIX OSDI, 2010.
23. J. Bornholt, R. Joshi, V. Astrauskas, B. Cully, B. Kragl, S. Markle, K. Sauri, D. Schleit, G. Slatton, S. Tasiran, et al. Using lightweight formal methods to validate a key-value storage node in Amazon S3. In Proc. of ACM SOSP, 2021.
24. M. Brooker, T. Chen, and F. Ping. Millions of tiny databases. In Proc. of USENIX NSDI, 2020.
25. B. Calder, J. Wang, A. Ogus, N. Nilakantan, A. Skjolsvold, S. McKelvie, Y. Xu, S. Srivastav, J. Wu, H. Simitci, J. Haridas, C. Uddaraju, H. Khatri, A. Edwards, V. Bedekar, S. Mainali, R. Abbasi, A. Agarwal, M. F. u. Haq, M. I. u. Haq, D. Bhardwaj, S. Dayanand, A. Adusumilli, M. McNett, S. Sankaran, K. Manivannan, and L. Rigas. Windows azure storage: A highly available cloud storage service with strong consistency. In Proc. of ACM SOSP, 2011.
26. B. F. Cooper, A. Silberstein, E. Tam, R. Ramakrishnan, and R. Sears. Benchmarking cloud serving systems with YCSB. In Proc. of ACM SoCC, 2010.
27. S. Deorowicz. Silesia compression corpus. https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia, 2014.
28. P. DeSantis. Peter desantis keynote recap - AWS re:Invent 2022. https://caylent.com/blog/peter-de-santis-keynote-recap-aws-re-invent-2022, 2022.
29. Y. Gao, Q. Li, L. Tang, Y. Xi, P. Zhang, W. Peng, B. Li, Y. Wu, S. Liu, L. Yan, et al. When cloud storage meets RDMA. In Proc. of USENIX NSDI, 2021.
30. S. Ghemawat, H. Gobioff, and S.-T. Leung. The google file system. In Proc. of ACM SOSP, 2003.
31. M. H. Hajkazemi, V. Aschenbrenner, M. Abdi, E. U. Kaynar, A. Mossayebzadeh, O. Krieger, and P. Desnoyers. Beating the I/O bottleneck: a case for log-structured virtual disks. In Proc. of ACM EuroSys, 2022.
32. L. Huang, M. Magnusson, A. B. Muralikrishna, S. Estyak, R. Isaacs, A. Aghayev, T. Zhu, and A. Charapko. Metastable failures in the wild. In Proc. of USENIX OSDI, 2022.
33. A. Kopytov. Sysbench. https://github.com/akopytov/sysbench, 2021.
34. H. Li, Y. Zhang, D. Li, Z. Zhang, S. Liu, P. Huang, Z. Qin, K. Chen, and Y. Xiong. Ursa: Hybrid block storage for cloud-scale virtual disks. In Proc. of ACM EuroSys, 2019.
35. Q. Li, Q. Xiang, Y. Wang, H. Song, R. Wen, W. Yao, Y. Dong, S. Zhao, S. Huang, Z. Zhu, et al. More than capacity: Performance-oriented evolution of Pangu in Alibaba. In Proc. of USENIX FAST, 2023.
36. R. Miao, L. Zhu, S. Ma, K. Qian, S. Zhuang, B. Li, S. Cheng, J. Gao, Y. Zhuang, P. Zhang, et al. From luna to solar: the evolutions of the compute-to-storage networks in Alibaba Cloud. In Proc. of ACM SIGCOMM, 2022.
37. J. Mickens, E. B. Nightingale, J. Elson, D. Gehring, B. Fan, A. Kadav, V. Chidambaram, O. Khan, and K. Nareddy. Blizzard: Fast, cloud-scale block storage for cloud-oblivious applications. In Proc. of USENIX NSDI, 2014.
38. M. Rosenblum and J. K. Ousterhout. The design and implementation of a log-structured file system. In Proc. of ACM SOSP, 1991.
39. Q. Wang, J. Li, P. P. C. Lee, T. Ouyang, C. Shi, and L. Huang. Separating data via block invalidation time inference for write amplification reduction in Log-Structured storage. In Proc. of USENIX FAST, 2022.
40. Y. Wang, M. Kapritsos, Z. Ren, P. Mahajan, J. Kirubanandam, L. Alvisi, and M. Dahlin. Robustness in the salus scalable block store. In Proc. of USENIX NSDI, 2013.
41. J. Xia, C. Cheng, X. Zhou, Y. Hu, and P. Chun. Kunpeng 920: The first 7-nm chiplet-based 64-core ARM SoC for cloud services. Proc. of IEEE Micro, 2021.
42. J. Zhang, M. Kwon, D. Gouk, S. Koh, C. Lee, M. Alian, M. Chun, M. T. Kandemir, N. S. Kim, J. Kim, et al. FlashShare: Punching through server storage stack from kernel to firmware for Ultra-Low latency SSDs. In Proc. of USENIX OSDI, 2018.
43. T. Zhang, J. Wang, X. Cheng, H. Xu, N. Yu, G. Huang, T. Zhang, D. He, F. Li, W. Cao, et al. FPGA-accelerated compactions for LSM-based key-value store. In Proc. of USENIX FAST, 2020.
44. X. Zhang, X. Zheng, Z. Wang, H. Yang, Y. Shen, and X. Long. High-density multi-tenant bare-metal cloud. In Proc. of ACM ASPLOS, 2020.
45. B. Zhu, Y. Chen, Q. Wang, Y. Lu, and J. Shu. Octopus+: An RDMA-enabled distributed persistent memory file system. ACM Trans. on Storage, 17(3):1–25, 2021.
46. L. Zhu, Y. Shen, E. Xu, B. Shi, T. Fu, S. Ma, S. Chen, Z. Wang, H. Wu, X. Liao, et al. Deploying user-space TCP at cloud scale with LUNA. In Proc. of USENIX ATC, 2023.
