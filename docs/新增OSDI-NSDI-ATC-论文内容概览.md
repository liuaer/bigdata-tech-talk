# USENIX 存储相关论文内容概览（OSDI、NSDI、USENIX ATC 2021–2026）

> 本页覆盖新增下载的 88 篇 OSDI、NSDI、USENIX ATC 存储相关论文。每篇内容基于本地 PDF 摘要提取，属于“摘要级核心内容概览”；FAST 2021–2026 的 186 篇逐篇中文总结见 [FAST 论文内容总结](../USENIX-FAST-2021-2026/论文内容总结.md)。

## 会议统计

- 总计：88 篇

- ATC22：7 篇
- ATC24：12 篇
- ATC25：7 篇
- NSDI21：3 篇
- NSDI22：2 篇
- NSDI24：3 篇
- NSDI25：7 篇
- NSDI26：13 篇
- OSDI21：5 篇
- OSDI22：5 篇
- OSDI24：5 篇
- OSDI25：7 篇
- OSDI26：12 篇

## 逐篇概览

## ATC22

### 001. Building a High-performance Fine-grained Deduplication Framework for Backup Storage with High Deduplication Ratio

**会议**：ATC22　|　**页数**：18　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Building_a_High_performance_Fine_grained_Deduplication_Framework_for_Backup_Storage_with_High_Deduplication_Ratio.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-zou.pdf)

**摘要级核心内容**：Fine-grained deduplication, which ﬁrst removes identical chunks and then eliminates redundancies between similar but non-identical chunks (i.e., delta compression), could ex- ploit workloads’ compressibility to achieve a very high dedu- plication ratio but suffers from poor backup/restore perfor- mance. This makes it not as popular as chunk-level dedupli- cation thus far. This is because allowing workloads to share more references among similar chunks further reduces spa- tial/temporal locality, causes more I/O overhead, and leads to worse backup/restore performance. In this paper, we address issues for different forms of poor locality with several techniques, and propose MeGA, which achieves backup and restore speed close to chunk- level deduplication while preserving ﬁne-grained deduplica- tion’s signiﬁcant deduplication ratio advantage.

### 002. CacheSack: Admission Optimization for Google Datacenter Flash Caches

**会议**：ATC22　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_CacheSack_Admission_Optimization_for_Google_Datacenter_Flash_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-yang-tzu-wei.pdf)

**摘要级核心内容**：This paper describes the algorithm, implementation, and de- ployment experience of CacheSack, the admission algorithm for Google datacenter ﬂash caches. CacheSack minimizes the dominant costs of Google’s datacenter ﬂash caches: disk IO and ﬂash footprint. CacheSack partitions cache trafﬁc into disjoint categories, analyzes the observed cache beneﬁt of each subset, and formulates a knapsack problem to assign the optimal admission policy to each subset. Prior to this work, Google datacenter ﬂash cache admission policies were opti- mized manually, with most caches using the Lazy Adaptive Replacement Cache (LARC) algorithm.

### 003. FlatFS: Flatten Hierarchical File System Namespace on Non-volatile Memories

**会议**：ATC22　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_FlatFS_Flatten_Hierarchical_File_System_Namespace_on_Non_volatile_Memories.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-cai.pdf)

**摘要级核心内容**：The conventional ﬁle system provides a hierarchical names- pace by structuring it as a directory tree. Tree-based names- pace structure leads to inefﬁcient ﬁle path walk and expen- sive namespace tree traversal, underutilizing ultra-low ac- cess latency and good sequential performance provided by non-volatile memory systems. This paper proposes FlatFS, a NVM ﬁle system that features a ﬂat namespace architecture while provides a compatible hierarchical namespace view. FlatFS incorporates three novel techniques: coordinated ﬁle path walk model, range-optimized NVM-friendlyBr tree, and write-optimized compressed index key layout, to fully ex- ploit ﬂat namespace structure to improve ﬁle system names- pace performance on high-performance NVMs.

### 004. NVMe SSD Failures in the Field: the Fail-Stop and the Fail-Slow

**会议**：ATC22　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_NVMe_SSD_Failures_in_the_Field_the_Fail_Stop_and_the_Fail_Slow.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-lu.pdf)

**摘要级核心内容**：NVMe SSD has become a staple in modern datacenters thanks to its high throughput and ultra-low latency. Despite its popu- larity, the reliability of NVMe SSD under mass deployment remains unknown. In this paper, we collect logs from over one million NVMe SSDs deployed at Alibaba, and conduct extensive analysis. From the study, we identify a series of major reliability changes in NVMe SSD.

### 005. Pacman: An Efficient Compaction Approach for Log-Structured Key-Value Store on Persistent Memory

**会议**：ATC22　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Pacman_An_Efficient_Compaction_Approach_for_Log_Structured_Key_Value_Store_on_Persistent_Memory.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-wang-jing.pdf)

**摘要级核心内容**：Recent persistent memory (PM) key-value (KV) stores adopt the log-structured approach to reap PM’s full potential. How- ever, they fail to sustain high performance at high capacity uti- lization due to inefficient compaction. The inefficiency results from the unawareness of PM’s characteristics. This paper pro- poses Pacman, an efficient PM-aware compaction approach for log-structured KV stores on PM.

### 006. Secure and Lightweight Deduplicated Storage via Shielded Deduplication-Before-Encryption

**会议**：ATC22　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Secure_and_Lightweight_Deduplicated_Storage_via_Shielded_Deduplication_Before_Encryption.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-yang-zuoru.pdf)

**摘要级核心内容**：Outsourced storage should fulﬁll conﬁdentiality and storage efﬁciency for large-scale data management. Conventional ap- proaches often combine encryption and deduplication based on deduplication-after-encryption (DaE), which ﬁrst performs encryption followed by deduplication on encrypted data. We argue that DaE has fundamental limitations that lead to vari- ous drawbacks in performance, storage savings, and security in secure deduplication systems. In this paper, we study an unexplored paradigm called deduplication-before-encryption (DbE), which ﬁrst performs deduplication and encrypts only non-duplicate data.

### 007. Vigil-KV: Hardware-Software Co-Design to Integrate Strong Latency Determinism into Log-Structured Merge Key-Value Stores

**会议**：ATC22　|　**页数**：18　|　[本地 PDF](<ATC-2021-2026/2022/ATC22_Vigil_KV_Hardware_Software_Co_Design_to_Integrate_Strong_Latency_Determinism_into_Log_Structured_Merge_Key_Value_Stores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc22-kwon.pdf)

**摘要级核心内容**：We propose Vigil-KV, a hardware and software co-designed framework that eliminates long-tail latency almost perfectly by introducing strong latency determinism. To make Get la- tency deterministic, Vigil-KV first enables a predictable la- tency mode (PLM) interface on a real datacenter-scale NVMe SSD, having knowledge about the nature of the underlying flash technologies. Vigil-KV at the system-level then hides the non-deterministic time window (associated with SSD’s internal tasks and/or write services) by internally scheduling the different device states of PLM across multiple physical functions. Vigil-KV further schedules compaction/flush oper- ations and client requests being aware of PLM’s restrictions thereby integrating strong latency determinism into LSM KVs.

## ATC24

### 008. Cost-Efficient Large Language Model Serving for Multi-turn Conversations with CachedAttention

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Cost_Efficient_Large_Language_Model_Serving_for_Multi_turn_Conversations_with_CachedAttention.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-gao-bin-cost.pdf)

**摘要级核心内容**：Interacting with humans through multi-turn conversations is a fundamental feature of large language models (LLMs). However, existing LLM serving engines executing multi-turn conversations are inefficient due to the need to repeatedly compute the key-value (KV) caches of historical tokens, in- curring high serving costs. To address the problem, this paper proposes CachedAttention, a new attention mechanism that enables reuse of KV caches across multi-turn conversations, significantly reducing the repetitive computation overheads. CachedAttention maintains a hierarchical KV caching sys- tem that leverages cost-effective memory/storage mediums to save KV caches for all requests.

### 009. Exploit both SMART Attributes and NAND Flash Wear Characteristics to Effectively Forecast SSD-based Storage Failures in Clusters

**会议**：ATC24　|　**页数**：18　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Exploit_both_SMART_Attributes_and_NAND_Flash_Wear_Characteristics_to_Effectively_Forecast_SSD_based_Storage_Failures_in_Clusters.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-gu-yunfei.pdf)

**摘要级核心内容**：Solid State Drives (SSDs) based on flash technology are extensively employed as high-performance storage solutions in supercomputing data centers. However, SSD failures are frequent in these environments, resulting in significant performance issues. To ensure the reliability and accessibility of HPC storage systems, it is crucial to predict failures in advance, enabling timely preventive measures. Although many failure prediction methods focus on improving SMART attributes and system telemetry logs, their predictive efficacy is constrained due to the limited capacity of these logs to directly elucidate the root causes of SSD failures at the device level.

### 010. FastCommit: resource-efficient, performant and cost-effective file system journaling

**会议**：ATC24　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_FastCommit_resource_efficient_performant_and_cost_effective_file_system_journaling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-shirwadkar.pdf)

**摘要级核心内容**：JBD2, the current physical journaling mechanism in Ext4 is bulky and resource-hungry. Speciﬁcally, in case of metadata- heavy workloads, fsyncs issued by applications cause JBD2 to write copies of changed metadata blocks, incurring high byte and IO overhead. When storing data in Ext4 via NFS (a popular setup), the NFS protocol issues fsyncs for every ﬁle metadata update which further exacerbates the problem. In a simple multi-threaded mail-server workload, JBD2 consumed approximately 76% of the disk’s write bandwidth.

