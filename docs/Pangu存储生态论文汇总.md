# 阿里盘古（Pangu）存储生态论文汇总

> 更新时间：2026-09-30  
> 本目录按“直接讨论 Pangu / 阿里云存储生产系统 / 相关生态与运维可靠性”三层收集。这里的“全量”指截至 2026-09-30 已公开、可核验的 2020–2026 年顶级系统与存储会议论文；不把无法证明与 Pangu 有直接关系的普通存储论文强行归入 Pangu。

## 一、范围与边界

### 1. 直接 Pangu 与核心存储

论文明确讨论 Pangu、阿里云 EBS/OSS/Fisc，或是 Pangu 演进中直接涉及的核心数据通路、块存储、对象存储和混合存储技术。

### 2. 阿里云存储产品与生产系统

作者来自 Alibaba/Alibaba Cloud，研究对象是云块存储、云文件系统、云数据库共享存储、文件同步或相关生产系统。它们不一定在标题中出现 “Pangu”，但属于同一存储生态或可直接借鉴到 Pangu/HDFS。

### 3. 外围生态与运维可靠性

包括阿里生产环境的 SSD/NVMe 可靠性、日志压缩等。这些论文不是 Pangu 架构论文，但对大规模存储系统的可靠性、可观测性和成本治理有直接价值。

### 4. 未下载的 ACM 论文

SIGCOMM/SIGMOD 论文页面可核验，但 ACM PDF 需要机构访问权限。本次没有绕过付费墙，因此仅保留 DOI 元数据，没有伪造本地 PDF。

---

## 二、论文逐篇摘要

### A. 直接 Pangu 与核心存储

#### 1. Buffer-Controlled Writes to HDDs for SSD-HDD Hybrid Storage Server（FAST 2020）

- **核心问题**：SSD-HDD 混合存储中，写入突发会造成 HDD 队列堆积、前台读写抖动和尾延迟。
- **核心思路**：把 HDD 写入从“尽快落盘”变成受控的缓冲与调度问题，根据 SSD 缓存空间、后台写入速率和前台负载动态控制写入释放节奏。
- **主要启示**：冷热介质之间不能只靠静态缓存容量划分；需要把写回速率、队列深度、前台 I/O 延迟和缓存水位放在同一个闭环控制器中。
- **对 HDFS/Pangu 的借鉴**：可用于 DataNode 本地盘冷热分层、EC 重构写入限速、SSD 元数据缓存回写和慢盘保护。
- **本地 PDF**：`01_直接Pangu与核心存储/Buffer_Controlled_Writes_to_HDDs.pdf`

#### 2. POLARDB Meets Computational Storage: Efficiently Support Analytical Workloads in Cloud-Native Relational Database（FAST 2020）

- **核心问题**：云原生数据库的分析型查询会消耗大量 CPU、网络和存储带宽，传统数据库主机执行路径难以同时满足弹性和成本要求。
- **核心思路**：将部分过滤、扫描和分析处理下沉到计算存储设备，减少数据搬运，并通过数据库与设备协同优化 I/O 路径。
- **主要启示**：存储系统不只是提供字节读写，还可以向上暴露面向数据处理的能力。
- **对 HDFS/Pangu 的借鉴**：适合探索 DataNode 侧的校验、过滤、压缩、EC 局部重构和 ORC/Parquet 预处理卸载；但要严格评估设备异构性、故障恢复和运维复杂度。
- **本地 PDF**：`01_直接Pangu与核心存储/POLARDB_Meets_Computational_Storage.pdf`

#### 3. When Cloud Storage Meets RDMA（NSDI 2021）

