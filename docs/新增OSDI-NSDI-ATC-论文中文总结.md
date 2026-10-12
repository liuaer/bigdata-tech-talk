# USENIX 存储相关论文中文逐篇总结（2021–2026）

> 本文覆盖 USENIX OSDI、NSDI、USENIX ATC 2021–2026 新增下载的 88 篇存储相关论文。每篇总结基于本地 PDF 摘要提取并改写为中文，包含研究问题、核心方案、公开结果和可借鉴方向。FAST 2021–2026 的 186 篇中文逐篇总结见同目录的 [FAST 论文内容总结](../USENIX-FAST-2021-2026/论文内容总结.md)。

## 总体观察

- **存储与网络协同**：RDMA、NVMe-oF、DPU、SmartNIC 和 ToR 热点逐渐成为存储系统设计的一部分。
- **可靠性从 fail-stop 扩展到 fail-slow**：系统必须识别设备变慢、尾延迟和相关故障，并将风险映射到调度动作。
- **EC 优化从带宽最小化扩展到放置、恢复负载和尾延迟联合优化**。
- **元数据和缓存成为大规模系统的主要瓶颈**：路径解析、目录热点、缓存一致性和 CXL/远程内存访问需要共同设计。

## ATC22

### 001. Building a High-performance Fine-grained Deduplication Framework for Backup Storage with High Deduplication Ratio

**页数**：18　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Building_a_High_performance_Fine_grained_Deduplication_Framework_for_Backup_Storage_with_High_Deduplication_Ratio.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-zou.pdf)

**中文总结**：针对细粒度去重和 delta 压缩导致备份/恢复局部性差、I/O 放大的问题，MeGA 通过面向备份流程的 delta 选择、友好的数据布局和 Always-Forward-Reference 恢复遍历，在保持高去重率的同时提升备份与恢复性能。摘要报告相对传统贪心方案，备份最高加速 4.47–34.45 倍，恢复最高加速 30–105 倍。

### 002. CacheSack: Admission Optimization for Google Datacenter Flash Caches

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_CacheSack_Admission_Optimization_for_Google_Datacenter_Flash_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-yang-tzu-wei.pdf)

**中文总结**：Google 将 flash cache 流量按类别划分，估计不同准入策略对磁盘读、缓存占用和 flash 写入的成本，并用背包优化自动选择策略，替代人工配置 LARC。生产实验显示总运营成本提升约 6.5%，同时减少磁盘读和 flash 磨损。

### 003. FlatFS: Flatten Hierarchical File System Namespace on Non-volatile Memories

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_FlatFS_Flatten_Hierarchical_File_System_Namespace_on_Non_volatile_Memories.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-cai.pdf)

**中文总结**：针对 NVM 上目录树路径遍历成本高的问题，FlatFS 用扁平命名空间承载兼容的层次视图，并结合协同路径遍历、范围优化的 NVM 树和压缩索引布局，降低元数据访问开销。适合启发 NameNode 目录热点和路径解析优化。

### 004. NVMe SSD Failures in the Field: the Fail-Stop and the Fail-Slow

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_NVMe_SSD_Failures_in_the_Field_the_Fail_Stop_and_the_Fail_Slow.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-lu.pdf)

**中文总结**：基于阿里超过一百万块 NVMe SSD 的生产日志，论文发现 NVMe 对早期故障更有韧性，但更容易出现复杂相关故障和 fail-slow。核心启示是存储运维不能只有“活/死”两态，需要识别性能退化设备。

### 005. Pacman: An Efficient Compaction Approach for Log-Structured Key-Value Store on Persistent Memory

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Pacman_An_Efficient_Compaction_Approach_for_Log_Structured_Key_Value_Store_on_Persistent_Memory.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-wang-jing.pdf)

**中文总结**：针对持久内存 LSM 存储高利用率下 compaction 变慢的问题，Pacman 将引用查找卸载到服务线程，利用 tagged pointer 和 DRAM 中的 compaction 信息减少 PM 访问，并优化 compaction 调度。重点是让 GC 过程感知介质特性，而不是沿用磁盘假设。

### 006. Secure and Lightweight Deduplicated Storage via Shielded Deduplication-Before-Encryption

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Secure_and_Lightweight_Deduplicated_Storage_via_Shielded_Deduplication_Before_Encryption.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-yang-zuoru.pdf)

**中文总结**：论文研究先去重后加密的安全存储范式，试图同时保留去重收益、数据机密性和较低开销。核心是将去重相关操作置于受保护环境中，减少传统“加密后去重”在性能、空间和安全上的矛盾。

### 007. Vigil-KV: Hardware-Software Co-Design to Integrate Strong Latency Determinism into Log-Structured Merge Key-Value Stores

**页数**：18　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Vigil_KV_Hardware_Software_Co_Design_to_Integrate_Strong_Latency_Determinism_into_Log_Structured_Merge_Key_Value_Stores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-kwon.pdf)

**中文总结**：Vigil-KV 面向 LSM KV 存储的长尾延迟，利用 SSD 的可预测延迟模式接口和软件侧调度隐藏设备内部写入、GC 等不确定窗口，从硬件和软件协同角度提供更确定的 Get 延迟。可借鉴到 HDFS 时，应区分前台读写和后台重构 I/O。

## ATC24

### 008. Cost-Efficient Large Language Model Serving for Multi-turn Conversations with CachedAttention

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Cost_Efficient_Large_Language_Model_Serving_for_Multi_turn_Conversations_with_CachedAttention.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-gao-bin-cost.pdf)

**中文总结**：CachedAttention 针对多轮对话中历史 KV 重复计算和缓存命中不足的问题，以缓存感知的注意力计算、请求调度和存储管理降低推理成本。其主要启示是将对话历史作为可复用存储对象，并同时考虑容量、带宽和延迟。