### 011. MSFRD: Mutation Similarity based SSD Failure Rating and Diagnosis for Complex and Volatile Production Environments

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_MSFRD_Mutation_Similarity_based_SSD_Failure_Rating_and_Diagnosis_for_Complex_and_Volatile_Production_Environments.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-zhang-yuqi.pdf)

**摘要级核心内容**：SSD failures have an increasing impact on storage reliabil- ity and performance in data centers. Some manufacturers have customized fine-grained Telemetry attributes to analyze and identify SSD failures. Based on Telemetry data, this pa- per proposes the mutation similarity based failure rating and diagnosis (MSFRD) scheme to predict failures in dynamic environment of data centers and improve failure handling efficiency. MSFRD dynamically detects the internal muta- tions of SSDs in real time and measures their similarity to the mutations of historical failed SSDs and healthy SSDs for failure prediction and early rating.

### 012. Monarch: A Fuzzing Framework for Distributed File Systems

**会议**：ATC24　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Monarch_A_Fuzzing_Framework_for_Distributed_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-lyu.pdf)

**摘要级核心内容**：Distributed file systems (DFSes) are prone to bugs. Although numerous bug-finding techniques have been applied to DF- Ses, static analysis does not scale well with the sheer complex- ity of DFS codebases while dynamic methods (e.g., regression testing) are limited by the quality of test cases. Although both can be improved by pouring in manual effort, they are less practical when facing a diverse set of real-world DFSes. Fuzzing, on the other hand, has shown great success in local systems.

### 013. RL-Watchdog: A Fast and Predictable SSD Liveness Watchdog on Storage Systems

**会议**：ATC24　|　**页数**：19　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_RL_Watchdog_A_Fast_and_Predictable_SSD_Liveness_Watchdog_on_Storage_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-ha.pdf)

**摘要级核心内容**：This paper proposes a reinforcement learning-based watchdog (RLW) that examines solid-state drive (SSD) liveness or fail- ures by faults (e.g., controller/power faults and high tempera- ture) quickly , precisely , and online to minimize application data loss. T o do this, we ﬁrst provide a lightweight watchdog (LWW) to actively and lightly examine SSD liveness by issu- ing a liveness-dedicated command to the SSD. Second, we introduce a reinforcement learning-based timeout predictor (RLTP) which predicts the timeout of the dedicated command, enabling the detection of a failure point regardless of the SSD model. Finally , we propose fast failure notiﬁcation ( FFN) to immediately notify the applications of the failure to minimize their potential data loss.

### 014. ScalaAFA: Constructing User-Space All-Flash Array Engine with Holistic Designs

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ScalaAFA_Constructing_User_Space_All_Flash_Array_Engine_with_Holistic_Designs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-yi-shushu.pdf)

**摘要级核心内容**：All-ﬂash array (AFA) is a popular approach to aggregate the capacity of multiple solid-state drives (SSDs) while guar- anteeing fault tolerance. Unfortunately, existing AFA engines inﬂict substantial software overheads on the I/O path, such as the user-kernel context switches and AFA internal tasks (e.g., parity preparation), thereby failing to adopt next-generation high-performance SSDs. Tackling this challenge, we propose ScalaAFA, a unique holistic design of AFA engine that can extend the throughput of next-generation SSD arrays in scale with low CPU costs. We incorporate ScalaAFA into user space to avoid user-kernel context switches while harnessing SSD built-in resources for handling AFA internal tasks.

### 015. ScalaCache: Scalable User-Space Page Cache Management with Software-Hardware Coordination

**会议**：ATC24　|　**页数**：19　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ScalaCache_Scalable_User_Space_Page_Cache_Management_with_Software_Hardware_Coordination.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-peng.pdf)

**摘要级核心内容**：Due to the host-centric design principle, the existing page cache management suffers from CPU consumption, commu- nication costs, and garbage collection (GC) interference. To address these challenges, we propose ScalaCache, a scalable user-space page cache with software-hardware coordination. Specifically, to reduce the host CPU overhead, we offload the cache management into computational storage drives (CSDs) and further merge the indirection layers in both the cache and flash firmware, which facilitates lightweight cache man- agement. To further boost scalability, we build a lockless resource management framework that allows multiple CSD internal cores to manage the cache space concurrently.

### 016. Scalable Billion-point Approximate Nearest Neighbor Search Using SmartSSDs

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_Scalable_Billion_point_Approximate_Nearest_Neighbor_Search_Using_SmartSSDs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-tian.pdf)

**摘要级核心内容**：Approximate nearest neighbor search(ANNS) in high- dimensional vector spaces has become increasingly crucial in database and machine learning applications. Most pre- vious ANNS algorithms require TB-scale memory to store indices of billion-scale datasets, making their deployment ex- tremely expensive for high-performance search. The emerg- ing SmartSSD technology offers an opportunity to achieve scalable ANNS via near data processing(NDP). However, there remain challenges to directly adopt existing ANNS al- gorithms on multiple SmartSSDs.

### 017. SimEnc: A High-Performance Similarity-Preserving Encryption Approach for Deduplication of Encrypted Docker Images

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_SimEnc_A_High_Performance_Similarity_Preserving_Encryption_Approach_for_Deduplication_of_Encrypted_Docker_Images.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-sun.pdf)

**摘要级核心内容**：Encrypted Docker images are becoming increasingly popu- lar in Docker registries for privacy. As the Docker registry is tasked with managing an increasing number of images, it becomes essential to implement deduplication to conserve storage space. However, deduplication for encrypted images is difficult because deduplication exploits identical content, while encryption tries to make all contents look random. Ex- isting state-of-the-art works try to decompress images and perform message-locked encryption (MLE) to deduplicate encrypted images.

### 018. StreamCache: Revisiting Page Cache for File Scanning on Fast Storage Devices

**会议**：ATC24　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_StreamCache_Revisiting_Page_Cache_for_File_Scanning_on_Fast_Storage_Devices.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-li-zhiyue.pdf)

**摘要级核心内容**：Buffered I/O via page cache is used for file scanning in many cases as page cache can provide buffering, data aggre- gation, I/O alignment and prefetching transparently. However, our study indicates that employing page cache for file scan- ning on fast storage devices presents two performance issues: it offers limited I/O bandwidth that does not align with the performance of fast storage devices, and the intensive back- ground writeback onto fast storage devices can significantly interfere with foreground I/O requests. In this paper, we propose StreamCache, a new page cache management system for file scanning on fast storage de- vices. StreamCache exploits three techniques to achieve high I/O performance.

### 019. ZMS: Zone Abstraction for Mobile Flash Storage

**会议**：ATC24　|　**页数**：18　|　[本地 PDF](<ATC-2021-2026/2024/ATC24_ZMS_Zone_Abstraction_for_Mobile_Flash_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc24-hwang.pdf)

**摘要级核心内容**：We propose an I/O stack for ZNS based ﬂash storage in mobile environment, ZMS. The zone interface is known to save the ﬂash storage from two fundamental issues which modern ﬂash storage suffers from: logical-to-physical mapping table size and garbage collection overhead. Through extensive study, we ﬁnd that realizing the zone interface in mobile environment is more than a challenge due to the unique characteristics of mobile environment: the lack of on-device memory in mobile ﬂash storage and the frequentfsync() calls in mobile applications. Aligned with this, we identify the root causes that need to be addressed in realizing the zone interface in mobile I/O stack:write buffer thrashingand tiny synchronous ﬁle update.

## ATC25

### 020. HotRAP: Hot Record Retention and Promotion for LSM-trees with Tiered Storage

**会议**：ATC25　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_HotRAP_Hot_Record_Retention_and_Promotion_for_LSM_trees_with_Tiered_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-qiu.pdf)

**摘要级核心内容**：Tiered storage architectures are promising to improve cost ef- ficiency by combining small and fast storage with slower but cheaper mediums. However, existing designs of Log- Structured Merge-trees (LSM-trees) on tiered storage can- not simultaneously support efficient read and write accesses. Keeping the upper and lower LSM-tree levels in the fast and slow storage respectively (i.e., tiering) allows efficient writes to the fast disks, but read-hot data may be stuck in the slow disks. Putting all the levels in the slow storage and using the fast disks as a cache (i.e., caching) can handle frequently read data efficiently, but LSM-tree compactions now need to happen in the slow disks.

### 021. HyCache: Hybrid Caching for Accelerating DNN Input Preprocessing Pipelines

**会议**：ATC25　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_HyCache_Hybrid_Caching_for_Accelerating_DNN_Input_Preprocessing_Pipelines.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-jha.pdf)

**摘要级核心内容**：End-to-end deep neural networks’ (DNNs) training perfor- mance depends not only on the time spent in training the model weights but also on the time spent in loading and preprocessing the training data. Recent advances in GPU hardware have made training substantially faster. As a result, the bottleneck has shifted to the CPU-based input pipeline. This pipeline must fetch and transform each sample through multiple stages before it can be consumed by the GPU.

### 022. KVCache Cache in the Wild: Characterizing and Optimizing KVCache Cache at a Large Cloud Provider

**会议**：ATC25　|　**页数**：19　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_KVCache_Cache_in_the_Wild_Characterizing_and_Optimizing_KVCache_Cache_at_a_Large_Cloud_Provider.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-wang-jiahao.pdf)