- **核心问题**：云存储逐渐受网络带宽和 CPU 协议栈开销限制，传统 TCP 路径难以跟上 SSD/NVMe 性能增长。
- **核心思路**：将 RDMA 引入阿里云生产云存储，围绕可靠性、SLA、拥塞控制、故障处理和成本做系统化设计，而不是只替换传输协议。
- **主要启示**：高性能网络落地的关键不是单点吞吐，而是端到端的流控、隔离、故障降级和容量规划。
- **对 HDFS/Pangu 的借鉴**：可参考 DataNode pipeline、EC 重构、远程读写和副本复制的 RDMA 化路径；需要同时建设 fallback、连接回收、拥塞隔离和指标体系。
- **本地 PDF**：`01_直接Pangu与核心存储/When_Cloud_Storage_Meets_RDMA.pdf`

#### 4. More Than Capacity: Performance-oriented Evolution of Pangu in Alibaba（FAST 2023）

- **核心问题**：Pangu 早期主要解决容量与可靠性，随着 SSD、RDMA 和云上高性能业务发展，系统瓶颈转移到网络、CPU、缓存和软件栈。
- **核心思路**：总结 Pangu 从容量型存储向性能型存储演进的生产实践，包括 SSD 化、RDMA、用户态存储 OS、流量放大削减、远程直接缓存访问和 CPU 计算卸载。
- **主要启示**：硬件升级只有在软件栈同步消除流量放大、拷贝、协议和 CPU 开销后才能转化为业务收益。
- **对 HDFS/Pangu 的借鉴**：优先建立“每字节数据在客户端—网络—DataNode—磁盘路径上的放大分解”，再决定 RDMA、用户态 I/O、缓存或硬件卸载的投入顺序。
- **本地 PDF**：`01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf`

#### 5. Fisc: A Large-scale Cloud-native-oriented File System（FAST 2023）

- **核心问题**：传统分布式文件系统客户端较重、租户隔离不足，难以适配多租户云原生场景。
- **核心思路**：围绕云原生应用重构文件系统的数据面与控制面，降低客户端负担，强化资源隔离、弹性和多租户服务能力。
- **主要启示**：云原生文件系统的重点不只是把文件系统容器化，而是重新设计客户端、资源治理、故障域和服务化接口。
- **对 HDFS/Pangu 的借鉴**：可研究轻量客户端、租户级 QoS、按工作负载弹性扩缩、元数据与数据面解耦，以及对短生命周期任务的快速挂载。
- **本地 PDF**：`01_直接Pangu与核心存储/Fisc_A_Large_scale_Cloud_native_oriented_File_System.pdf`

#### 6. SMRSTORE: A Storage Engine for Cloud Object Storage on HM-SMR Drives（FAST 2023）

- **核心问题**：HM-SMR 盘容量成本有优势，但随机写和垃圾回收会造成吞吐剧烈波动。
- **核心思路**：直接在 SMR 盘上实现 chunk store 接口，采用完整日志结构设计，并通过引导式数据放置降低 GC 抖动。
- **生产事实**：论文报告已部署在阿里云 OSS 标准存储，承载数百 PB 数据。
- **主要启示**：新型介质的落地必须由存储引擎适配介质特性，不能简单套用 ext4/F2FS 或传统块存储写入模式。
- **对 HDFS/Pangu 的借鉴**：可用于归档盘、低频数据、EC 冷数据和大对象顺序写；核心是把介质 zone、GC、数据布局和恢复路径统一设计。
- **本地 PDF**：`01_直接Pangu与核心存储/SMRSTORE_A_Storage_Engine_for_Cloud_Object_Storage_on_HM_SMR_Drives.pdf`

#### 7. What’s the Story in EBS Glory: Evolutions and Lessons in Building Cloud Block Store（FAST 2024）

- **核心问题**：云块存储需要同时提升延迟、吞吐、IOPS、容量效率和可用性，且硬件、网络和用户需求持续变化。
- **核心思路**：总结阿里云 EBS 从 EBS1 的设计简洁，到 EBS2 的性能/空间效率，再到 EBS3 的网络流量放大治理的十年演进。
- **主要启示**：块存储演进通常是瓶颈迁移过程，优化必须围绕故障域、弹性、网络放大、硬件卸载和运维可解释性持续迭代。
- **对 HDFS/Pangu 的借鉴**：应把副本/EC、网络流量、重构流量、磁盘带宽、元数据和故障恢复统一纳入成本模型。
- **本地 PDF**：`01_直接Pangu与核心存储/Whats_the_Story_in_EBS_Glory_Evolutions_and_Lessons_in_Building_Cloud_Block_Store.pdf`