### 009. Exploit both SMART Attributes and NAND Flash Wear Characteristics to Effectively Forecast SSD-based Storage Failures in Clusters

**页数**：18　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Exploit_both_SMART_Attributes_and_NAND_Flash_Wear_Characteristics_to_Effectively_Forecast_SSD_based_Storage_Failures_in_Clusters.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-gu-yunfei.pdf)

**中文总结**：论文将 SMART 属性与 NAND flash 磨损特征结合，构建在线学习的 SSD 故障预测模型，弥补仅依赖主机日志无法解释设备根因的问题。摘要报告 F1-score 提升 51.2%、TPR 提升 40.1%，说明设备内部寿命信号可补强 DataNode 慢盘治理。

### 010. FastCommit: resource-efficient, performant and cost-effective file system journaling

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_FastCommit_resource_efficient_performant_and_cost_effective_file_system_journaling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-shirwadkar.pdf)

**中文总结**：FastCommit 面向文件系统 journaling 的同步开销，重新组织提交路径和日志持久化，在保证崩溃一致性的同时减少资源消耗与提交延迟。对 HDFS 的启示是区分数据落盘、元数据提交和上层完成确认，避免将所有等待归因于磁盘写入。

### 011. MSFRD: Mutation Similarity based SSD Failure Rating and Diagnosis for Complex and Volatile Production Environments

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_MSFRD_Mutation_Similarity_based_SSD_Failure_Rating_and_Diagnosis_for_Complex_and_Volatile_Production_Environments.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-zhang-yuqi.pdf)

**中文总结**：MSFRD 从 SSD telemetry 中检测状态突变，并与历史健康盘/故障盘突变模式比较，实现故障预测和严重度分级；严重故障立即处置，轻微异常持续追踪。摘要报告 precision 提高 23.8%、recall 提高 38.9%。

### 012. Monarch: A Fuzzing Framework for Distributed File Systems

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Monarch_A_Fuzzing_Framework_for_Distributed_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-lyu.pdf)

**中文总结**：Monarch 面向 DFS 的多节点 fuzzing，同时变异系统调用和分布式故障，统一收集跨节点执行状态，并提供 DFS 语义检查器。它在多个 DFS 中发现历史缺陷，适合启发 HDFS 的 NameNode failover、DataNode 重启、网络分区、EC 缺块和慢 I/O 组合测试。

### 013. RL-Watchdog: A Fast and Predictable SSD Liveness Watchdog on Storage Systems

**页数**：19　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_RL_Watchdog_A_Fast_and_Predictable_SSD_Liveness_Watchdog_on_Storage_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-ha.pdf)

**中文总结**：RL-Watchdog 通过轻量主动 liveness 探测、基于强化学习的超时预测和快速故障通知，及时判断 SSD 控制器、电源和温度类故障。其重点不是被动等待 I/O 超时，而是主动缩短故障发现与数据保护窗口。

### 014. ScalaAFA: Constructing User-Space All-Flash Array Engine with Holistic Designs

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ScalaAFA_Constructing_User_Space_All_Flash_Array_Engine_with_Holistic_Designs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-yi-shushu.pdf)

**中文总结**：ScalaAFA 构建用户态全闪存阵列引擎，从数据路径、队列、调度、缓存和设备并行度整体优化 NVMe 阵列。可借鉴到 DataNode 多卷场景：不要只调单盘参数，还要联合考虑卷选择、队列和后台任务干扰。

### 015. ScalaCache: Scalable User-Space Page Cache Management with Software-Hardware Coordination

**页数**：19　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ScalaCache_Scalable_User_Space_Page_Cache_Management_with_Software_Hardware_Coordination.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-peng.pdf)

**中文总结**：ScalaCache 通过用户态页缓存与硬件/设备能力协同，减少传统内核页缓存的管理和复制开销，并提高多核扩展性。对 HDFS 的相关启示是评估 DataNode 本地缓存、短路读和应用级缓存之间的重复管理。

### 016. Scalable Billion-point Approximate Nearest Neighbor Search Using SmartSSDs

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Scalable_Billion_point_Approximate_Nearest_Neighbor_Search_Using_SmartSSDs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-tian.pdf)

**中文总结**：论文将十亿级向量检索的索引和计算部分卸载到 SmartSSD，减少主机 CPU、内存和数据搬运压力。其存储系统启示是：当索引计算与数据访问紧耦合时，可考虑把部分过滤/索引操作推向存储侧。

### 017. SimEnc: A High-Performance Similarity-Preserving Encryption Approach for Deduplication of Encrypted Docker Images

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_SimEnc_A_High_Performance_Similarity_Preserving_Encryption_Approach_for_Deduplication_of_Encrypted_Docker_Images.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-sun.pdf)

**中文总结**：SimEnc 面向加密 Docker 镜像去重，在不暴露明文的前提下保持相似性信息，从而支持相似块识别和数据缩减。适合启发 HDFS 备份、跨集群迁移和加密数据的去重边界设计。

### 018. StreamCache: Revisiting Page Cache for File Scanning on Fast Storage Devices

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_StreamCache_Revisiting_Page_Cache_for_File_Scanning_on_Fast_Storage_Devices.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-li-zhiyue.pdf)

**中文总结**：StreamCache 针对顺序扫描在高速存储上污染页缓存、挤压随机访问的问题，重新设计扫描数据的缓存准入和回收策略。核心是区分扫描型 I/O 与需要复用的热数据，减少缓存污染。

### 019. ZMS: Zone Abstraction for Mobile Flash Storage

**页数**：18　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ZMS_Zone_Abstraction_for_Mobile_Flash_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-hwang.pdf)

**中文总结**：ZMS 为移动 flash 提供分区抽象，隐藏底层顺序写、GC 和 zone 管理复杂性，并协调文件系统与设备特性。对 HDFS 的直接关联较弱，但可借鉴“将设备约束显式暴露给上层调度”的思路。