**摘要级核心内容**：Serving large language models (LLMs) is important for cloud providers, and caching intermediate results (KV$) after pro- cessing each request substantially improves serving through- put and latency. However, there is limited understanding of how LLM serving benefits from KV$ caching, where sys- tem design decisions like cache eviction policies are highly workload-dependent. In this paper, we present the first systematic characteriza- tion of the KV$ workload patterns from one of the leading LLM service providers. We draw observations that were not covered by previous studies focusing on synthetic workloads, including: KV$ reuses are skewed across requests, where reuses between single-turn requests are equally important as multi-turn requests; the reuse time and probability are diverse considering all requests, but for a specific request category, the pattern tends to be predictable; and the overall cache size required for an ideal cache hit ratio is moderate.

### 023. Mitigating Resource Usage Dependency in Sorting-based KV Stores on Hybrid Storage Devices via Operation Decoupling

**会议**：ATC25　|　**页数**：18　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Mitigating_Resource_Usage_Dependency_in_Sorting_based_KV_Stores_on_Hybrid_Storage_Devices_via_Operation_Decoupling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-zhang-qingyang.pdf)

**摘要级核心内容**：LSM-tree-based key-value (KV) stores mainly employ sorting-based operations (e.g., flush and compaction) to man- age the KV pairs on disk. Through analysis and experiments with RocksDB, we identify that the sorting operations cause critical issues of operation coupling, including intertwined resource consumption within an operation, interdependencies and contention among operations. These coupling problems lead to dependency in resource usage and are particularly exacerbated on hybrid storage devices, causing significant resource fragmentation and increased write stalls. Existing approaches to mitigating write stalls rely on either fixed dif- ferentiated data management or superficial scheduling of data sorting operations, but they fail to fundamentally address the resource usage dependency caused by operation coupling.

### 024. Para-ksm: Parallelized Memory Deduplication with Data Streaming Accelerator

**会议**：ATC25　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Para_ksm_Parallelized_Memory_Deduplication_with_Data_Streaming_Accelerator.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-ji.pdf)

**摘要级核心内容**：To tame the rapidly rising cost of memory in servers, hyper- scalers have begun deploying memory deduplication features, such as Kernel Same-page Merging (ksm), for some of their services. Nonetheless, ksm incurs a datacenter tax signifi- cant enough to notably degrade performance of co-running applications, which hinders its wider and more aggressive deployment. Meanwhile, the server-class CPU has started to integrate various on-chip accelerators to effectively reduce datacenter taxes. One of such accelerators is Data Streaming Accelerator (DSA), which can offload the two most taxing functions of ksm, page comparison and checksum computa- tion, from CPU.

### 025. SolFS: An Operation-Log Versioning File System for Hash-free Efficient Mobile Cloud Backup

**会议**：ATC25　|　**页数**：16　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_SolFS_An_Operation_Log_Versioning_File_System_for_Hash_free_Efficient_Mobile_Cloud_Backup.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-pan.pdf)

**摘要级核心内容**：Mobile cloud backup applications are widely used to safe- guard user data. This paper found that current cloud backup is inefficient on resource-limited mobile devices because it con- sumes excessive CPU resources for delta synchronization that requires intensive hash computation to identify the modified ranges of file data. To address this issue, this paper presents SolFS, an operation log versioning file system to optimize mo- bile cloud backup efficiency. The core idea is that if the cloud backup application knows the modified offset and length of each write since the last backup, it will be able to identify the new modified data and upload them only, avoiding data hashing throughout the entire file.

### 026. Z-LFS: A Zoned Namespace-tailored Log-structured File System for Commodity Small-zone ZNS SSDs

**会议**：ATC25　|　**页数**：17　|　[本地 PDF](<ATC-2021-2026/2025/ATC25_Z_LFS_A_Zoned_Namespace_tailored_Log_structured_File_System_for_Commodity_Small_zone_ZNS_SSDs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/atc25-hwang.pdf)

**摘要级核心内容**：This paper presents a novel zoned namespace (ZNS) tailored log-structured file system (LFS) called Z-LFS for commod- ity small-zone ZNS SSDs. Specifically, Z-LFS first enables append-only updates on metadata while leveraging the unique metadata characteristic of LFS on ZNS SSDs. Second, Z-LFS devises speculative log stream management according to the workload temperature to maximize active zone utilization. Finally, Z-LFS adopts conflict-aware zone allocation to mini- mize resource contention within ZNS SSDs while consider- ing LFS features.

## NSDI21

### 027. BMC: Accelerating Memcached using Safe In-kernel Caching and Pre-stack Processing

**会议**：NSDI21　|　**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_BMC_Accelerating_Memcached_using_Safe_In_kernel_Caching_and_Pre_stack_Processing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-ghigoff.pdf)

**摘要级核心内容**：In-memory key-value stores are critical components that help scale large internet services by providing low-latency access to popular data. Memcached, one of the most pop- ular key-value stores, suffers from performance limitations inherent to the Linux networking stack and fails to achieve high performance when using high-speed network interfaces. While the Linux network stack can be bypassed using DPDK based solutions, such approaches require a complete redesign of the software stack and induce high CPU utilization even when client load is low. To overcome these limitations, we present BMC, an in- kernel cache for Memcached that serves requests before the execution of the standard network stack.

### 028. Segcache: a memory-efficient and scalable in-memory key-value cache for small objects

**会议**：NSDI21　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_Segcache_a_memory_efficient_and_scalable_in_memory_key_value_cache_for_small_objects.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-yang.pdf)

**摘要级核心内容**：Modern web applications heavily rely on in-memory key- value caches to deliver low-latency, high-throughput services. In-memory caches store small objects of size in the range of 10s to 1000s of bytes, and use TTLs widely for data fresh- ness and implicit delete. Current solutions have relatively large per-object metadata and cannot remove expired objects promptly without incurring a high overhead. We present Seg- cache, which uses a segment-structured design that stores data in ﬁxed-size segments with three key features: (1) it groups objects with similar creation and expiration time into the seg- ments for efﬁcient expiration and eviction, (2) it approximates some and lifts most per-object metadata into the shared seg- ment header and shared information slot in the hash table for object metadata reduction, and (3) it performs segment-level bulk expiration and eviction with tiny critical sections for high scalability.

### 029. When Cloud Storage Meets RDMA

**会议**：NSDI21　|　**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2021/NSDI21_When_Cloud_Storage_Meets_RDMA.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi21-gao.pdf)

**摘要级核心内容**：A production-level cloud storage system must be high per- forming and readily available. It should also meet a Service- Level Agreement (SLA). The rapid advancement in storage media has left networking lagging behind, resulting in a major performance bottleneck for new cloud storage generations. Remote Direct Memory Access (RDMA) running on lossless fabrics can potentially overcome this bottleneck.

## NSDI22

### 030. C2DN: How to Harness Erasure Codes at the Edge for Efficient Content Delivery

**会议**：NSDI22　|　**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2022/NSDI22_C2DN_How_to_Harness_Erasure_Codes_at_the_Edge_for_Efficient_Content_Delivery.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi22-paper-yang_juncheng.pdf)

**摘要级核心内容**：Content Delivery Networks (CDNs) deliver much of the world’s web and video content to users from thousands of clusters deployed at the “edges” of the Internet. Maintain- ing consistent performance in this large distributed system is challenging. Through analysis of month-long logs from over 2000 clusters of a large CDN, we study the patterns of server unavailability. For a CDN with no redundancy, each server unavailability causes a sudden loss in performance as the objects previously cached on that server are not accessible, which leads to a miss ratio spike.

### 031. Scaling Open vSwitch with a Computational Cache

**会议**：NSDI22　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2022/NSDI22_Scaling_Open_vSwitch_with_a_Computational_Cache.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi22-paper-rashelbach.pdf)

**摘要级核心内容**：Open vSwitch (OVS) is a widely used open-source virtual switch implementation. In this work, we seek to scale up OVS to support hundreds of thousands of OpenFlow rules by accel- erating the core component of its data-path - the packet clas- sification mechanism. To do so we use NuevoMatch, a recent algorithm that uses neural network inference to match packets, and promises significant scalability and performance benefits. We overcome the primary algorithmic challenge of the slow rule update rate in the vanilla NuevoMatch, speeding it up by over three orders of magnitude.

## NSDI24

### 032. LoLKV: The Logless, Linearizable, RDMA-based Key-Value Storage System

**会议**：NSDI24　|　**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_LoLKV_The_Logless_Linearizable_RDMA_based_Key_Value_Storage_System.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-alquraan.pdf)

**摘要级核心内容**：We present LoLKV , a novel logless replicated key-value stor- age system. LoLKV follows a fundamentally different ap- proach for designing a linearizable key-value storage system compared to state-of-the-art systems. LoLKV forgoes the clas- sical log-based design and uses lock-free approach to allow multiple threads to concurrently update objects. It presents a novel leader election and consolidation approach to handle complex failure scenarios.

### 033. MuCache: A General Framework for Caching in Microservice Graphs

**会议**：NSDI24　|　**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_MuCache_A_General_Framework_for_Caching_in_Microservice_Graphs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-zhang-haoran.pdf)