#### 8. Come Hell or Still Water: Alleviating Tail Latency in Cloud Block Store（NSDI 2026）

- **核心问题**：云块存储的平均延迟可能正常，但计算节点、存储代理、网络和后端分布式路径叠加后会产生严重尾延迟。
- **核心思路**：基于阿里云生产集群统计和 Storage Agent 分析，识别计算侧、网络侧和后端服务侧的尾延迟来源，并通过系统级协同治理降低长尾。
- **主要启示**：尾延迟治理不能只看 SSD；当后端加速后，瓶颈可能转移到计算节点和代理层。
- **对 HDFS/Pangu 的借鉴**：建议建立客户端、RPC、DataNode、磁盘队列、网络重传和重构任务的分位数链路追踪，避免只用 DataNode 平均指标判断健康度。
- **本地 PDF**：`01_直接Pangu与核心存储/Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf`

#### 9. “Range as a Key” is the Key! Fast and Compact Cloud Block Store Index with RASK（FAST 2026）

- **核心问题**：云块存储索引需要支持大规模地址空间、范围访问和高并发，同时控制内存占用与查询延迟。
- **核心思路**：RASK 用范围作为索引组织的基本单位，通过紧凑表示减少索引空间，并针对云块存储访问模式优化查询路径。
- **主要启示**：块索引不一定要逐块维护；当访问具有范围性、连续性和层级性时，范围索引可同时降低内存和 CPU 开销。
- **对 HDFS/Pangu 的借鉴**：可参考 EC 条带、连续 block group、冷热区间和快照区间的范围化元数据表示，减少 NameNode/DataNode 辅助索引压力。
- **本地 PDF**：`01_直接Pangu与核心存储/RASK_Fast_and_Compact_Cloud_Block_Store_Index.pdf`

#### 10. How Soon is Now? Preloading Images for Virtual Disks with ThinkAhead（FAST 2026）

- **核心问题**：虚拟盘 lazy loading 虽能缩短启动时间，但首次访问的慢 I/O 仍会造成明显尾延迟。
- **核心思路**：ThinkAhead 基于阿里云 EBS 约 16 万次镜像加载事件，使用历史轨迹和运行时条件预测预加载顺序，并处理无历史样本的冷启动情况。
- **论文结果**：摘要报告数据块命中率最高提升 7.27 倍，尾部等待时间最高降低 98.7%。
- **对 HDFS/Pangu 的借鉴**：可将访问轨迹用于冷热分层预热、EC 文件重构前预取、作业启动阶段 block 预热和跨机架缓存预取。
- **本地 PDF**：`01_直接Pangu与核心存储/ThinkAhead_Preloading_Images_for_Virtual_Disks.pdf`

### B. 阿里云存储产品与生产系统

#### 11. An In-Depth Study of Correlated Failures in Production SSD-Based Data Centers（FAST 2021）

- **核心内容**：基于阿里近百万块 SSD、11 个型号及 SMART、工单、物理位置和应用数据，分析节点/机架内相关故障及其影响因素。
- **核心启示**：副本和 EC 的可靠性不能只按独立同分布故障计算，必须把节点、机架、批次、型号和应用关联纳入故障模型。
- **对 HDFS/Pangu 的借鉴**：机架感知之外，还应考虑 SSD 型号、固件批次、盘柜、电源域和维护批次的相关性。
- **本地 PDF**：`02_阿里云存储产品与生产系统/An_In_Depth_Study_of_Correlated_Failures_in_Production_SSD_Based_Data_Centers.pdf`

#### 12. InfiniFS: An Efficient Metadata Service for Large-Scale Distributed Filesystems（FAST 2022）