## ATC25

### 020. HotRAP: Hot Record Retention and Promotion for LSM-trees with Tiered Storage

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_HotRAP_Hot_Record_Retention_and_Promotion_for_LSM_trees_with_Tiered_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-qiu.pdf)

**中文总结**：HotRAP 面向分层 LSM 存储中的热点记录，改进热点保留和冷热 promotion，减少热数据被 compaction 或分层迁移反复搬运。可类比 HDFS 的热副本、冷 EC 生命周期防抖。

### 021. HyCache: Hybrid Caching for Accelerating DNN Input Preprocessing Pipelines

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_HyCache_Hybrid_Caching_for_Accelerating_DNN_Input_Preprocessing_Pipelines.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-jha.pdf)

**中文总结**：HyCache 针对 DNN 数据预处理阶段的缓存失配，将不同处理阶段的数据和缓存层次联合管理，减少解码、增强和读取等待。对 AI 训练存储的启示是缓存策略应理解工作流，而非只按文件访问频率决策。

### 022. KVCache Cache in the Wild: Characterizing and Optimizing KVCache Cache at a Large Cloud Provider

**页数**：19　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_KVCache_Cache_in_the_Wild_Characterizing_and_Optimizing_KVCache_Cache_at_a_Large_Cloud_Provider.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-wang-jiahao.pdf)

**中文总结**：论文基于大型云厂商真实 KVCache 工作负载，分析其命中、容量、生命周期和访问模式，并提出面向生产的缓存优化。它强调 KVCache 既有大容量又有高时效性，需要联合调度计算、内存、SSD 和网络。

### 023. Mitigating Resource Usage Dependency in Sorting-based KV Stores on Hybrid Storage Devices via Operation Decoupling

**页数**：18　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Mitigating_Resource_Usage_Dependency_in_Sorting_based_KV_Stores_on_Hybrid_Storage_Devices_via_Operation_Decoupling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-zhang-qingyang.pdf)

**中文总结**：论文发现排序型 KV 存储在混合介质上存在资源耦合：某一后台操作会同时争用 CPU、内存和设备带宽。通过解耦操作阶段和资源占用，降低资源相互阻塞，适合启发 HDFS EC/GC/迁移任务的资源隔离。

### 024. Para-ksm: Parallelized Memory Deduplication with Data Streaming Accelerator

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Para_ksm_Parallelized_Memory_Deduplication_with_Data_Streaming_Accelerator.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-ji.pdf)

**中文总结**：Para-ksm 使用数据流加速器并行化内存去重，减少扫描、比较和合并的 CPU 开销。对存储系统的启示是重复数据检测可借助硬件数据通路，但需要评估扫描成本与收益。

### 025. SolFS: An Operation-Log Versioning File System for Hash-free Efficient Mobile Cloud Backup

**页数**：16　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_SolFS_An_Operation_Log_Versioning_File_System_for_Hash_free_Efficient_Mobile_Cloud_Backup.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-pan.pdf)

**中文总结**：SolFS 使用操作日志记录文件版本变化，避免传统哈希索引带来的开销，为移动云备份提供增量、版本化和高效恢复路径。可借鉴 HDFS 迁移任务的增量状态记录和断点恢复。

### 026. Z-LFS: A Zoned Namespace-tailored Log-structured File System for Commodity Small-zone ZNS SSDs

**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Z_LFS_A_Zoned_Namespace_tailored_Log_structured_File_System_for_Commodity_Small_zone_ZNS_SSDs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-hwang.pdf)

**中文总结**：Z-LFS 针对小 zone ZNS SSD 的限制，重新组织日志结构文件系统的分配、GC 和写入，使其更适合 commodity ZNS。摘要报告相对 F2FS 和已有 ZNS 接口最高获得 33.44 倍和 3.5 倍性能提升。

## NSDI21

### 027. BMC: Accelerating Memcached using Safe In-kernel Caching and Pre-stack Processing

**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_BMC_Accelerating_Memcached_using_Safe_In_kernel_Caching_and_Pre_stack_Processing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-ghigoff.pdf)

**中文总结**：BMC 将 Memcached 请求在内核网络路径早期用 eBPF 缓存处理，避免完整 socket/network stack，同时保持安全性和应用兼容。目标小对象负载下，吞吐最高比 vanilla Memcached 提升 18 倍。

### 028. Segcache: a memory-efficient and scalable in-memory key-value cache for small objects

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_Segcache_a_memory_efficient_and_scalable_in_memory_key_value_cache_for_small_objects.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-yang.pdf)

**中文总结**：Segcache 按创建/过期时间将小对象放入固定 segment，通过共享 segment 元数据和批量过期减少内存与锁开销。生产轨迹中内存节省 22%–60%，单线程吞吐最高比 Memcached 提升 40%，24 线程接近 8 倍扩展。

### 029. When Cloud Storage Meets RDMA

**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_When_Cloud_Storage_Meets_RDMA.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-gao.pdf)

**中文总结**：论文总结阿里 Pangu 将 RDMA 引入前后端存储网络的生产实践，在满足可用性、SLA 和成本约束下缓解网络瓶颈。核心经验包括无损网络、故障切换、异构硬件兼容和长期运维，而不是简单替换 TCP。

## NSDI22

### 030. C2DN: How to Harness Erasure Codes at the Edge for Efficient Content Delivery

**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2022/NSDI22_C2DN_How_to_Harness_Erasure_Codes_at_the_Edge_for_Efficient_Content_Delivery.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi22-paper-yang_juncheng.pdf)

**中文总结**：C2DN 将纠删码引入 CDN，用 parity chunk 同时提高可用性、降低缓存 miss spike 和平衡写负载。相对副本方案，byte miss ratio 降低 11%，并消除由服务器不可用引起的 miss 峰值。