**摘要级核心内容**：This paper introduces MuCache, a framework for extend- ing arbitrary microservice applications with inter-service caches. MuCache significantly improves the performance of microservice graphs (commonly found in large applica- tions like Uber or Twitter) by eliminating the need for one microservice to call another when the relevant state has not changed. MuCache is enabled by a novel non-blocking cache coherence and invalidation protocol for graph topologies that minimizes critical-path overhead. For this protocol, we prove a strong correctness result: any execution observed by the cache-enabled microservice application could have been ob- served by the original application without caches.

### 034. SIEVE is Simpler than LRU: an Efficient Turn-Key Eviction Algorithm for Web Caches

**会议**：NSDI24　|　**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2024/NSDI24_SIEVE_is_Simpler_than_LRU_an_Efficient_Turn_Key_Eviction_Algorithm_for_Web_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi24-zhang-yazhuo.pdf)

**摘要级核心内容**：Caching is an indispensable technique for low-cost and fast data serving. The eviction algorithm, at the heart of a cache, has been primarily designed to maximize efficiency— reducing the cache miss ratio. Many eviction algorithms have been designed in the past decades. However, they all trade off throughput, simplicity, or both for higher efficiency.

## NSDI25

### 035. Achieving Wire-Latency Storage Systems by Exploiting Hardware ACKs

**会议**：NSDI25　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Achieving_Wire_Latency_Storage_Systems_by_Exploiting_Hardware_ACKs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-wang-qing.pdf)

**摘要级核心内容**：We presentJuneberry, a low-latency communication frame- work for storage systems. Different from existing RPC frame- works, Juneberry provides a fast path for storage requests: they can be committed with a single round trip and server CPU bypass, thus delivering extremely low latency; the exe- cution of these requests is performed asynchronously on the server CPU. Juneberry achieves it by relying on our proposed Ordered Queue abstraction, which exploits NICs’ hardware ACKs as commit signals of requests while ensuring lineariz- ability of the whole system. Juneberry also supports dura- bility by placing requests in persistent memory (PM).

### 036. Building an Elastic Block Storage over EBOFs Using Shadow Views

**会议**：NSDI25　|　**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Building_an_Elastic_Block_Storage_over_EBOFs_Using_Shadow_Views.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-jiang.pdf)

**摘要级核心内容**：The EBOF (Ethernet-Bunch-Of-Flash) has emerged as an enticing and promising disaggregated storage platform due to its streamlined I/O processing, high scalability, and substan- tial energy/cost-efficiency improvement. An EBOF applies a smart-sender dumb-receiver design philosophy and provides backward-compatible storage volumes to expedite system deployment. Yet, the static and opaque internal I/O process- ing pipeline lacks resource allocation, I/O scheduling, and traffic orchestration capabilities, entailing bandwidth waste, workload non-adaptiveness, and performance interference. This paper presents the design and implementation of a dis- tributed telemetry system (called shadow view) to tackle the above challenges and facilitate the effective use of an EBOF.

### 037. Learnings from Deploying Network QoS Alignment to Application Priorities for Storage Services

**会议**：NSDI25　|　**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Learnings_from_Deploying_Network_QoS_Alignment_to_Application_Priorities_for_Storage_Services.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-buckley.pdf)

**摘要级核心内容**：To ensure that application network trafﬁc is prioritized cor- rectly within data center networks, it is critical to align the conﬁguration of network QoS in packets to the intended pri- ority of the application. These QoS conﬁgurations, typically encoded in the DSCP bits in the IP header, are interpreted by network switches and routers to determine the resources such as buffer space and scheduling priorities, for network trafﬁc. Conceptually, it appears fairly straightforward to map the ap- plication priorities within data center networks to network QoS conﬁgurations, as long as the mapping is well deﬁned. In this work, we describe our experience of aligning network QoS settings for intra-cluster storage trafﬁc to application priorities on a per-RPC basis for a large data center network, with well-deﬁned static mappings from priorities to QoS traf- ﬁc classes.

### 038. ONCache: A Cache-Based Low-Overhead Container Overlay Network

**会议**：NSDI25　|　**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_ONCache_A_Cache_Based_Low_Overhead_Container_Overlay_Network.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-lin-shengkai.pdf)

**摘要级核心内容**：Recent years have witnessed a widespread adoption of con- tainers. While containers simplify and accelerate application development, existing container network technologies either incur significant overhead, which hurts performance for dis- tributed applications, or lose flexibility or compatibility, which hinders the widespread deployment in production. We carefully analyze the kernel data path of an overlay network, quantifying the time consumed by each segment of the data path and identifying the extra overhead in an overlay network compared to bare metal. We observe that this extra overhead generates repetitive results among packets, which inspires us to introduce caches within an overlay network.

### 039. Preventing Network Bottlenecks: Accelerating Datacenter Services with Hotspot-Aware Placement for Compute and Storage

**会议**：NSDI25　|　**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Preventing_Network_Bottlenecks_Accelerating_Datacenter_Services_with_Hotspot_Aware_Placement_for_Compute_and_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-bazzaz.pdf)

**摘要级核心内容**：Datacenter network hotspots, deﬁned as links with persis- tently high utilization, can lead to performance bottlenecks. In this work, we study hotspots in Google’s datacenter net- works. We ﬁnd that these hotspots occur most frequently at ToR switches and can persist for hours. They are caused mainly by bandwidth demand-supply imbalance, largely due to high demand from network-intensive services, or demand exceeding available bandwidth when compute/storage up- grades outpace ToR bandwidth upgrades.

### 040. Pushing the Limits of In-Network Caching for Key-Value Stores

**会议**：NSDI25　|　**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Pushing_the_Limits_of_In_Network_Caching_for_Key_Value_Stores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-kim.pdf)

**摘要级核心内容**：W e present OrbitCache, a new in-network caching architec- ture that can cache variable-length items to balance a wide range of key-value workloads. Unlike existing works, Orbit - Cache does not cache hot items in the switch memory . In- stead, we make hot items revisit the switch data plane con- tinuously by exploiting packet recirculation. Our approac h keeps cached key-value pairs in the switch data plane while freeing them from item size limitations caused by hardware constraints.

### 041. Understanding and Profiling NVMe-over-TCP Using ntprof

**会议**：NSDI25　|　**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2025/NSDI25_Understanding_and_Profiling_NVMe_over_TCP_Using_ntprof.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi25-kang.pdf)

**摘要级核心内容**：NVMe-over-TCP (NVMe/TCP) is an emerging remote stor- age protocol, increasingly adopted in enterprises and clouds. It establishes a high-performance reliable data channel between clients and storage targets to deliver block I/Os. Understand- ing and analyzing the protocol execution details and how well storage workloads run atop are pivotal for system developers and infrastructure engineers. However, our community lacks such a profiling utility, whereas existing solutions are ad-hoc, tedious, and heuristic-driven.

## NSDI26

### 042. Bridging Storage and Execution: A Semantic Virtual Bus for On-Demand Application Streaming

**会议**：NSDI26　|　**页数**：15　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Bridging_Storage_and_Execution_A_Semantic_Virtual_Bus_for_On_Demand_Application_Streaming.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-lu-jun.pdf)

**摘要级核心内容**：Traditional application delivery requires full local instal- lation, incurring persistent security risks from outdated ver- sions, significant download delays. Despite advances in net- work throughput and latency, existing dynamic loading so- lutions such as Web applications and network filesystems like NFS suffer from performance degradation, functional- ity limitations, and intrusive application modifications. We introduce STREAMBUS, a transparent application streaming system that redefines the network as a semantic-aware vir- tual storage bus beneath the file system layer. Supporting deployment across diverse environments, including WiFi- dependent mobile devices, it addresses two key challenges: maintaining microsecond-level latency comparable to local storage and bridging the semantic gap between stateless re- mote storage and stateful execution.

### 043. CacheCatalyst: Enhancing Web Caching for the Latency-Constrained Internet

**会议**：NSDI26　|　**页数**：16　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_CacheCatalyst_Enhancing_Web_Caching_for_the_Latency_Constrained_Internet.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-hosseini.pdf)

**摘要级核心内容**：Caching is a fundamental technique for improving web per- formance, particularly by reducing page load time through the reuse of previously fetched resources. In this paper, we highlight the drawbacks of the current caching approach, es- pecially in the context of high-speed networks where latency, rather than bandwidth, has become the main bottleneck for web performance. We discuss how the current design of web caching suffers from inefficiencies, particularly due to the la- tency involved in re-validation requests, which diminishes the potential benefits of caching. To address this inefficiency, we present CACHE CATALYST, a novel solution that introduces a early cache validation procedure during the initial step of page loading.

### 044. Co-Designing Traffic Control with NVMe-oF for Disaggregated Storage: A Comparative Study of Switched and Switchless SAN Architectures

**会议**：NSDI26　|　**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Co_Designing_Traffic_Control_with_NVMe_oF_for_Disaggregated_Storage_A_Comparative_Study_of_Switched_and_Switchless_SAN_Architectures.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-wang-chendong.pdf)

**摘要级核心内容**：Disaggregated storage is a pivotal component of today’s cluster infrastructures. With the advent of high-bandwidth server interconnects and new NVMe form factors, commodity storage appliances are becoming denser, delivering tens of millions of IOPS. This calls for today’s storage area network (SAN) fabric to expand the bandwidth capacity drastically. Industry practices tackle this issue via either (i) a scale-up ap- proach, upgrading the per-port bandwidth in a switched SAN, or (ii) a scale-out strategy, integrating more paths in a switch- less SAN.

### 045. Come Hell or Still Water: Alleviating Tail Latency in Cloud Block Store