- **核心内容**：针对数十亿文件、目录局部性、长路径解析和根目录热点，解耦目录访问元数据与内容元数据；使用并行路径解析和客户端乐观缓存。
- **核心启示**：元数据扩展的关键是同时处理分区、路径解析和热点，单纯增加 NameNode/Metadata Server 数量并不能解决根热点。
- **对 HDFS/Pangu 的借鉴**：适合用于 NameNode 元数据分片、目录热点缓存、路径解析并行化和租户/目录级负载均衡。
- **本地 PDF**：`02_阿里云存储产品与生产系统/InfiniFS_An_Efficient_Metadata_Service_for_Large_Scale_Distributed_Filesystems.pdf`

#### 13. Separating Data via Block Invalidation Time Inference for Write Amplification Reduction in Log-Structured Storage（FAST 2022）

- **核心内容**：SepBIT 从工作负载推断 block invalidation time，把失效时间相近的数据分组放置，减少日志结构存储 GC 搬迁活数据造成的写放大。
- **生产事实**：论文报告 SepBIT 已用于阿里云日志结构块存储管理。
- **主要启示**：数据布局可以由“未来失效时间”驱动，而不是只按写入时间或对象大小驱动。
- **对 HDFS/Pangu 的借鉴**：可用于冷热识别、EC 条带布局、重构任务调度、日志/临时数据隔离以及小文件合并策略。
- **本地 PDF**：`02_阿里云存储产品与生产系统/Separating_Data_via_Block_Invalidation_Time_Inference.pdf`

#### 14. Burstable Cloud Block Storage with Data Processing Units（OSDI 2024）

- **核心内容**：面向突发型云块存储，把部分数据处理和存储路径工作卸载到 DPU，减少主机 CPU 消耗，并在突发负载下提升弹性。
- **主要启示**：DPU 卸载的价值不仅是吞吐，还包括隔离租户噪声、稳定尾延迟和释放计算节点资源。
- **对 HDFS/Pangu 的借鉴**：可评估 DPU/SmartNIC 承担校验、加解密、压缩、EC 编解码、流控和远程盘协议处理的边界。
- **本地 PDF**：`02_阿里云存储产品与生产系统/Burstable_Cloud_Block_Storage_with_Data_Processing_Units.pdf`

#### 15. Don’t Maintain Twice, It’s Alright: Merged Metadata Management in Deduplication File System with GoGetaFS（FAST 2025）

- **核心内容**：研究去重文件系统中文件系统元数据和去重元数据重复维护的问题，通过合并元数据管理减少一致性维护和空间开销。
- **主要启示**：多层索引/元数据重复会带来写放大、更新放大和恢复复杂度，统一元数据模型可能比继续增加缓存更有效。
- **对 HDFS/Pangu 的借鉴**：可用于小文件、EC block group、快照、复制/去重索引和冷热分层元数据统一建模。
- **本地 PDF**：`02_阿里云存储产品与生产系统/GoGetaFS_Merged_Metadata_Management.pdf`

#### 16. Here, There and Everywhere: The Past, the Present and the Future of Local Storage in Cloud（FAST 2026）

- **核心内容**：总结云本地存储从本地盘、用户态 I/O、硬件卸载到与 EBS 融合的发展路径，并讨论性能、可用性和成本之间的权衡。
- **主要启示**：本地存储不是云块存储的简单低延迟版本，而是需要单独处理数据放置、故障替换、容量弹性和生命周期管理。
- **对 HDFS/Pangu 的借鉴**：可以参考“本地盘承载热数据 + 远程存储承载可靠副本/冷数据”的混合架构，但必须明确数据一致性和失效转移边界。
- **本地 PDF**：`02_阿里云存储产品与生产系统/Here_There_and_Everywhere_Local_Storage_in_Cloud.pdf`

#### 17. PolarStore: High-Performance Data Compression for Large-Scale Cloud-Native Databases（FAST 2026）