### 031. Scaling Open vSwitch with a Computational Cache

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2022/NSDI22_Scaling_Open_vSwitch_with_a_Computational_Cache.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi22-paper-rashelbach.pdf)

**中文总结**：论文用可计算缓存加速 OVS 的 OpenFlow 规则匹配，解决大规模规则更新慢和数据路径扩展问题。NuevoMatch 可作为额外缓存或直接替代部分分类路径，说明网络/存储控制面也可通过专用索引缓存扩展。

## NSDI24

### 032. LoLKV: The Logless, Linearizable, RDMA-based Key-Value Storage System

**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_LoLKV_The_Logless_Linearizable_RDMA_based_Key_Value_Storage_System.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-alquraan.pdf)

**中文总结**：LoLKV 放弃传统日志，采用无锁更新、主动 leader 选举与 consolidation，并让 follower 保持被动以降低 CPU。相对低延迟 KV 基线，吞吐提高 1.7–10 倍，尾延迟降低 20%–92%。

### 033. MuCache: A General Framework for Caching in Microservice Graphs

**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_MuCache_A_General_Framework_for_Caching_in_Microservice_Graphs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-zhang-haoran.pdf)

**中文总结**：MuCache 在微服务调用图中加入非阻塞缓存一致性与失效协议，使服务在状态未变化时跳过下游调用，同时证明缓存执行结果不会超出原始应用可观察语义。中位延迟最高降低 2.5 倍，吞吐最高提高 60%。

### 034. SIEVE is Simpler than LRU: an Efficient Turn-Key Eviction Algorithm for Web Caches

**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_SIEVE_is_Simpler_than_LRU_an_Efficient_Turn_Key_Eviction_Algorithm_for_Web_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-zhang-yazhuo.pdf)

**中文总结**：SIEVE 提供比 LRU 更简单的缓存淘汰算法，减少锁和实现复杂度；已在多个生产缓存库中实现。基于 1559 条轨迹，miss ratio 最高比 ARC 低 63.2%，16 线程吞吐约为优化 LRU 的 2 倍。

## NSDI25

### 035. Achieving Wire-Latency Storage Systems by Exploiting Hardware ACKs

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Achieving_Wire_Latency_Storage_Systems_by_Exploiting_Hardware_ACKs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-wang-qing.pdf)

**中文总结**：Juneberry 利用网卡硬件 ACK 作为请求提交信号，让存储请求用一次往返完成提交、绕过服务端 CPU，再异步执行服务逻辑，并以持久内存提供 durability。核心是 Ordered Queue，在极低延迟和线性一致性之间取得平衡。

### 036. Building an Elastic Block Storage over EBOFs Using Shadow Views

**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Building_an_Elastic_Block_Storage_over_EBOFs_Using_Shadow_Views.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-jiang.pdf)

**中文总结**：论文针对 EBOF 内部 I/O 流程不透明、缺乏资源调度和流量编排的问题，引入 shadow views 采集细粒度遥测，并据此进行资源分配、I/O 调度和干扰控制。适合参考云块存储的可观测性和弹性资源管理。

### 037. Learnings from Deploying Network QoS Alignment to Application Priorities for Storage Services

**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Learnings_from_Deploying_Network_QoS_Alignment_to_Application_Priorities_for_Storage_Services.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-buckley.pdf)

**中文总结**：论文总结生产环境中按 RPC/应用优先级映射网络 QoS 的经验，指出降低某个 QoS 等级不一定更慢，因为高优先级队列本身可能过载。对 HDFS 的启示是把前台 I/O、IBR、EC、迁移等流量分类后实测，不要盲目全部设置最高优先级。

### 038. ONCache: A Cache-Based Low-Overhead Container Overlay Network

**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_ONCache_A_Cache_Based_Low_Overhead_Container_Overlay_Network.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-lin-shengkai.pdf)

**中文总结**：ONCache 用缓存减少容器 overlay 网络中的重复路径处理和封装开销，面向低成本、低延迟的容器网络访问。与 HDFS 的直接关联有限，但可启发容器化 DataNode/客户端的数据路径缓存。

### 039. Preventing Network Bottlenecks: Accelerating Datacenter Services with Hotspot-Aware Placement for Compute and Storage

**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Preventing_Network_Bottlenecks_Accelerating_Datacenter_Services_with_Hotspot_Aware_Placement_for_Compute_and_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-bazzaz.pdf)

**中文总结**：论文发现 ToR 热点可持续数小时，并使分布式应用延迟超过低负载时的 2 倍；将网络可用带宽纳入计算和文件系统数据放置后，热 ToR 数量降低 90%，文件系统 P95 延迟降低超过 50%。

### 040. Pushing the Limits of In-Network Caching for Key-Value Stores

**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Pushing_the_Limits_of_In_Network_Caching_for_Key_Value_Stores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-kim.pdf)

**中文总结**：论文研究将 KV 缓存和请求处理推入网络设备/交换路径，以减少主机往返和 CPU 开销。主要启示是把频繁、简单且可安全缓存的存储操作前移，但要严格处理一致性和故障回退。

### 041. Understanding and Profiling NVMe-over-TCP Using ntprof

**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Understanding_and_Profiling_NVMe_over_TCP_Using_ntprof.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-kang.pdf)

**中文总结**：ntprof 对 NVMe-over-TCP 的协议、网络和设备路径进行端到端剖析，定位连接、队列、网络传输和设备处理的延迟组成。可用于分离式 HDFS/远程盘场景的 I/O 归因。

## NSDI26

### 042. Bridging Storage and Execution: A Semantic Virtual Bus for On-Demand Application Streaming

**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Bridging_Storage_and_Execution_A_Semantic_Virtual_Bus_for_On_Demand_Application_Streaming.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-lu-jun.pdf)