**会议**：NSDI26　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Come_Hell_or_Still_Water_Alleviating_Tail_Latency_in_Cloud_Block_Store.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-hu-chaolei.pdf)

**摘要级核心内容**：Maintaining low tail latency is crucial for cloud storage services. In ALIBABACLOUD, our Elastic Block Storage (EBS), like many others, adopts layers of load balancing to avoid hot-spot I/Os, a dominant contributor to tail latency. However, in the field, EBS has still been suffering from tail latency spikes. Through extensive analysis of produc- tion workloads, we have identified the root cause: the work- load bursts caused by a small group of Virtual Disks (VDs), which fundamentally influence the tail latency of the entire cluster.

### 046. Diagnosing and Repairing Distributed Routing Configurations Using Selective Symbolic Simulation

**会议**：NSDI26　|　**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Diagnosing_and_Repairing_Distributed_Routing_Configurations_Using_Selective_Symbolic_Simulation.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-yang.pdf)

**摘要级核心内容**：Although substantial progress has been made in automat- ically verifying whether distributed routing configurations comply with certain intents, diagnosing and repairing configu- ration errors remains manual and time-consuming. To fill this gap, we propose S2Sim, a novel system for automatic routing configuration diagnosis and repair. Our key insight is that by deriving a set of contracts that guarantees an intent-compliant variant of the erroneous configuration, we can systematically check for all contract violations in the configuration via sym- bolic simulation to pinpoint and repair the errors. S2Sim also introduces a series of extensions to support complex configu- rations (e.g., ACL, route aggregation and multi-path routing), networks (e.g., underlay and overlay networks), and intents (e.g., k-link failure tolerance).

### 047. DroidSpeak: KV Cache Sharing Across Fine-tuned Model Variants

**会议**：NSDI26　|　**页数**：21　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_DroidSpeak_KV_Cache_Sharing_Across_Fine_tuned_Model_Variants.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf)

**摘要级核心内容**：Compound AI systems, such as agentic systems, are an emerg- ing trend in large-scale enterprise settings, with multiple LLMs specialized for different users, tasks, and/or roles work- ing together. In these scenarios, different models often process inputs that share the same context prefix. Although much work was done in the past to enable the reuse of prefix KV caches across inputs for a single model, how to enable one model to reuse the prefix KV caches of a different model remains an open question. We introduce DroidSpeak, the first distributed LLM infer- ence system that enables KV cache reuse across distributed nodes running inference of different LLMs, so long as the LLMs have the same architecture.

### 048. FalconFS: Distributed File System for Large-Scale Deep Learning Pipeline

**会议**：NSDI26　|　**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_FalconFS_Distributed_File_System_for_Large_Scale_Deep_Learning_Pipeline.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-xu.pdf)

**摘要级核心内容**：Client-side metadata caching has long been considered an effective method for accelerating metadata operations in dis- tributed file systems (DFSs). However, we have found that client-side state (e.g., caching) is not only ineffective but also consumes valuable memory resources in the deep learning pipelines. We thus propose FalconFS, a DFS optimized for deep learning pipelines with the stateless-client architecture. Specifically, instead of performing client-side path resolution and caching, FalconFS efficiently resolves paths on the server side usinghybrid metadata indexingandlazy namespace replication.

### 049. PolicyCache: Intra-flow Learning in Congestion Control

**会议**：NSDI26　|　**页数**：22　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_PolicyCache_Intra_flow_Learning_in_Congestion_Control.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-tian.pdf)

**摘要级核心内容**：TCP congestion control (CC) schemes must balance fast re- sponsiveness, adaptability to diverse network conditions, and low computational overhead. Existing approaches fall short: heuristic-based algorithms are lightweight but brittle, learning- based schemes provide high responsiveness yet struggle with generalization, and exploration-based methods adapt well but converge slowly. We present POLICYCACHE, the first CC algorithm based onintra-flow learning, where both training and execution of the policy are confined to a single flow. Unlike prior inter-flow learning, this paradigm avoids cross- environment generalization pitfalls while maintaining high responsiveness.

### 050. Queue-Mem: Energy-Efficient Hardware Storage for Advanced Network Function Acceleration

**会议**：NSDI26　|　**页数**：20　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_Queue_Mem_Energy_Efficient_Hardware_Storage_for_Advanced_Network_Function_Acceleration.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-scazzariello.pdf)

**摘要级核心内容**：General-purpose CPU servers have been widely used to deploy Network Functions (NFs) thanks to their high flexibility and simplicity of deployment. Due to their high energy consumption, best practices advocate for only processing packet headers on CPU cores while temporary storing the corresponding packet payloads on either network interface cards or external RDMA-enabled memory. We show that the seemingly minor decision of where to store a packet payload greatly impacts overall energy consumption in state-of-the-art NF systems operating at terabit-per-second speeds. In fact, we show that if one could ideally store packet payloads on today’s hardware switches, while processing headers externally, one could reduce energy use by 1.8× to 10.9× compared to current practices.

### 051. SmartNIC-Enabled Live Migration for Storage-Optimized VMs with PYROCUMULUS

**会议**：NSDI26　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_SmartNIC_Enabled_Live_Migration_for_Storage_Optimized_VMs_with_PYROCUMULUS.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-zhao-jiechen.pdf)

**摘要级核心内容**：Cloud providers offer storage-optimized VMs equipped with locally attached storage to meet the high performance requirements of cloud users. Live migration (LM) is cru- cial for such VMs to improve availability and manageability. However, providers do not enable LM for storage-optimized VMs. Host-managed LM suffers from high resource over- heads and varied user performance, while offloading LM to SoC SmartNICs or disks cannot reliably accomplish LM in a reasonable time.

### 052. UpFuzz: Detecting Data Format Incompatibility Bugs during Distributed Storage System Upgrade

**会议**：NSDI26　|　**页数**：19　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_UpFuzz_Detecting_Data_Format_Incompatibility_Bugs_during_Distributed_Storage_System_Upgrade.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-han.pdf)

**摘要级核心内容**：Data format incompatibility is a significant cause of cloud incidents during distributed system upgrades, often result- ing in severe consequences such as data corruption and ser- vice unavailability. A majority of such bugs are only dis- covered post-release, largely due to the lack of automated testing techniques tailored specifically for the upgrade pro- cess. Traditional automated test generation methods face a unique challenge when applied to upgrade testing: the high cost associated with upgrading distributed storage systems due to system initialization. Therefore, the accurate selection of potential failure-inducing tests from the extensive pool of automatically generated tests becomes critical.

### 053. XLL: Cross-Layer Logging for Data Deduplication in Consensus-Based Storage

**会议**：NSDI26　|　**页数**：17　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_XLL_Cross_Layer_Logging_for_Data_Deduplication_in_Consensus_Based_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-shawger.pdf)

**摘要级核心内容**：Modern distributed storage systems exhibit cross-layer data duplication, writing data to disk once during a consensus phase and again during a local database logging phase. The result is poor performance and significant write amplification. To remedy this cross-layer redundancy, we design and implement Cross-Layer Log (XLL), a shared log built upon the principle of key-value separation. We use XLL to deduplicate updates within a distributed key-value store (TiKV), leading to a 5.5x increase in write throughput while reducing write amplification by 73%.

### 054. ZipLLM: Efficient LLM Storage via Model-Aware Synergistic Data Deduplication and Compression

**会议**：NSDI26　|　**页数**：18　|　[本地 PDF](<NSDI-2021-2026/2026/NSDI26_ZipLLM_Efficient_LLM_Storage_via_Model_Aware_Synergistic_Data_Deduplication_and_Compression.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/nsdi26-wang-zirui.pdf)

**摘要级核心内容**：Modern model hubs, such as Hugging Face, store tens of petabytes of LLMs, with fine-tuned variants vastly outnumber- ing base models and dominating storage consumption. Exist- ing storage reduction techniques—such as deduplication and compression—are either LLM-oblivious or not compatible with each other, limiting data reduction effectiveness. Our large-scale characterization study across all publicly available Hugging Face LLM repositories reveals several key insights: (1) fine-tuned models within the same family exhibit highly structured, sparse parameter differences suitable for delta compression; (2) bitwise similarity enables LLM family clustering; and (3) tensor-level deduplication is better aligned with model storage workloads, achieving high data reduc- tion with low metadata overhead. Building on these insights, we designBitX, an effective, fast, lossless delta compression algorithm that compresses the XORed difference between fine-tuned and base LLMs.

## OSDI21

### 055. Addra: Metadata-private voice communication over fully untrusted infrastructure

**会议**：OSDI21　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Addra_Metadata_private_voice_communication_over_fully_untrusted_infrastructure.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-ahmad.pdf)

**摘要级核心内容**：Metadata from voice calls, such as the knowledge of who is communicating with whom, contains rich information about people’s lives. Indeed, it is a prime target for powerful ad- versaries such as nation states. Existing systems that hide voice call metadata either require trusted intermediaries in the network or scale to only tens of users. This paper describes the design, implementation, and evaluation of Addra, the ﬁrst system for voice communication that hides metadata over fully untrusted infrastructure and scales to tens of thousands of users.

### 056. Modernizing File System through In-Storage Indexing

**会议**：OSDI21　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Modernizing_File_System_through_In_Storage_Indexing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-koo.pdf)