- **核心内容**：为云原生数据库构建共享压缩存储，采用 PolarCSD 硬件压缩与软件轻量压缩的双层机制，并针对数据库关键 I/O 路径做优化。
- **主要启示**：硬件压缩提供性能，软件压缩提供灵活性；两者组合比单纯软件压缩或固定硬件压缩更适合多工作负载云数据库。
- **对 HDFS/Pangu 的借鉴**：可参考按数据温度、格式、访问路径和 CPU 预算选择压缩层级，避免将压缩成本平均施加到所有数据。
- **本地 PDF**：`02_阿里云存储产品与生产系统/PolarStore_High_Performance_Data_Compression.pdf`

#### 18. ParaSync: Exploiting Fine-Grained Parallelism for Efficient File Synchronization（FAST 2026）

- **核心内容**：针对 CDC 文件同步中分块、校验和、匹配、重构之间的串行依赖，使用多线程分块、流式匹配和细粒度流水线并行提升同步效率。
- **主要启示**：文件同步的瓶颈不一定是网络，客户端分块与校验、服务端匹配和增量重构也可能造成串行等待。
- **对 HDFS/Pangu 的借鉴**：可用于 DistCp 增量复制、跨集群迁移、快照同步和 EC 文件修复中的流水线并行化。
- **本地 PDF**：`02_阿里云存储产品与生产系统/ParaSync_Exploiting_Fine_Grained_Parallelism.pdf`

#### 19. SkySync: Accelerating File Synchronization with Collaborative Delta Generation（FAST 2026）

- **核心内容**：利用存储层已有的校验和、摘要等元数据，协同生成同步增量，减少重复分块、校验和计算和 chunk 搜索。
- **主要启示**：数据迁移系统应复用存储系统已经维护的完整性元数据，而不是在同步工具中重新扫描全部数据。
- **对 HDFS/Pangu 的借鉴**：可结合 block checksum、文件指纹、快照差异和对象版本信息，降低跨集群复制的 CPU 与磁盘扫描成本。
- **本地 PDF**：`02_阿里云存储产品与生产系统/SkySync_Accelerating_File_Synchronization.pdf`

### C. 外围生态与运维可靠性

#### 20. NVMe SSD Failures in the Field: the Fail-Stop and the Fail-Slow（ATC 2022）

- **核心内容**：基于阿里部署的超过百万块 NVMe SSD，分析 fail-stop 和 fail-slow，指出超低延迟设备更容易受到慢故障影响，并存在复杂相关故障。
- **主要启示**：设备“在线”不等于设备健康；慢盘会以性能退化而非硬件掉线的形式危害存储系统。
- **对 HDFS/Pangu 的借鉴**：应把设备延迟、队列、吞吐和错误率联合纳入 DataNode 隔离与副本/EC 调度，而不是只看存活状态。
- **本地 PDF**：`03_外围生态与运维可靠性/NVMe_SSD_Failures_in_the_Field.pdf`

#### 21. On the Feasibility of Parser-based Log Compression in Large-Scale Cloud Systems（FAST 2021）

- **核心内容**：阿里云生产日志显示，论文中常见的 parser-based 压缩假设在大规模真实日志上并不总成立。LogReducer 引入时间戳差分、数值相关性识别和弹性编码，改善数值字段压缩。
- **主要启示**：存储成本优化应基于真实生产日志分布，尤其要关注数字字段、时间字段和高基数字段，而不是只套用文本压缩器。
- **对 HDFS/Pangu 的借鉴**：适合用于 DataNode/NameNode/任务审计日志归档、冷热日志分层和日志字段级压缩。
- **本地 PDF**：`03_外围生态与运维可靠性/Parser_based_Log_Compression_in_Large_Scale_Cloud_Systems.pdf`

### D. ACM 论文：保留元数据，PDF 待机构访问

#### 22. From Luna to Solar: the Evolutions of the Compute-to-Storage Networks in Alibaba Cloud（SIGCOMM 2022）