**中文总结**：论文把存储数据与应用执行连接起来，构建语义化虚拟总线，使应用组件按需流式加载并减少传统下载、安装和启动开销。对存储系统的启示是数据布局应理解应用执行语义，而不只提供字节读取。

### 043. CacheCatalyst: Enhancing Web Caching for the Latency-Constrained Internet

**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_CacheCatalyst_Enhancing_Web_Caching_for_the_Latency_Constrained_Internet.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-hosseini.pdf)

**中文总结**：CacheCatalyst 面向延迟约束网络中的缓存调度，结合访问模式和延迟目标优化缓存准入/淘汰。对 HDFS 直接关联较弱，可参考其以尾延迟而非平均命中率作为缓存目标。

### 044. Co-Designing Traffic Control with NVMe-oF for Disaggregated Storage: A Comparative Study of Switched and Switchless SAN Architectures

**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Co_Designing_Traffic_Control_with_NVMe_oF_for_Disaggregated_Storage_A_Comparative_Study_of_Switched_and_Switchless_SAN_Architectures.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-wang-chendong.pdf)

**中文总结**：论文比较交换式和无交换式 NVMe-oF SAN，围绕 I/O 流量特征设计负载感知路径和流控。结果表明无交换式方案可通过多路径降低干扰、避免 ToR 单点，并在异构负载下扩展；适合参考 HDFS 远程存储的网络拓扑规划。

### 045. Come Hell or Still Water: Alleviating Tail Latency in Cloud Block Store

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-hu-chaolei.pdf)

**中文总结**：论文面向云块存储尾延迟，研究设备、网络和多租户干扰共同造成的极端慢请求，并通过调度/隔离/请求导流降低长尾。对 HDFS 的启示是 EC 和复制调度应关注 P99/P99.9，而不只看平均带宽。

### 046. Diagnosing and Repairing Distributed Routing Configurations Using Selective Symbolic Simulation

**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Diagnosing_and_Repairing_Distributed_Routing_Configurations_Using_Selective_Symbolic_Simulation.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-yang.pdf)

**中文总结**：论文用选择性符号模拟诊断和修复分布式路由配置错误。它不是直接存储论文，但可借鉴到 HDFS 网络拓扑、机架配置和存储流量路径的自动检查。

### 047. DroidSpeak: KV Cache Sharing Across Fine-tuned Model Variants

**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_DroidSpeak_KV_Cache_Sharing_Across_Fine_tuned_Model_Variants.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf)

**中文总结**：DroidSpeak 让多个微调模型变体共享 KV Cache，减少重复存储和计算，并处理模型版本/缓存兼容问题。其通用启示是共享中间状态必须显式管理版本、生命周期和一致性。

### 048. FalconFS: Distributed File System for Large-Scale Deep Learning Pipeline

**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_FalconFS_Distributed_File_System_for_Large_Scale_Deep_Learning_Pipeline.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-xu.pdf)

**中文总结**：FalconFS 采用无状态客户端，把路径解析、元数据索引和缓存逻辑放到服务端，并通过并发请求合并和 lazy namespace replication 提升深度学习小文件 I/O。相对 CephFS/Lustre，论文报告小文件吞吐最高 5.72 倍、训练吞吐最高 12.81 倍，且已在 1 万 NPU 生产环境运行。

### 049. PolicyCache: Intra-flow Learning in Congestion Control

**页数**：22　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_PolicyCache_Intra_flow_Learning_in_Congestion_Control.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-tian.pdf)

**中文总结**：PolicyCache 使用流内学习改进拥塞控制策略，使网络发送速率更快适应流量和路径状态变化。对存储系统的启示是 QoS/流控策略可利用短期反馈动态调整，但必须保证稳定性和可解释性。

### 050. Queue-Mem: Energy-Efficient Hardware Storage for Advanced Network Function Acceleration

**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Queue_Mem_Energy_Efficient_Hardware_Storage_for_Advanced_Network_Function_Acceleration.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-scazzariello.pdf)

**中文总结**：Queue-Mem 使用硬件队列/存储结构支持网络功能加速，在吞吐、能耗和片上资源之间优化。与 HDFS 直接关联有限，可作为未来存储网络设备协同研究的底层参考。

### 051. SmartNIC-Enabled Live Migration for Storage-Optimized VMs with PYROCUMULUS

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_SmartNIC_Enabled_Live_Migration_for_Storage_Optimized_VMs_with_PYROCUMULUS.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-zhao-jiechen.pdf)

**中文总结**：PYROCUMULUS 通过 SmartNIC 卸载存储优化型虚拟机迁移中的数据搬运和状态处理，减少主机 CPU 和迁移停顿。对 HDFS 的启示是将数据迁移控制、校验和网络复制部分卸载到专用设备。

### 052. UpFuzz: Detecting Data Format Incompatibility Bugs during Distributed Storage System Upgrade

**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_UpFuzz_Detecting_Data_Format_Incompatibility_Bugs_during_Distributed_Storage_System_Upgrade.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-han.pdf)

**中文总结**：UpFuzz 分析跨版本传递持久化状态，优先生成可能触发数据格式不兼容的升级测试；在 Cassandra、HBase 和 HDFS 中发现 15 个此前未知故障，8 个获确认。适合建立 HDFS FSImage、EditLog、DataStorage、EC 元数据和滚动升级兼容测试。

### 053. XLL: Cross-Layer Logging for Data Deduplication in Consensus-Based Storage

**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_XLL_Cross_Layer_Logging_for_Data_Deduplication_in_Consensus_Based_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-shawger.pdf)

**中文总结**：XLL 将共识层、日志层和去重层的状态关联起来，减少重复日志和数据冗余，同时保留恢复与一致性证据。对 HDFS 的启示是跨层记录 block、checksum、复制确认和迁移状态，便于故障追溯。

### 054. ZipLLM: Efficient LLM Storage via Model-Aware Synergistic Data Deduplication and Compression