**摘要级核心内容**：We argue that a key-value interface between a ﬁle system and an SSD is superior to the legacy block interface by presenting KEVIN . KEVIN combines a fast, lightweight, and POSIX- compliant ﬁle system with a key-value storage device that performs in-storage indexing. We implement a variant of a log-structured merge tree in the storage device that not only in- dexes ﬁle objects, but also supports transactions and manages physical storage space. As a result, the design of a ﬁle system with respect to space management and crash consistency is simpliﬁed, requiring only 10.8K LOC for full functionality.

### 057. Optimizing Storage Performance with Calibrated Interrupts

**会议**：OSDI21　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Optimizing_Storage_Performance_with_Calibrated_Interrupts.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-tai.pdf)

**摘要级核心内容**：After request completion, an I/O device must decide either to minimize latency by immediately ﬁring an interrupt or to optimize for throughput by delaying the interrupt, anticipating that more requests will complete soon and help amortize the interrupt cost. Devices employ adaptive interrupt coalescing heuristics that try to balance between these opposing goals. Unfortunately, because devices lack the semantic information about which I/O requests are latency-sensitive, these heuris- tics can sometimes lead to disastrous results. Instead, we propose addressing the root cause of the heuris- tics problem by allowing software to explicitly specify to the device if submitted requests are latency-sensitive.

### 058. Rearchitecting Linux Storage Stack for µs Latency and High Throughput

**会议**：OSDI21　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_Rearchitecting_Linux_Storage_Stack_for_s_Latency_and_High_Throughput.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-hwang.pdf)

**摘要级核心内容**：This paper demonstrates that it is possible to achieve µs-scale latency using Linux kernel storage stack, even when tens of latency-sensitive applications compete for host resources with throughput-bound applications that perform read/write opera- tions at throughput close to hardware capacity . Furthermore, such performance can be achieved without any modiﬁcation in applications, network hardware, kernel CPU schedulers and/or kernel network stack. W e demonstrate the above using design, implementation and evaluation of blk-switch, a new Linux kernel storage stack architecture. The key insight in blk-switch is that Linux’s multi-queue storage design, along with multi-queue network and storage hardware, makes the storage stack con- ceptually similar to a network switch. blk-switchuses this insight to adapt techniques from the computer networking literature ( e.g., multiple egress queues, prioritized processing of individual requests, load balancing, and switch scheduling) to the Linux kernel storage stack. blk-switchevaluation over a variety of scenarios shows that it consistently achieves µs-scale average and tail latency (at both 99th and 99.9th percentiles), while allowing applica- tions to near-perfectly utilize the hardware capacity .

### 059. ZNS+: Advanced Zoned Namespace Interface for Supporting In-Storage Zone Compaction

**会议**：OSDI21　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2021/OSDI21_ZNS_Advanced_Zoned_Namespace_Interface_for_Supporting_In_Storage_Zone_Compaction.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi21-han.pdf)

**摘要级核心内容**：The NVMe zoned namespace (ZNS) is emerging as a new stor- age interface, where the logical address space is divided into ﬁxed-sized zones, and each zone must be written sequentially for ﬂash-memory-friendly access. Owing to the sequential write-only zone scheme of the ZNS, the log-structured ﬁle sys- tem (LFS) is required to access ZNS solid-state drives (SSDs). Although SSDs can be simpliﬁed under the current ZNS in- terface, its counterpart LFS must bear segment compaction overhead. To resolve the problem, we propose a new LFS- aware ZNS interface, called ZNS+, and its implementation, where the host can ofﬂoad data copy operations to the SSD to accelerate segment compaction.

## OSDI22

### 060. BlockFlex: Enabling Storage Harvesting with Software-Defined Flash in Modern Cloud Platforms

**会议**：OSDI22　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_BlockFlex_Enabling_Storage_Harvesting_with_Software_Defined_Flash_in_Modern_Cloud_Platforms.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-reidys.pdf)

**摘要级核心内容**：Cloud platforms today make efﬁcient use of storage resources by slicing them among multi-tenant applications on demand. However, our study discloses that cloud storage is still seriously underutilized for both allocated and unallocated storage. Al- though cloud providers have developed harvesting techniques to allow evictable virtual machines (VMs) to use unallocated re- sources, these techniques cannot be directly applied to storage resources, due to the lack of systematic support for the isolation of space, bandwidth, and data security in storage devices. In this paper, we present BlockFlex, a learning-based storage harvesting framework, which can harvest available ﬂash-based storage resources at a ﬁne-grained granularity in modern cloud platforms.

### 061. Groove: Flexible Metadata-Private Messaging

**会议**：OSDI22　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_Groove_Flexible_Metadata_Private_Messaging.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-barman.pdf)

**摘要级核心内容**：Metadata-private messaging designs that scale to support millions of users are rigid: they limit users to a single device that is online all the time and transmits on short regular intervals, and require users to choose precisely when each of their buddies can message them. These requirements induce high network and energy costs for the clients, restricting users to communicate via one powerful device, like their desktop. Groove is the first scalable metadata-private messaging system that gives users flexibility: it supports users with multiple devices, allows them to message buddies at any time, even when those buddies are offline, and conserves the user’s device bandwidth and energy. Groove offers flexibility by introducing oblivious delegation, where users designate an untrusted service provider to participate in rigid mechanisms of metadata-private communication.

### 062. TriCache: A User-Transparent Block Cache Enabling High-Performance Out-of-Core Processing with In-Memory Programs

**会议**：OSDI22　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_TriCache_A_User_Transparent_Block_Cache_Enabling_High_Performance_Out_of_Core_Processing_with_In_Memory_Programs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-feng.pdf)

**摘要级核心内容**：Out-of-core systems rely on high-performance cache sub- systems to reduce the number of I/O operations. While the page cache in modern operating systems enables transpar- ent access to memory and storage devices, it suffers from efficiency and scalability issues on cache misses, forcing out- of-core systems to design and implement their own cache components, which is a non-trivial task. This study proposes TriCache, a cache mechanism that enables in-memory programs to efficiently process out-of- core datasets without requiring any code rewrite. It provides a virtual memory interface on top of the conventional block interface to simultaneously achieve user transparency and sufficient out-of-core performance.

### 063. Verifying the DaisyNFS concurrent and crash-safe file system with sequential reasoning

**会议**：OSDI22　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_Verifying_the_DaisyNFS_concurrent_and_crash_safe_file_system_with_sequential_reasoning.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-chajed.pdf)

**摘要级核心内容**：This paper develops a new approach to verifying a performant file system that isolates crash safety and concurrency reason- ing to a transaction system that gives atomic access to the disk, so that the rest of the file system can be verified with sequential reasoning. We demonstrate this approach in DaisyNFS, a Network File System (NFS) server written in Go that runs on top of a disk. DaisyNFS uses GoTxn, a new verified, concurrent transaction system that extends GoJournal [9] with two-phase locking and an allocator. The transaction system’s specifi- cation formalizes under what conditions transactions can be verified with only sequential reasoning, and comes with a mechanized proof in Coq [37] that connects the specification to the implementation.

### 064. XRP: In-Kernel Storage Functions with eBPF

**会议**：OSDI22　|　**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2022/OSDI22_XRP_In_Kernel_Storage_Functions_with_eBPF.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi22-zhong_1.pdf)

**摘要级核心内容**：With the emergence of microsecond-scale NVMe storage devices, the Linux kernel storage stack overhead has become signiﬁcant, almost doubling access times. We present XRP, a framework that allows applications to execute user-deﬁned storage functions, such as index lookups or aggregations, from an eBPF hook in the NVMe driver, safely bypassing most of the kernel’s storage stack. To preserve ﬁle system seman- tics, XRP propagates a small amount of kernel state to its NVMe driver hook where the user-registered eBPF functions are called. We show how two key-value stores, BPF-KV , a simple B+-tree key-value store, and WiredTiger, a popular log-structured merge tree storage engine, can leverage XRP to signiﬁcantly improve throughput and latency.

## OSDI24

### 065. Automatically Reasoning About How Systems Code Uses the CPU Cache

**会议**：OSDI24　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Automatically_Reasoning_About_How_Systems_Code_Uses_the_CPU_Cache.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-iyer.pdf)

**摘要级核心内容**：We present a technique, called CFAR, that developers can use to reason precisely about how their code, as well as third- party code, uses the CPU cache. Given a piece of systems code P, CFAR employs program analysis and binary instru- mentation to automatically “distill” howP accesses memory, and uses “projectors” on top of the extracted distillates to an- swer speciﬁc questions about P’s cache usage. CFAR comes with three example projectors that report (1) how P’s cache footprint scales across unseen inputs; (2) the cache hits and misses incurred by P for each class of inputs; and (3) poten- tial vulnerabilities in cryptographic code caused by secret- dependent cache-access patterns. We implemented CFAR in an eponymous tool with which we analyze a performance-critical subset of four TCP stacks— two versions of the Linux stack, a stack used by the IX kernel- bypass OS, and the lwIP TCP stack for embedded systems— as well as 7 algorithm implementations from the OpenSSL cryptographic library, all 51 system calls of the Hyperkernel, and 2 hash-table implementations.

### 066. Burstable Cloud Block Storage with Data Processing Units

**会议**：OSDI24　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Burstable_Cloud_Block_Storage_with_Data_Processing_Units.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-shu.pdf)