- **核心内容**：总结阿里云计算到存储网络从 Luna 到 Solar 的演进，重点关注带宽、拓扑、协议和计算/存储协同。
- **与 Pangu 的关系**：属于 Pangu/RDMA/云存储数据通路的网络基础设施背景材料。
- **官方入口**：<https://doi.org/10.1145/3544216.3544238>
- **本地状态**：ACM PDF 需机构访问，未绕过付费墙。

#### 23. ArkDB: A Key-Value Engine for Scalable Cloud Storage Services（SIGMOD 2021）

- **核心内容**：面向可扩展云存储服务的键值引擎，关注大规模数据组织、并发访问、故障恢复和云服务场景下的性能/成本平衡。
- **与 Pangu 的关系**：属于构建在云存储基础设施之上的上层存储服务，可作为 Pangu/HDFS 上层 KV 服务设计的参考。
- **官方入口**：<https://doi.org/10.1145/3448016.3457553>
- **本地状态**：ACM PDF 需机构访问，未绕过付费墙。

---

## 三、最值得优先精读的 10 篇

1. **More Than Capacity**：理解 Pangu 的整体演进路线。
2. **When Cloud Storage Meets RDMA**：理解高性能网络落地的完整工程约束。
3. **What’s the Story in EBS Glory**：理解云块存储从设计到生产的长期演进。
4. **Fisc**：理解云原生文件系统的服务化与多租户方向。
5. **SMRSTORE**：理解新型介质适配和低成本对象存储。
6. **SepBIT**：理解工作负载感知的数据布局与写放大治理。
7. **InfiniFS**：理解大规模文件系统元数据扩展。
8. **Perseus + NVMe SSD Failures**：理解 fail-slow 检测和设备隔离。
9. **Come Hell or Still Water**：理解云块存储尾延迟治理。
10. **ThinkAhead + ParaSync/SkySync**：理解预热、增量同步和数据迁移优化。

## 四、对 HDFS/Pangu 优化的统一启示

1. **从容量指标转向端到端每字节成本**：拆解客户端、RPC、网络、DataNode、磁盘、重构和恢复路径上的流量/拷贝/CPU 放大。
2. **让布局感知未来生命周期**：依据失效时间、冷热度、访问范围和重构概率组织 block，而不是只按写入时间布局。
3. **把慢盘当成一等故障类型**：将 fail-slow 纳入 DataNode 下线、副本选择、EC helper 选择和重构限速。
4. **元数据要同时解决分区、路径和热点**：NameNode 扩容不能只做静态分片，还要有路径并行解析和客户端/边缘缓存。
5. **高性能网络必须有完整降级路径**：RDMA、用户态 I/O 和 DPU 卸载都应保留 TCP/内核路径、隔离策略和可观测性。
6. **冷热分层要适配介质，而不是适配文件系统名义**：SMR、NVMe、SSD、HDD、远程块存储应有不同的数据布局、GC 和恢复策略。
7. **同步和迁移应复用已有元数据**：利用 checksum、快照差异、版本信息和 block 指纹，避免重复扫描和重复计算。
8. **硬件卸载要看全链路收益**：压缩、校验、EC、加密和过滤下沉前，先确认瓶颈是否已转移到网络、代理或 CPU。

## 五、目录说明

- `01_直接Pangu与核心存储/`：Pangu、EBS、Fisc、OSS 以及直接核心路径论文。
- `02_阿里云存储产品与生产系统/`：阿里云文件系统、云存储产品、同步、压缩、元数据和生产系统论文。
- `03_外围生态与运维可靠性/`：SSD/NVMe 可靠性、慢故障、日志压缩等外围论文。
- `论文清单.tsv`：机器可读清单，包含会议、年份、官方 PDF、演讲页、本地路径、大小和 SHA-256。
- `论文清单.json`：JSON 版本清单。

> 论文分类是研究整理口径，不等价于论文作者对“Pangu”产品边界的官方定义；论文明确写明的生产部署、数据规模和实验结论，均应以对应 PDF 正文为准。