**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_ZipLLM_Efficient_LLM_Storage_via_Model_Aware_Synergistic_Data_Deduplication_and_Compression.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-wang-zirui.pdf)

**中文总结**：ZipLLM 利用 LLM 模型结构和参数/检查点相似性协同去重与压缩，减少模型存储和传输成本。对 HDFS/AI 存储的启示是通用 chunk 去重之外，可以利用应用对象结构进行更高层数据缩减。

## OSDI21

### 055. Addra: Metadata-private voice communication over fully untrusted infrastructure

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Addra_Metadata_private_voice_communication_over_fully_untrusted_infrastructure.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-ahmad.pdf)

**中文总结**：Addra 研究不可信基础设施下的元数据隐私通信，隐藏通信关系和访问元数据。对 HDFS 直接关联较弱，但提醒大规模存储系统的路径、访问模式和租户关系也可能是需要保护的元数据。

### 056. Modernizing File System through In-Storage Indexing

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Modernizing_File_System_through_In_Storage_Indexing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-koo.pdf)

**中文总结**：论文将文件系统索引部分下沉到存储设备，减少主机索引维护和数据路径开销。核心是利用设备端计算/索引能力加速文件访问，但需要解决一致性、故障恢复和设备能力差异。

### 057. Optimizing Storage Performance with Calibrated Interrupts

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Optimizing_Storage_Performance_with_Calibrated_Interrupts.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-tai.pdf)

**中文总结**：论文让应用/内核显式标识延迟敏感 I/O，再由设备校准中断合并策略，避免吞吐型 I/O 的中断优化伤害低延迟请求。摘要报告吞吐最高提升 35%、CPU 消耗最多降低 30%、延迟最高降低 37%。

### 058. Rearchitecting Linux Storage Stack for µs Latency and High Throughput

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Rearchitecting_Linux_Storage_Stack_for_s_Latency_and_High_Throughput.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-hwang.pdf)

**中文总结**：blk-switch 把 Linux 多队列存储栈类比为网络交换机，引入多出口队列、优先级处理、负载均衡和交换调度，在吞吐型与延迟敏感型应用并存时保持微秒级平均和尾延迟。可启发 DataNode 前台/后台 I/O 隔离。

### 059. ZNS+: Advanced Zoned Namespace Interface for Supporting In-Storage Zone Compaction

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_ZNS_Advanced_Zoned_Namespace_Interface_for_Supporting_In_Storage_Zone_Compaction.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-han.pdf)

**中文总结**：ZNS+ 让 SSD 参与日志文件系统的 zone compaction，并支持稀疏顺序写；配套 copyback-aware allocation 和混合 segment recycling，减少主机搬迁有效数据的成本。适合参考 DataNode 底层介质 GC 与文件系统协同。

## OSDI22

### 060. BlockFlex: Enabling Storage Harvesting with Software-Defined Flash in Modern Cloud Platforms

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_BlockFlex_Enabling_Storage_Harvesting_with_Software_Defined_Flash_in_Modern_Cloud_Platforms.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-reidys.pdf)

**中文总结**：BlockFlex 针对云平台中已分配和未分配 flash 的闲置问题，利用可编程 SSD、学习/启发式资源分配和细粒度虚拟化，把闲置存储提供给可抢占 VM，同时隔离空间、带宽与数据安全。它启发 HDFS 在多租户场景下研究可回收卷、后台迁移和 EC 重构资源的安全利用。

### 061. Groove: Flexible Metadata-Private Messaging

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_Groove_Flexible_Metadata_Private_Messaging.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-barman.pdf)

**中文总结**：Groove 关注不可信网络中的元数据隐私通信，提供灵活的消息隐藏机制。与 HDFS 直接关联有限，但可为多租户存储的访问路径、文件名和通信关系隐私提供参考。

### 062. TriCache: A User-Transparent Block Cache Enabling High-Performance Out-of-Core Processing with In-Memory Programs

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_TriCache_A_User_Transparent_Block_Cache_Enabling_High_Performance_Out_of_Core_Processing_with_In_Memory_Programs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-feng.pdf)

**中文总结**：TriCache 将用户程序、内存和块设备缓存协同，透明支持超出内存容量的数据处理，减少应用改造。可借鉴 HDFS 客户端、DataNode 本地缓存与远程块读取之间的分层缓存设计。

### 063. Verifying the DaisyNFS concurrent and crash-safe file system with sequential reasoning

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_Verifying_the_DaisyNFS_concurrent_and_crash_safe_file_system_with_sequential_reasoning.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-chajed.pdf)

**中文总结**：论文用顺序推理方法验证 DaisyNFS 的并发和崩溃安全属性，降低文件系统形式化验证的复杂度。对 HDFS 的启示是为 block report、lease、EC recovery 等状态机定义可验证不变量。

### 064. XRP: In-Kernel Storage Functions with eBPF

**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_XRP_In_Kernel_Storage_Functions_with_eBPF.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-zhong_1.pdf)

**中文总结**：XRP 允许将查询/数据处理函数通过 eBPF 放到内核存储路径附近执行，减少数据搬运和用户态往返。可启发 HDFS DataNode 上对 checksum、过滤、统计等轻量操作的安全卸载，但不能绕过一致性边界。

## OSDI24

### 065. Automatically Reasoning About How Systems Code Uses the CPU Cache

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Automatically_Reasoning_About_How_Systems_Code_Uses_the_CPU_Cache.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-iyer.pdf)

**中文总结**：论文分析系统代码的数据访问如何使用 CPU cache，并自动推理缓存行为。对存储路径的启示是识别 DataNode/NameNode 热点对象和 cache miss 瓶颈，为内存布局优化提供证据。

### 066. Burstable Cloud Block Storage with Data Processing Units

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Burstable_Cloud_Block_Storage_with_Data_Processing_Units.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-shu.pdf)