**摘要级核心内容**：Cloud block storage (CBS) is a key pillar of public clouds. Today’s CBS distinguishes itself from physical counterparts (e.g., SSDs) by offering unique burst capability as well as enhanced throughput, capacity, and availability. We conduct an initial characterization of our CBS product, a globally de- ployed cloud block storage service at public cloud provider Alibaba Cloud. A key observation is that the storage agent (SA) running on a data processing unit (DPU) which connects user VMs to the backend storage is the major source of perfor- mance fluctuation with burst capability provided.

### 067. FairyWREN: A Sustainable Cache for Emerging Write-Read-Erase Flash Interfaces

**会议**：OSDI24　|　**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_FairyWREN_A_Sustainable_Cache_for_Emerging_Write_Read_Erase_Flash_Interfaces.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-mcallister.pdf)

**摘要级核心内容**：Datacenters need to reduce embodied carbon emissions, particularly for ﬂash, which accounts for 40% of embodied carbon in servers. However, decreasing ﬂash’s embodied emis- sions is challenging due to ﬂash’s limited write endurance, which more than halves with each generation of denser ﬂash. Reducing embodied emissions requires extending ﬂash life- time, stressing its limited write endurance even further. The legacy Logical Block-Addressable Device (LBAD) inter- face exacerbates the problem by forcing devices to perform garbage collection, leading to even more writes.

### 068. InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management

**会议**：OSDI24　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_InfiniGen_Efficient_Generative_Inference_of_Large_Language_Models_with_Dynamic_KV_Cache_Management.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-lee.pdf)

**摘要级核心内容**：Transformer-based large language models (LLMs) demon- strate impressive performance across various natural language processing tasks. Serving LLM inference for generating long contents, however, poses a challenge due to the enormous memory footprint of the transient state, known as the key- value (KV) cache, which scales with the sequence length and batch size. In this paper, we present InfiniGen, a novel KV cache management framework tailored for long-text gener- ation, which synergistically works with modern offloading- based inference systems. InfiniGen leverages the key insight that a few important tokens that are essential for comput- ing the subsequent attention layer in the Transformer can be speculated by performing a minimal rehearsal with the in- puts of the current layer and part of the query weight and key cache of the subsequent layer.

### 069. Nomad: Non-Exclusive Memory Tiering via Transactional Page Migration

**会议**：OSDI24　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2024/OSDI24_Nomad_Non_Exclusive_Memory_Tiering_via_Transactional_Page_Migration.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi24-xiang.pdf)

**摘要级核心内容**：With the advent of byte-addressable memory devices, such as CXL memory, persistent memory, and storage-class memory, tiered memory systems have become a reality. Page migration is the de facto method within operating systems for managing tiered memory. It aims to bring hot data whenever possible into fast memory to optimize the performance of data accesses while using slow memory to accommodate data spilled from fast memory. While the existing research has demonstrated the effectiveness of various optimizations on page migration, it falls short of addressing a fundamental question: Is exclu- sive memory tiering, in which a page is either present in fast memory or slow memory, but not both simultaneously, the optimal strategy for tiered memory management?

## OSDI25

### 070. Achieving Low-Latency Graph-Based Vector Search via Aligning Best-First Search Algorithm with SSD

**会议**：OSDI25　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Achieving_Low_Latency_Graph_Based_Vector_Search_via_Aligning_Best_First_Search_Algorithm_with_SSD.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-guo.pdf)

**摘要级核心内容**：We propose PipeANN, an on-disk graph-based approximate nearest neighbor search (ANNS) system, which significantly bridges the latency gap with in-memory ones. We achieve this by aligning the best-first search algorithm with SSD character- istics, avoiding strict compute-I/O order across search steps. Experiments show that PipeANN has 1.14×–2.02×search latency compared to in-memory Vamana, and 35.0% of the latency of on-disk DiskANN in billion-scale datasets, without sacrificing search accuracy.

### 071. Fast and Synchronous Crash Consistency with Metadata Write-Once File System

**会议**：OSDI25　|　**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Fast_and_Synchronous_Crash_Consistency_with_Metadata_Write_Once_File_System.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-pan.pdf)

**摘要级核心内容**：Low-latency persistent memory (PM) encourages ﬁle sys- tems to pursue synchronous crash consistency. However, ex- isting crash consistency approaches, such as journaling and log structure ﬁle system, incur many small, random, and or- dered metadata I/Os, failing to exploit PM I/O potential. We propose a new ﬁle system model called metadata write-once ﬁle system (WOFS) to achieve fast and synchronous crash consistency. The key idea is to generate speciﬁc metadata for each ﬁle operation as a checksum-protected package and write it once with a single ordering point.

### 072. Kamino: Efficient VM Allocation at Scale with Latency-Driven Cache-Aware Scheduling

**会议**：OSDI25　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Kamino_Efficient_VM_Allocation_at_Scale_with_Latency_Driven_Cache_Aware_Scheduling.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-domingo.pdf)

**摘要级核心内容**：In virtual machine (VM) allocation systems, caching repeti- tive and similar VM allocation requests and associated reso- lution rules is crucial for reducing computational costs and meeting strict latency requirements. While modern allocation systems distribute requests among multiple allocator agents and use caching to improve performance, current schedulers often neglect the cache state and latency considerations when assigning each new request to an agent. Due to the high variance in costs of cache hits and misses and the associ- ated processing overheads of updating the caches, simple load-balancing and cache-aware mechanisms result in high latencies. We introduce Kamino, a high-performance, latency- driven and cache-aware request scheduling system aimed at minimizing end-to-end latencies.

### 073. Okapi: Decoupling Data Striping and Redundancy Grouping in Cluster File Systems

**会议**：OSDI25　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Okapi_Decoupling_Data_Striping_and_Redundancy_Grouping_in_Cluster_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-athlur.pdf)

**摘要级核心内容**：The Okapi cluster ﬁle system decouples how data is spread across disks (data striping) for IO efﬁciency from how data is erasure coded together (redundancy grouping) for durability. Existing systems couple these two mechanisms’ conﬁgura- tions, inducing signiﬁcant inefﬁciencies. Decoupling allows grouping to be conﬁgured based on reliability and space ef- ﬁciency goals, while simultaneously allowing striping to be conﬁgured based on performance goals. Decoupling also al- lows redundancy scheme changes from one EC scheme to another (e.g., to react to data temperature or disk failure rate changes) to occur without having to re-write data.

### 074. Scalio: Scaling up DPU-based JBOF Key-value Store with NVMe-oF Target Offload

**会议**：OSDI25　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Scalio_Scaling_up_DPU_based_JBOF_Key_value_Store_with_NVMe_oF_Target_Offload.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-sun.pdf)

**摘要级核心内容**：The rapid growth of data-intensive applications has created a demand for high-density storage systems. Data-Processing- Unit-based (DPU-based) Just a Bunch of Flash (JBOF) so- lutions provide an energy-efficient and cost-effective archi- tecture to meet this need. However, existing JBOF solutions struggle with scalability when handling an increasing number of attached SSDs, due to their heavy reliance on the DPU’s CPU for SSD I/O operations. In this paper, we introduce Scalio, a scalable disaggregated key-value store designed to address the limitations of current DPU-based JBOF systems.

### 075. Skybridge: Bounded Staleness for Distributed Caches

**会议**：OSDI25　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Skybridge_Bounded_Staleness_for_Distributed_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-lyerly.pdf)

**摘要级核心内容**：Meta Platforms Inc. is a social media company whose prod- ucts require high availability and low latency. Meta’s services run in multiple geographic locations around the world and use asynchronous replication to keep the numerous cached copies of the datastore in sync. This setup reduces consis- tency in order to meet availability and latency requirements. Eventual consistency due to asynchronous replication causes issues for Meta’s services, ranging from minor annoyances to product-breaking bugs.

### 076. Stripeless Data Placement for Erasure-Coded In-Memory Storage

**会议**：OSDI25　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2025/OSDI25_Stripeless_Data_Placement_for_Erasure_Coded_In_Memory_Storage.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi25-gao.pdf)

**摘要级核心内容**：Erasure coding plays a crucial role in distributed storage sys- tems to provide fault tolerance at a low storage cost. Con- ventional erasure coding schemes determine data placement based on stripes. However, placing data into stripes can incur non-negligible performance overheads that will manifest in emerging fast in-memory storage systems, making conven- tional erasure coding schemes suboptimal in such scenarios. Aiming to eliminate such overheads, we present Nos, a stripeless placement scheme for erasure-coded in-memory storage.

## OSDI26

### 077. DPA-Store: An Ordered Network Data Path Key-Value Store

**会议**：OSDI26　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_DPA_Store_An_Ordered_Network_Data_Path_Key_Value_Store.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-schimmelpfennig.pdf)

**摘要级核心内容**：Remote in-memory key–value (KV) stores are fundamental to a wide range of applications, many of which depend on effi- cient range operations. However, existing designs fall short of simultaneously providing high performance, low complexity, and full range-query support. Host-based systems like REDIS and MEMCACHED are constrained by the kernel network stack and NIC–host interactions. Implementations of hash-based structures that bypass the OS kernel or serve directly from SmartNICs demonstrate upper performance limits but can- not support range queries.

### 078. DeLFS: A Decentralized Log-Structured File System for Manycores

**会议**：OSDI26　|　**页数**：16　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_DeLFS_A_Decentralized_Log_Structured_File_System_for_Manycores.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-ahn.pdf)