**中文总结**：BurstCBS 针对 DPU storage agent 的负载不均和租户干扰，引入队列扩展、可突发 I/O 调度和向量化 I/O 成本估计。拥塞时平均延迟最高降低 85%、基础租户吞吐最高提升 5 倍。

### 067. FairyWREN: A Sustainable Cache for Emerging Write-Read-Erase Flash Interfaces

**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_FairyWREN_A_Sustainable_Cache_for_Emerging_Write_Read_Erase_Flash_Interfaces.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-mcallister.pdf)

**中文总结**：FairyWREN 面向新型可写/读/擦 flash 接口，构建可持续缓存，重点控制写入耐久度、准入和淘汰成本。启示是缓存策略应同时优化命中率、写放大、擦写寿命和能耗。

### 068. InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_InfiniGen_Efficient_Generative_Inference_of_Large_Language_Models_with_Dynamic_KV_Cache_Management.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-lee.pdf)

**中文总结**：InfiniGen 动态管理生成式推理中的 KV Cache，根据未来访问预测预取/淘汰，降低 GPU 内存压力和 CPU/GPU 数据搬运。与 Mooncake/ByteCheckpoint 共同体现“中间状态存储化”。

### 069. Nomad: Non-Exclusive Memory Tiering via Transactional Page Migration

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Nomad_Non_Exclusive_Memory_Tiering_via_Transactional_Page_Migration.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-xiang.pdf)

**中文总结**：Nomad 通过事务式页迁移实现非互斥内存分层，让页在不同内存层之间移动时保持一致性和并发安全。对 HDFS 直接关联较弱，但可参考 DataNode cache/SSD/HDD 分层的可回滚迁移。

## OSDI25

### 070. Achieving Low-Latency Graph-Based Vector Search via Aligning Best-First Search Algorithm with SSD

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Achieving_Low_Latency_Graph_Based_Vector_Search_via_Aligning_Best_First_Search_Algorithm_with_SSD.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-guo.pdf)

**中文总结**：论文调整图向量检索的 best-first 搜索，使访问顺序匹配 SSD 特性，减少随机 I/O 和尾延迟。可借鉴存储索引算法与介质访问模式协同优化。

### 071. Fast and Synchronous Crash Consistency with Metadata Write-Once File System

**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Fast_and_Synchronous_Crash_Consistency_with_Metadata_Write_Once_File_System.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-pan.pdf)

**中文总结**：论文利用 metadata write-once 设计降低文件系统崩溃一致性路径中的同步和覆盖更新开销。对 HDFS 的启示是区分追加型日志、元数据写入和同步点，减少不必要的全局 flush。

### 072. Kamino: Efficient VM Allocation at Scale with Latency-Driven Cache-Aware Scheduling

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Kamino_Efficient_VM_Allocation_at_Scale_with_Latency_Driven_Cache_Aware_Scheduling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-domingo.pdf)

**中文总结**：Kamino 将 VM 分配与缓存/存储延迟关联，依据延迟和缓存局部性选择宿主机，降低多租户资源干扰。可类比 HDFS 任务与 DataNode/机架的联合放置。

### 073. Okapi: Decoupling Data Striping and Redundancy Grouping in Cluster File Systems

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Okapi_Decoupling_Data_Striping_and_Redundancy_Grouping_in_Cluster_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-athlur.pdf)

**中文总结**：Okapi 将数据条带化和纠删码冗余分组解耦，使条带按 I/O 性能、冗余按可靠性和空间效率独立配置，并可降低冗余切换时的数据重写。

### 074. Scalio: Scaling up DPU-based JBOF Key-value Store with NVMe-oF Target Offload

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Scalio_Scaling_up_DPU_based_JBOF_Key_value_Store_with_NVMe_oF_Target_Offload.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-sun.pdf)

**中文总结**：Scalio 将 NVMe-oF target 处理和 KV 存储功能下沉到 DPU/JBOF，减少主机 CPU 和网络路径开销。可参考分离式 HDFS 存储节点的数据路径卸载。

### 075. Skybridge: Bounded Staleness for Distributed Caches

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Skybridge_Bounded_Staleness_for_Distributed_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-lyerly.pdf)

**中文总结**：Skybridge 允许分布式缓存控制可接受的有界陈旧度，在一致性、命中率和网络更新成本之间做权衡。适合启发 HDFS 客户端元数据缓存和近根目录访问缓存。

### 076. Stripeless Data Placement for Erasure-Coded In-Memory Storage

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Stripeless_Data_Placement_for_Erasure_Coded_In_Memory_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-gao.pdf)

**中文总结**：Nos 取消固定 stripe，让节点独立复制并用 XOR 生成 parity，再通过组合设计决定主备亲和关系。其目标是减少内存存储中的 stripe 协调开销，吞吐最高为 stripe 基线的 2.60 倍。

## OSDI26

### 077. DPA-Store: An Ordered Network Data Path Key-Value Store

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_DPA_Store_An_Ordered_Network_Data_Path_Key_Value_Store.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-schimmelpfennig.pdf)

**中文总结**：DPA-Store 将 KV 存储数据路径和网络顺序处理结合，利用可编程网络/有序队列降低请求路径延迟。对 HDFS 直接关联有限，但可参考远程存储控制面和数据面分离。

### 078. DeLFS: A Decentralized Log-Structured File System for Manycores

**页数**：16　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_DeLFS_A_Decentralized_Log_Structured_File_System_for_Manycores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-ahn.pdf)

**中文总结**：DeLFS 面向多核系统构建去中心化日志结构文件系统，通过分散元数据、日志和回收工作减少全局锁与共享队列瓶颈。可启发 DataNode 本地卷多核并行和 GC 隔离。

### 079. ECHO: Efficient KV Cache Offloading with Lossless Prefetching for Serving Native Sparse Attention LLMs

**页数**：22　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_ECHO_Efficient_KV_Cache_Offloading_with_Lossless_Prefetching_for_Serving_Native_Sparse_Attention_LLMs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf)

**中文总结**：ECHO 针对稀疏注意力模型的 KV Cache offloading，利用无损预取和访问模式预测协调 GPU、CPU 与存储层，减少长上下文推理的内存和带宽瓶颈。

### 080. Espresso: Constructing Cost-Efficient CXL JBOF via Inter-SSD Computing Resource Sharing

**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Espresso_Constructing_Cost_Efficient_CXL_JBOF_via_Inter_SSD_Computing_Resource_Sharing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-yi.pdf)

**中文总结**：Espresso 在 CXL JBOF 中共享多 SSD 的计算和 I/O 资源，降低存储设备侧资源闲置和系统成本。启示是把 SSD 计算、缓存和网络资源作为池化资源调度。

### 081. Learning-Augmented Heuristics: Simple Yet Smart, Robust and Interpretable Cache Eviction

**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Learning_Augmented_Heuristics_Simple_Yet_Smart_Robust_and_Interpretable_Cache_Eviction.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-xia.pdf)

**中文总结**：LAH 用学习方法调节可解释的缓存启发式参数，而不是直接部署高开销黑盒模型，在复杂访问模式下保持稳健。适合借鉴可解释、可回退的 HDFS cache admission/eviction。

### 082. MAC: Metadata Acceleration for Sustainable Performance in Big-Data Systems with CXL DRAM

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_MAC_Metadata_Acceleration_for_Sustainable_Performance_in_Big_Data_Systems_with_CXL_DRAM.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-lee.pdf)

**中文总结**：MAC 针对大数据系统元数据规模超过 DDR 容量后放入 CXL DRAM 导致访问延迟增加的问题，设计元数据布局和访问加速机制，减少远程 CXL 元数据访问开销。对 NameNode 长期内存扩展有参考价值。

### 083. Merlin: An Efficient Adaptive Cache Eviction Algorithm via Fine-Grained Characterization

**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Merlin_An_Efficient_Adaptive_Cache_Eviction_Algorithm_via_Fine_Grained_Characterization.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-li-liujia.pdf)

**中文总结**：Merlin 发现现有自适应缓存策略只适应少数访问模式，算法切换还可能互相干扰；它通过更细粒度的访问特征选择淘汰策略，提升跨负载稳健性。

### 084. No Buffer, No Bottleneck: Efficient Zero-Copy KV Cache Offloading for Long-Context LLMs

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_No_Buffer_No_Bottleneck_Efficient_Zero_Copy_KV_Cache_Offloading_for_Long_Context_LLMs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-luo.pdf)

**中文总结**：DirectKV 通过零拷贝方式将长上下文 KV Cache 在 CPU/GPU 异构平台间卸载，避免额外 GPU 缓冲和重复 CPU-GPU 传输，从而提高有效容量和带宽利用率。

### 085. OBASE: Object-Based Address-Space Engineering to Improve Memory Tiering

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_OBASE_Object_Based_Address_Space_Engineering_to_Improve_Memory_Tiering.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-banakar.pdf)

**中文总结**：OBASE 发现热冷对象混杂在同一页会导致大量冷数据被迫留在昂贵 DRAM；它通过地址空间重排把热对象聚合到热页、冷对象聚合到冷页。Google 工作负载分析显示 active page 中最多 97% 字节可能是冷数据。

### 086. Oxbow: A Coordinated Architecture for Multi-Component File Systems

**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Oxbow_A_Coordinated_Architecture_for_Multi_Component_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-kim-jongyul.pdf)

**中文总结**：Oxbow 协调用户态文件系统、内核文件系统和设备内文件系统，试图同时获得低延迟、内核服务/隔离、设备卸载和统一管理能力。对 HDFS 的启示是不要把 kernel bypass、DPU 和传统文件系统视为互斥方案。

### 087. Timelock Drive: Isolated Time-Based Defense for Storage Systems

**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Timelock_Drive_Isolated_Time_Based_Defense_for_Storage_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-rosenblum.pdf)

**中文总结**：Timelock Drive 在物理磁盘层提供时间锁定，指定期间任何主体都不能修改数据，包括已获得凭证的攻击者。它把不可篡改备份从软件权限扩展到设备物理/时间语义，适合归档和勒索防护。

### 088. WriteGuards: Distributed Storage Support for Strongly Consistent Caches

**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_WriteGuards_Distributed_Storage_Support_for_Strongly_Consistent_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-mao-ziming-writeguards.pdf)

**中文总结**：WriteGuards 提供 CLINK/CRINK 分布式缓存，使读取可在线性一致性语义下直接从内存完成；它按 key range 管理一致性元数据，并与自动分片协作。对 HDFS 元数据缓存的启示是，缓存必须有明确版本/范围一致性边界。

---

## 面向 HDFS 的阅读优先级

1. **EC/恢复/放置**：ParaRC、C2DN、Okapi、Stripeless、Tiger 相关论文。
2. **慢盘与设备可靠性**：NVMe SSD Failures、MSFRD、RL-Watchdog、SSD wear prediction。
3. **NameNode/文件系统元数据**：FlatFS、FalconFS、MAC、Oxbow、DaisyNFS。
4. **迁移与升级正确性**：UpFuzz、Monarch、SolFS、FastCommit。
5. **缓存和多租户资源**：CacheSack、Segcache、SIEVE、NyxCache、Baleen、3L-Cache。

## 使用边界

- 本页是逐篇中文摘要级总结，不替代论文全文、实验章节和附录。
- 性能数字只保留 PDF 摘要中明确披露的结果；没有摘要数字的论文不补写推测值。
- 本地 FAST 详细总结和本页合计覆盖 274 篇 USENIX 存储相关论文。