**摘要级核心内容**：This paper introduces DeLFS, a novel decentralized log- structured file system (LFS) designed for manycore scalability. DeLFS decentralizes metadata/data organization and manage- ment with an LFS-aware decentralized locking scheme that distributes lock ownership to eliminate global contention. In addition, DeLFS disentangles the critical path from the de- ferrable path to further increase concurrency. We implement DeLFS with three techniques in the Linux kernel and evalu- ate it on a 128-core machine.

### 079. ECHO: Efficient KV Cache Offloading with Lossless Prefetching for Serving Native Sparse Attention LLMs

**会议**：OSDI26　|　**页数**：22　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_ECHO_Efficient_KV_Cache_Offloading_with_Lossless_Prefetching_for_Serving_Native_Sparse_Attention_LLMs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf)

**摘要级核心内容**：Native sparse attention has emerged as a promising approach for efficient long-context LLM inference without compro- mising accuracy. While it significantly reduces the attention computation and KV cache access costs, the KV cache size exhibits steeper linear growth with the context length. As a re- sult, GPU HBM capacity becomes the bottleneck, limiting the concurrency of long-context requests and leading to poor hard- ware utilization and low generation throughput. We introduce ECHO, a serving system designed for native sparse-attention LLMs that employs KV cache offloading to overcome GPU HBM capacity limits.

### 080. Espresso: Constructing Cost-Efficient CXL JBOF via Inter-SSD Computing Resource Sharing

**会议**：OSDI26　|　**页数**：21　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Espresso_Constructing_Cost_Efficient_CXL_JBOF_via_Inter_SSD_Computing_Resource_Sharing.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-yi.pdf)

**摘要级核心内容**：Enterprise SSDs integrate substantial computing resources (e.g., ARM processor and onboard DRAM) to handle I/O bursts. However, these resources signiﬁcantly raise SSD mon- etary cost and suffer severely underutilized in JBOF deploy- ments due to the sporadic nature of I/O bursts. In this paper, we presentEspresso, a cost-efﬁcient JBOF design that pro- visions only moderate computing resources per SSD at low monetary cost, while delivering demanded I/O performance through efﬁcient inter-SSD resource sharing. Speciﬁcally, Espresso ﬁrst disaggregates SSD architecture into function- ally distinct components, enabling ﬁne-grained SSD internal resource management.

### 081. Learning-Augmented Heuristics: Simple Yet Smart, Robust and Interpretable Cache Eviction

**会议**：OSDI26　|　**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Learning_Augmented_Heuristics_Simple_Yet_Smart_Robust_and_Interpretable_Cache_Eviction.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-xia.pdf)

**摘要级核心内容**：Caching is widely used across the system stack to improve per- formance and efficiency, with eviction algorithms at its core. Existing cache eviction policies fall into two broad categories: static heuristics (e.g., 2Q, S3-FIFO) and smart algorithms (e.g., ARC, LRB). Smart caches can adapt to workloads and have the potential to achieve higher efficiency and robustness than static heuristics. However, we find that existing smart caches suffer from objective mismatches and instability.

### 082. MAC: Metadata Acceleration for Sustainable Performance in Big-Data Systems with CXL DRAM

**会议**：OSDI26　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_MAC_Metadata_Acceleration_for_Sustainable_Performance_in_Big_Data_Systems_with_CXL_DRAM.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-lee.pdf)

**摘要级核心内容**：Compute Express Link (CXL) DRAM has emerged as a promisingsolutiontoaddressthecapacityconstraintsofcon- ventional systems using DDR DRAM. By decoupling mem- ory expansion from the DDR interface generation imposed by the host CPU’s memory controller, CXL DRAM allows cost-effective scaling of system memory capacity. However, as memory capacity grows, memory management metadata can become too large to fit entirely in DDR DRAM, neces- sitating that part or all of it to be placed in CXL DRAM. Moreover,sincetheOSviewsCXLDRAMasaCPU-lessre- mote node, the host CPU manages metadata in CXL DRAM, thereby increasing metadata management latency.

### 083. Merlin: An Efficient Adaptive Cache Eviction Algorithm via Fine-Grained Characterization

**会议**：OSDI26　|　**页数**：18　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Merlin_An_Efficient_Adaptive_Cache_Eviction_Algorithm_via_Fine_Grained_Characterization.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-li-liujia.pdf)

**摘要级核心内容**：The diverse and complex modern workloads pose a major challenge for cache to remain effective across all scenarios, degrading the performance of critical systems such as web caches. Adaptive cache eviction algorithms promise to ad- dress this challenge by observing access patterns and adjust- ing their behavior accordingly. However, existing ones fail this promise, even underperforming static policies. Our anal- ysis shows that this is because they adapt only to a few typical patterns, incurring poor performance on others.

### 084. No Buffer, No Bottleneck: Efficient Zero-Copy KV Cache Offloading for Long-Context LLMs

**会议**：OSDI26　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_No_Buffer_No_Bottleneck_Efficient_Zero_Copy_KV_Cache_Offloading_for_Long_Context_LLMs.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-luo.pdf)

**摘要级核心内容**：Long-context large language models (LLMs) store computed attention key and value (KV) matrices from previous decod- ing steps to avoid full-sequence recomputation. While this reuse reduces computation, the KV cache grows linearly with sequence length, exerting significant pressure on GPU mem- ory capacity. Existing offloading stores KV blocks in CPU memory but requires extra GPU buffers, wasting GPU mem- ory and doubling CPU–GPU transfers, which creates capacity and bandwidth bottlenecks. We present DirectKV , to our knowledge, the first zero- copy KV cache offloading system for modern heterogeneous CPU–GPU platforms such as NVIDIA GH200/GB200 with high-bandwidth NVLink-C2C interconnects.

### 085. OBASE: Object-Based Address-Space Engineering to Improve Memory Tiering

**会议**：OSDI26　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_OBASE_Object_Based_Address_Space_Engineering_to_Improve_Memory_Tiering.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-banakar.pdf)

**摘要级核心内容**：Hardware and OS mechanisms for memory tiering are widely deployed, yet datacenters still overprovision DRAM. The root cause ishotness fragmentation: allocators place objects by size rather than access pattern, so hot and cold objects become interleaved within the same pages. A single hot object marks its page as active, trapping surrounding cold data in expen- sive DRAM. Our analysis of Google datacenter workloads shows that up to 97% of the bytes in active pages are cold and unreclaimable.

### 086. Oxbow: A Coordinated Architecture for Multi-Component File Systems

**会议**：OSDI26　|　**页数**：19　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Oxbow_A_Coordinated_Architecture_for_Multi_Component_File_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-kim-jongyul.pdf)

**摘要级核心内容**：Fast storage hardware and computational SSDs have outpaced the traditional kernel-centric or kernel-bypass file system de- signs, fragmenting modern storage stacks across library file systems, kernel subsystems, and in-device file systems. Each architecture offers only a subset of desired properties: user- level designs deliver low latency but lose kernel services and isolation, kernel file systems retain rich functionality but be- come CPU-bound and slow, and device-resident logic reduces host load but suffers from PCIe latency and wimpy processors. This paper presents Oxbow, a coordinated storage architec- ture that composes kernel, user-space, and device components to achieve all four goals simultaneously: high performance, strong kernel interoperability, low CPU consumption, and fast development velocity. Oxbow combines a kernel-based read path with a kernel-bypassing write path, shared-ownership metadata, and Split Journaling, a host–device journaling mech- anism that decouples fsync from background commits using staging areas and DMA-based snapshots.

### 087. Timelock Drive: Isolated Time-Based Defense for Storage Systems

**会议**：OSDI26　|　**页数**：17　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_Timelock_Drive_Isolated_Time_Based_Defense_for_Storage_Systems.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-rosenblum.pdf)

**摘要级核心内容**：Data is one of the most critical assets for organizations and individuals, yet its integrity is increasingly threatened by ransomware, data tampering, sabotage, and intentional data vandalism. While most organizations rely on backups, backups themselves are also vulnerable. Even a fully secure software system may be insufficient, as nearly two-thirds of attacks exploit human errors to steal access credentials. We present Timelock Drive (TD), which allows users to timelock a physical disk block for a duration during which the stored data cannot be modified by anyone, including cre- dentialed users.

### 088. WriteGuards: Distributed Storage Support for Strongly Consistent Caches

**会议**：OSDI26　|　**页数**：20　|　[本地 PDF](<OSDI-2021-2026/2026/OSDI26_WriteGuards_Distributed_Storage_Support_for_Strongly_Consistent_Caches.pdf>)　|　[官方 PDF](https://www.usenix.org/system/files/osdi26-mao-ziming-writeguards.pdf)

**摘要级核心内容**：This paper presents a set of in-process and remote distributed caches for datacenter environments, CLINKand CRINKrespec- tively, that provide linearizable reads entirely from memory without contacting storage. These caches remain loosely cou- pled to the storage layer and achieve high performance, scale, and availability by cooperating with auto-sharders and by track- ing consistency metadata at the granularity of key ranges rather than individual keys. To our knowledge, CLINKis the first dis- tributed linked cache that delivers scalable, linearizable reads from memory while remaining loosely coupled with storage. At the heart of these caches is a lightweight storage primitive calledWriteGuardsthat can be easily added to a distributed store.

---

## 使用边界

- 本页保留摘要证据，未将摘要未披露的性能数字、生产部署和因果关系自行补全。
- 需要中文深度逐篇解读时，建议优先从 OSDI/NSDI/ATC 中与当前 HDFS 源码最相关的 EC、文件系统、SSD、元数据和升级测试论文开始。
