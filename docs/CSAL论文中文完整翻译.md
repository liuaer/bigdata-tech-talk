# CSAL：面向云的新一代本地盘

> **完整中文翻译**  
> 原文：*CSAL: the Next-Gen Local Disks for the Cloud*  
> 会议：19th European Conference on Computer Systems（EuroSys 2024），pp. 608–623  
> 作者：Yanbo Zhou、Erci Xu、Li Zhang、Kapil Karkra、Mariusz Barczak、Wayne Gao、Wojciech Malikowski、Mateusz Kozlowski、Łukasz Łasek、Ruiming Lu、Feng Yang、Lilong Huang、Xiaolu Zhang、Keqiang Niu、Jiaji Zhu、Jiesheng Wu  
> 单位：阿里巴巴集团（Alibaba Group）；Solidigm  
> DOI：[10.1145/3627703.3629566](https://doi.org/10.1145/3627703.3629566)  
> 原文 PDF：[EuroSys_2024_CSAL_The_Next_Gen_Local_Disks_for_the_Cloud.pdf](<../papers/acm/EuroSys/2024/EuroSys_2024_CSAL_The_Next_Gen_Local_Disks_for_the_Cloud.pdf>)  
> 说明：本文完整翻译论文正文、图表题注、表格、结论、致谢、附录与参考文献条目；正文中的图使用论文原始高清示意图，参考文献按学术惯例保留英文。

## 论文信息

- **会议：** EuroSys ’24，2024 年 4 月 22–25 日，希腊雅典
- **页码：** 608–623（16 页）
- **通讯作者：** Erci Xu（erc.xec@alibaba-inc.com）
- **研究机构：** 阿里巴巴集团；Solidigm
- **关键词：** NAND Flash、缓存、云存储

## 版权与 ACM 引用格式

**版权许可声明（中文说明）。** ACM 允许为个人或课堂使用免费复制本文全部或部分内容，前提是复制件不用于营利或商业目的，并保留本声明及首页完整引用信息。本文中由非 ACM 所有的组件版权仍受保护；允许在注明出处的前提下引用摘要。其他复制、再发布、上传服务器或分发给邮件列表，需要事先获得具体许可和/或支付费用；许可申请请联系 <permissions@acm.org>。

> **原文版权声明：** Permission to make digital or hard copies of all or part of this work for personal or classroom use is granted without fee provided that copies are not made or distributed for profit or commercial advantage and that copies bear this notice and the full citation on the first page. Copyrights for components of this work owned by others than ACM must be honored. Abstracting with credit is permitted. To copy otherwise, or republish, to post on servers or to redistribute to lists, requires prior specific permission and/or a fee. Request permissions from permissions@acm.org.
>
> EuroSys ’24, April 22–25, 2024, Athens, Greece. © 2024 Association for Computing Machinery. ACM ISBN 979-8-4007-0437-6/24/04...\$15.00. <https://doi.org/10.1145/3627703.3629566>

**ACM Reference Format（原文）：**

> Yanbo Zhou, Erci Xu, Li Zhang, Kapil Karkra, Mariusz Barczak, Wayne Gao, Wojciech Malikowski, Mateusz Kozlowski, Łukasz Łasek, Ruiming Lu, Feng Yang, Lilong Huang, Xiaolu Zhang, Keqiang Niu, Jiaji Zhu, Jiesheng Wu. 2024. CSAL: the Next-Gen Local Disks for the Cloud. In European Conference on Computer Systems (EuroSys ’24), April 22–25, 2024, Athens, Greece. ACM, New York, NY, USA, 16 pages. <https://doi.org/10.1145/3627703.3629566>

---

## 摘要

云本地盘（cloud local disk）凭借可接受的价格和高性能而颇具吸引力。近来 CPU 的进步促使云厂商进一步复用计算资源，以服务更多用户。然而，这类方案受到每台服务器所能提供的云本地盘数量有限的制约，因为底层存储设备要么容量大但速度慢（例如 HDD），要么速度快但容量小（例如 NVMe SSD）。本文探索利用高容量、基于四层单元（Quad-Level Cell，QLC）的 SSD 作为云本地盘的可能性。然而，三次初步但未成功的尝试表明，QLC SSD 无法简单地作为直接替换方案使用。其根本原因是两级写放大：一级来自以 Indirection Unit 为粒度的设备级地址映射，另一级来自 NAND 级垃圾回收。

基于这些经验教训，我们提出 CSAL，即阿里巴巴云的新一代本地盘。CSAL 使用高性能 SSD 作为写缓冲，并使用大容量 QLC SSD 进行持久化。借助两级逻辑到物理（Logical-to-Physical，L2P）地址映射表，CSAL 实现了细粒度（4KB）数据访问，并显著缓解了两级写放大。结果表明，CSAL 始终凭借更优的性能胜出，在微基准测试、应用测试和部署测试中，相较次优方案分别实现了最高 2.22 倍、1.82 倍和 2.03 倍的加速。截至目前，我们已在数千台服务器上部署 CSAL，并将 CSAL 向公众开源。

**CCS 概念：** • 计算机系统组织 → 二级存储组织；• 信息系统 → 分层存储管理；基于云的存储。

**关键词：** NAND Flash、缓存、云存储。

*通讯作者：erc.xec@alibaba-inc.com

## 1 引言

云本地盘是一项受欢迎的服务（例如 AWS I3[13, 14]、Azure Lsv3 [15, 16]、阿里云 I3 [20]），其原因在于性能和可接受的价格。在云本地盘中，物理存储设备直接连接到计算服务器，并作为块设备虚拟化给虚拟机（VM）。在这种设置下，一个计算节点受其有限的计算和存储资源约束，只能提供数量有限的 VM（也称为 ECS 实例）。

近来，CPU 性能一直快速增长。例如，从 Intel 的 Cooper Lake [23] 到 Sapphire Rapids [42]，CPU 核心数量已经翻倍。与此同时，单核效率也显著提升 [23, 42, 43, 55]。不断增强的算力促使人们进一步复用资源，并在每台服务器上容纳更多实例。然而，这一想法受到存储设备发展的制约。一方面，尽管 HDD 厂商持续向市场供应高密度驱动器（例如 Seagate 和 Western Digital 发布了 20TB 和 22TB HDD [24, 31]），但单块 HDD 的带宽仍约为 250MB/s。因此，每 TB 对应的性能实际上有所下降，进而阻碍本地盘在提升容量的同时维持相同的服务等级目标（Service Level Objectives，SLO）。另一方面，高性能的存储级内存（Storage Class Memory，SCM）SSD，例如 Samsung Z-NAND SSD [48]、Intel Optane SSD [6]、Solidigm SLC SSD [53] 和 KIOXIA XL-Flash SSD [34]，能够提供有竞争力的性能，但存储容量可能有限，成本也高得多 [22]。

打破这一困境的一种直观方法是采用新兴的 QLC SSD [26, 32, 39, 40, 50] 作为本地盘。得益于其高密度（比 SLC 高 4 倍）和低成本（不到 SLC 的 1/4），QLC SSD 能以可接受的成本为我们提供大容量。沿着这一方向，我们基于现有技术进行了三次初步尝试，包括将 QLC SSD 作为直接替换方案、使用高性能 SSD（HP-SSD）构建分层系统（即 Open-CAS [8]），以及使用内核设备映射器 dm-zoned [4]。

然而，这三次尝试均未能达到预期性能。经过分析，我们得出结论：根本原因在于两级写放大。第一，QLC SSD 采用粗粒度的逻辑到物理（L2P）映射（例如 Intel P5316 QLC SSD 中采用 64KB 的 Indirection Unit [21, 26, 28, 51]）。64KB 远大于传统 NVMe SSD 中 4KB 的 L2P 表项，因此会造成很高的设备级写放大（即 4KB 逻辑写入变成 64KB NAND 写入）。第二，使用 Flash Translation Layer（FTL）管理 QLC 内部的地址映射，也会在垃圾回收过程中导致严重的 NAND 级写放大，因为寿命不同的数据此时被混合在一起 [17]。

基于我们获得的经验教训，我们提出 CSAL，即阿里巴巴云的新一代云本地盘。CSAL 使用约 3GB DRAM 保存内存数据结构，将一块 HP-SSD 作为写缓冲管理，并使用大容量、支持 Zoned Namespace（ZNS）的 QLC SSD 进行持久化。CSAL 有两个简单而有效的特性。第一，我们设计了两级 L2P 表，以实现细粒度（4KB）数据访问，从而缓解设备级写放大。第二，CSAL 执行周期性压缩（compaction），通过将冷数据聚合为大的顺序写入并写入底层 ZNS QLC SSD，来回收写缓冲空间。聚合按用户（即 VM）进行，因此能够尽最大努力降低 NAND 级写放大。

我们使用微基准测试（均匀分布和倾斜分布下的顺序/随机工作负载）、Aerospike 数据库和 RocksDB 上的端到端测试，以及 HDFS 集群上的现场级评估，将 CSAL 与备选方案（即 QLC SSD、Open-CAS 和 dm-zoned）进行了广泛对比。我们观察到，基于 CSAL 的解决方案提供了最高性能，并且在微基准测试、应用评估和现场部署中，相较次优方案分别实现了最高 2.22 倍、1.82 倍和 2.03 倍的加速。

这里，我们总结本文的贡献：

- 我们基于现有技术评估并分析了三种将高密度 QLC SSD 用作本地盘的潜在方案。我们还从探索中总结了三条经验，用于指导 CSAL 的设计。
- 我们提出 CSAL，即我们面向新一代云本地盘的方案，并详细描述其内存数据结构、盘上布局和关键流程。
- 我们在原始设备性能、写放大降低以及端到端应用方面，对 CSAL 和其他备选方案进行了广泛评估。
- 我们在跨越数千个节点的真实本地盘系统中部署了 CSAL，并通过将 CSAL 上游合入 SPDK^†（一个开源存储性能开发工具包）向公众发布了 CSAL 源代码。

^† https://github.com/spdk/spdk（详细用户指南见附录 §A）

![图 1](assets/CSAL/figure-01.png)

**图 1：** 本地盘架构。

在本文余下部分，我们首先介绍阿里巴巴云本地盘和 QLC SSD 的背景（§2）。然后，我们开展并分析三项动机研究（§3）。随后，我们介绍 CSAL 的设计（§4）和实现（§5）。最后，我们评估原型（§6），调研相关工作（§7），并总结我们的工作（§8）。

## 2 背景

### 2.1 云本地盘：（超越）现状

**概览。** 图 1 展示了阿里巴巴云本地盘的架构概览。主机将存储设备挂载为块设备。随后，逻辑卷管理器（Logical Volume Manager，LVM）进一步将一个或多个块设备封装为多个虚拟逻辑设备。VM 可以通过存储虚拟化技术（例如 vhost-user-blk [58] 和 vhost-NVMe [61]）订阅多个这样的虚拟逻辑设备，作为其本地盘。我们使用 Linux AIO [41] 访问 HDD（面向容量的本地盘），并使用 SPDK NVMe 驱动 [60] 访问 SSD（面向性能的本地盘）。本文关注面向容量的本地盘设计。

**资源粒度。** 云本地盘中的一种常见做法（例如 AWS [13, 14]、Azure [15, 16]、阿里云 [18, 19] 采用的做法）是：厂商将全部物理资源的一定比例（通常为八分之一）设为最小粒度。用户可以订阅一个或多个这样的比例份额作为一个实例。例如，最小的 AWS D3.xlarge 实例 [12] 拥有 4 个 vCPU、32GB 内存和 6TB 存储空间（由 3×2TB HDD 提供）；而最大的实例（规模大 8 倍）拥有 32 个 vCPU、256GB 内存和 48TB 空间（即 24×2TB HDD）。我们的硬件配置类似，也遵循这一惯例。采用固定组合的原因是避免因超额订阅而造成资源浪费。例如，如果我们允许一个 VM 占用全部 CPU 核心，但只占用一半内存和存储空间，那么即使其他资源（例如内存和磁盘）仍然可用，我们也无法容纳其他 VM。

**机会。** CPU 近来的进步——包括核心数量和单核处理能力（例如从 Cooper Lake 到 Emerald Rapids [23, 42, 43, 55]）——为我们进一步复用资源以服务更多用户提供了可能。例如，在算力翻倍后，我们应当能够在维持相同服务等级目标（Service Level Objectives，SLO）的同时容纳两倍的实例（例如允许以 1/16 作为最小粒度）。

| 指标 | SLC | MLC | TLC | QLC | HDD |
|---|---:|---:|---:|---:|---:|
| 容量（TB） | 0.6 | 1.2 | 6.4 | 23 | 22 |
| 读取（GB/s） | 7.2 | 7.0 | 6.8 | 6.0 | 0.26 |
| 写入（GB/s） | 6.1 | 5.2 | 4.2 | 2.5 | 0.26 |
| 随机读 IOPS（K） | 1500 | 1300 | 1000 | 800 | 0.24 |
| 随机写 IOPS（K） | 1350 | 800 | 150 | 5.7 | 0.46 |
| 耐久度（%） | 2000 | 1500 | 333 | 100 | - |
| 成本（%） | 400 | 200 | 133 | 100 | - |

**表 1：** 存储介质比较。对于 NAND SSD，数据由 Solidigm 提供 [52]。容量为当前商品化 SSD 的中位数；耐久度、密度和成本为归一化数值。HDD 数据来自 Western Digital [24]。

**挑战。** 增加内存可能很直接，但同时提升存储设备的性能和容量却具有挑战性。第一，如果继续使用 HDD，那么由于高容量 HDD 的出现（例如 Western Digital 的 22TB CMR（Conventional Magnetic Recording）HDD [24]），提升容量是可以实现的。虽然空间扩大到 4 倍（甚至更多），但这些 HDD 的带宽仍与早期型号相近（250MB/s）。因此，每 TB 带宽降至 25% 甚至更低，从而无法维持相同的服务等级目标（SLO）。相反，高性能 NVMe SSD 提供足够的吞吐量（读取 5–6GB/s，写入 2–2.5GB/s），但会受到容量限制，且每 TB 的资本支出（CapEx）高得多。请注意，为提高效率，我们物理服务器的尺寸（即机架单元）为 2U。因此，我们不能简单地通过安装更多驱动器来解决这一两难问题。

### 2.2 高密度 NAND Flash SSD

**特性。** 对于现成 SSD，NAND 密度已从 SLC（每单元 1 bit）逐步提升到 QLC（每单元 4 bit），而 PLC（每单元 5 bit）也正逐渐临近 [26, 32, 39, 40, 44, 50]。表 1 展示了基于不同 NAND 类型的 SSD 比较。基于 QLC 的 SSD 可以提供与高容量 HDD 相当的存储空间，同时提供高 10 倍的吞吐量（即写入 2.5GB/s、读取 6.0GB/s），因此是本地盘的一个有前景的候选方案。

**接口。** 目前，QLC SSD 有两类接口。第一，QLC SSD 可以作为通用块设备暴露，以处理块 I/O 请求，包括随机和顺序读/写。设备内的 Flash Translation Layer（FTL）执行逻辑到物理地址转换、垃圾回收和磨损均衡。另一种接口是 Zoned Namespace（ZNS）[17]，其中 SSD 将其内部空间格式化为多个面向主机的顺序 zone。在这种设置下，主机需要直接管理随机到顺序的转换，但可以避免接口税（interface tax）[17]。

## 3 初步尝试

QLC SSD 具有显著更高的吞吐量（写入最高 2.5 GB/s，约为 HDD 的 10 倍）和大容量（20TB 或更高），因此一块基于 QLC 的 SSD 可以替代至少 8 块 2TB HDD（我们的上一代本地盘），从而留出足够的余量来容纳更多实例。本节描述我们为启用 QLC SSD 所做的三次初步尝试。我们会强调这些方案的优缺点，并在本节末尾给出经验教训。

### 3.1 将 QLC SSD 作为直接替换方案

**实验设置。** 高得多的带宽促使我们将采用通用块接口的 QLC SSD 直接用作本地盘（图 2(b)），以替代当前方案中的 HDD（图 2(a)）。在这种情况下，主机可以通过 LVM 分区将一块大容量 QLC SSD 复用为多个逻辑设备。在阿里巴巴云本地盘的设置下，我们将该方案与 8 块独立的 2TB HDD 进行比较。具体而言，我们设置 8 个 VM，每个 VM 拥有 7 个 vCPU 核心和 28GB 内存。此外，我们在 VM 内使用 FIO 对随机写和顺序写性能进行基准测试，设置 8 个作业（即每个 VM 内的一个虚拟磁盘对应一个作业）和 128 的队列深度。

**评估结果。** 图 3 展示了随机写和顺序写场景下的性能比较。显然，在随机写工作负载中，QLC SSD 提供了相当（4KB 块大小）或更高（8–128KB）的性能。这符合预期，因为 HDD 在随机工作负载下可能遭受显著性能损失。令人意外的是，我们注意到在图 3(b) 中，HDD 保持了稳定吞吐量，而 QLC 的性能却相当差。

**性能分析。** 与厂商讨论后，我们得出结论：QLC SSD 性能不理想的原因是 NAND 级和设备级写放大。第一，NAND 的一个突出特性是“先擦除后写入”。对于 QLC NAND，超级块（super block）^* 的大小变得大得多（例如 Intel P5316 中为 67.4GB [51]）。因此，频繁的小写入会导致由垃圾回收触发的 NAND 级写放大显著增加。图 4(a) 列出了阿里巴巴云本地盘的块大小分布。我们可以看到，小块写入（例如 4KB–16KB）在本地盘中占比超过 60%。此外，图 4(b) 列出了在现场部署的非共享 TLC SSD（即每个应用独占一块 SSD）上，根据不同典型应用计算出的 NAND 级写放大（蓝色柱）。这四类应用的平均写放大为 2.3。然而，当这四个应用共享一块 QLC SSD 时，它们的平均写放大增至 3.8（橙色柱）。这是因为共享同一块大容量 QLC SSD 会引入额外写放大：应用的不同写入模式会导致来自不同用户、具有不同寿命的数据被存入同一个擦除块。

^* NAND Flash SSD 中的超级块是指来自不同 plane 的一组块，这些块被视为一个整体，用于擦除和编程等操作。

![图 2](assets/CSAL/figure-02.png)

**图 2：** 本地盘实例中启用 QLC SSD 的现有方案比较。

![图 3](assets/CSAL/figure-03.png)

**图 3：** 不同方案的性能。

![图 4](assets/CSAL/figure-04.png)

**图 4：** 真实工作负载观测。

第二，通用块接口 SSD 使用地址转换表，将逻辑块地址（Logical Block Address，LBA；即主机 LBA）映射到 NAND 上的物理块地址（PBA）。Flash Translation Layer（FTL）在片上 DRAM 中维护这张逻辑到物理（L2P）映射表。对于常见 NAND SSD，L2P 表中每个表项的大小（一些 SSD 厂商称之为“Indirection Unit”，IU [21]）通常为 4KB，以与主机操作系统页大小对齐。在 1TB 的 TLC SSD 中，L2P 映射表的典型大小可达 1GB。在基于 QLC 的 SSD 中，如果 IU 大小仍为 4KB，映射表总大小将增长到 16–32GB，这对片上内存而言过大，无法容纳。因此，当前基于 QLC 的 SSD 会设置更大的 Indirection Unit（例如我们的 Intel P5316 SSD 中为 64KB），以缩小映射表。

因此，为了满足对齐要求，QLC SSD 中的小写入会遭受设备级写放大和性能下降。图 5 展示了两个例子来说明这种影响。在图 5(a) 中，假设主机发出一个 4KB 更新请求。FTL 首先查询 L2P 表中的表项，并将对应的 64KB 数据读入片上 DRAM。更新完 4KB 后，SSD 控制器再将整个 64KB 刷回 NAND 介质，导致 16 倍的设备级放大。第二个例子如图 5(b) 所示：较大的写请求（例如 8KB）涉及更新两个 IU（即每个 IU 中更新 4KB），这意味着写入未按 IU 对齐。这种未对齐也会导致显著的设备级写放大（在我们的 8KB 示例中为 16 倍）。

![图 5](assets/CSAL/figure-05.png)

**图 5：** 64KB Indirection Unit 下的非最优写入。实线表示数据流；虚线表示数据索引。

**耐久度影响。** 除性能影响外，两级写放大还带来另一个重要问题：耐久度影响。正如表 1 所介绍，向一个 NAND 单元中塞入更多 bit 的一个副作用是寿命缩短（即允许的 Program/Erase 周期数减少）[30]。不幸的是，上述双重写放大以及本地盘的大规模工作负载进一步加剧了这一问题，导致 QLC SSD 提前退役。在我们的案例中，15.36TB QLC SSD（即 Intel P5316）在优化写入（例如 64KB、IU 对齐的顺序写入）下提供 5 年、1.83 Drive Writes Per Day 的质保，这意味着该 SSD 可在五年内每天承受 28.78TB（15.36TB×1.83）的写入量。请注意，28.78TB 可以直接视为 NAND 写入量，因为在 64KB、IU 对齐的顺序写入下，不存在 NAND 级或设备级写放大。

图 4(a) 和表 2 分别列出了 ECS 实例上的写入大小分布和每日写入量。此外，FTL 报告称，在现场部署中，由 TLC SSD 支撑的本地盘平均 NAND 级写放大为 2.2。因此，我们可以计算由 QLC SSD 支撑的本地盘上实际的每日 NAND 写入量。例如，4KB 写入的写放大因子（Write Amplification Factor，WAF）为 35.2（即 16×2.2，设备级写放大乘以 NAND 级写放大），因此会膨胀为 140.8KB 的 NAND 写入。在表 2 最右列中，我们列出了根据 WAF 和图 4(a) 中真实数据块大小分布校准后的相应 NAND 写入量。我们可以看到，对于每天每块盘的 NAND 写入量最多为 28.94TB（约等于 QLC 每天可承受的 NAND 写入量）的 75% 租户，QLC SSD 可以使用 5 年。然而，其余 25% 的租户会产生大量 NAND 写入，超出 QLC SSD 的耐久度。若直接采用 QLC SSD，为了满足 99.9% 的租户，QLC SSD 必须每天承受 51.76TB 的 NAND 写入。请注意，这仍然是低估，因为我们使用的是来自 TLC SSD 的 NAND 级 WAF 进行计算。此外，如果我们用一块 QLC SSD 替代多块 HDD（例如本示例中的 8 块），该 QLC SSD 将不得不承受更多写入。

| 分位数 | 逻辑写入量（TB） | NAND 写入量（TB） |
|---|---:|---:|
| p50 | 1.23 | 25.07 |
| p75 | 1.42 | 28.94 |
| p90 | 1.58 | 32.20 |
| p99 | 2.20 | 44.84 |
| p999 | 2.54 | 51.76 |
| p100 | 2.94 | 59.92 |

**表 2：** ECS 实例的 8×2TB 本地盘上每日写入量分布。

### 3.2 写回缓存

**实验设置。** 另一种方案是使用写回缓存来吸收小写入，从而降低写放大。为确保数据持久性，我们使用一块 800GB 高性能 SSD（HP-SSD，Intel P5800X [6]）作为缓存。我们使用 Open-CAS [8] 构建基于 LRU 的缓存，缓存行粒度为 64KB，以与 QLC SSD 的 64KB Indirection Unit 对齐（见图 2(c)）。我们复用上一实验的环境，并使用 FIO 重新运行相同的工作负载。

**评估结果。** 图 3 表明，加入缓存显著改善了随机写性能，因为频繁的小随机写被缓存吸收（即写命中）并合并。就顺序写而言，虽然我们观察到小块写入的性能相较单一 QLC 方案有所改善，但其吞吐量仍落后于传统 HDD。请注意，这种性能差距在多种缓存淘汰策略（例如 LRU、LFU）和不同缓存行粒度（例如 32K、64K 和 128K）下都持续存在。因此，插入缓存层仍未能达到我们的目标。

**性能分析。** 采用写回缓存的主要理由是：在缓存层中吸收用户写入，并将指向同一 IU（即缓存行）的小写入合并，从而同时降低 NAND 级和设备级写放大。如果写回缓存的容量足够大（即大于底层 QLC SSD 的总容量），我们可以简单地强制缓存仅在缓存行写满（即全部 64KB 都已更新）时才写回，从而获得等于 1 的设备级 WAF。显然，由于 HP-SSD 成本高昂且容量有限，这种方案并不实际。因此，我们需要周期性刷新缓存，从而产生可观的设备级写放大和性能损失。

### 3.3 基于 ZNS 的方案

**实验设置。** 从之前的实验中，我们注意到限制 QLC SSD 性能的主要瓶颈是 L2P 表的 Indirection Unit 大小。现在，借助 Zoned Namespace（ZNS）支持，我们能够通过在主机中管理映射来解除这一约束。此外，ZNS SSD 提供 zone 化布局，可将不同写入流路由到相互隔离的擦除块（即 zone），从而使主机能够执行感知租户/工作负载的分配，以降低 NAND 级写放大。

目前，Linux 提供了一个名为 dm-zoned [4] 的设备映射器，用于在保持随机写接口的同时采用 Zoned 存储设备。遗憾的是，基于 ZNS 的 QLC SSD 仍不易获得，因此我们使用一块 Western Digital 的 ZNS TLC SSD [7] 构建原型。图 2(d) 概述了其架构：dm-zoned 将 zone 分为两部分，包括一系列随机 zone（由 HP-SSD 支撑）和一系列顺序 zone（由 ZNS SSD 支撑）。此外，dm-zoned 在主机内存中维护一张映射表，将逻辑块地址转换为 zone 中的位置。在这种设置下，所有顺序写入将直接路由到顺序 zone，而随机写入首先被分配到随机 zone，然后以批量方式（即整个 zone）迁移到顺序 zone。

**评估结果。** 在图 3 中我们可以看到，在顺序写情况下，dm-zoned 方案始终比 QLC SSD 更快。与写回缓存相比，dm-zoned 在小写入（即 4–16KB）上的吞吐量更低，在 32KB 上几乎相同，但最终在大写入（即 64–128KB）上以 13.72%–62.20% 的加速超过基于缓存的方案。原因在于，小的顺序写入会在写回缓存中被合并；但对于大写入，直接将其追加到顺序 zone 可以避免支付接口开销并提升性能。与此形成鲜明对比的是，在随机写场景中，dm-zoned 方案缓慢爬行，平均吞吐量仅为 10MB/s。

**性能分析。** 现在，我们进一步分析 dm-zoned 性能背后的根本原因。在实践中，dm-zoned 依赖随机 zone 来分配随机写入。由于 HP-SSD 容量有限，随机 zone 很快会耗尽，因此需要 dm-zoned 通过将数据从随机 zone 迁移到 ZNS SSD 中的顺序 zone 来回收空间。请注意，dm-zoned 当前设计强制采用“一对一”策略，即整个随机 zone 会被迁移到一个顺序 zone，空白区域会用零填充。在高压力工作负载下，dm-zoned 会持续忙于迁移数据，从而导致巨大的性能损失。dm-zoned 社区已确认我们的分析，并表示当前面向顺序密集写入的叠瓦式磁记录（Shingled Magnetic Recording，SMR）HDD 所设计的 dm-zoned，仅为随机密集写入提供“实验性”支持。

### 3.4 经验教训

我们的三次初步尝试未能实现将其作为下一代本地盘的目标。尽管如此，我们获得了以下经验，用于指导设计。

- 两级（即 NAND 级/设备级）写放大会显著影响基于 QLC 的 SSD 的效率和耐久度。
- ZNS 接口允许主机执行感知工作负载的分配（即按 zone 分离热/冷数据），从而缓解 NAND 级写放大。
- 基于 ZNS 的方案（例如 dm-zoned）可能因地址管理粒度较大（即 zone）而在随机写上引发严重性能惩罚。

## 4 设计

本节将详细说明并讨论 CSAL 的设计。我们先介绍核心思想，然后给出架构与数据布局，最后梳理 CSAL 中的关键流程。

### 4.1 设计概览

**核心思想。** CSAL 采用两个直接明了的设计思想：使用页表实现细粒度（即 4KB）的逻辑地址到物理地址转换，以及使用高性能 SSD（HP-SSD）作为日志结构写缓冲。首先，CSAL 构建一个两级映射表。该表以 4KB 为粒度，索引为主机 LBA，每个表项包含对应的 PBA。受内存容量限制，CSAL 不会把整个表都保存在内存中，而是将顶层表常驻主机 DRAM，并根据 LRU 策略在内存与高性能 SSD（HP-SSD）之间换入换出部分二级表（即页）。其次，CSAL 将所有到达的写请求（随机或顺序）都作为只追加写路由到 HP-SSD，随后通过具备工作负载感知能力的 compaction，周期性地聚合数据并将其刷写到下层 QLC SSD 的 zone 中。

**收益。** CSAL 设计的优势体现在两个方面。第一，以 4KB 粒度直接将 LBA 映射到 PBA，可以缓解设备级写放大；同时，借助采用 LRU 策略的两级页表，DRAM 占用仍保持可控。第二，CSAL 在 HP-SSD 中将生命周期相近的数据（即来自同一用户的数据）归组，再以 zone 为粒度（本文场景中为 1GB）刷写到 QLC SSD，从而降低 NAND 级写放大。

![图 6](assets/CSAL/figure-06.png)

**图 6：** CSAL 架构概览。

**架构。** 从高层看，图 6 展示了 CSAL 的架构，包括内存、高性能 SSD（HP-SSD）和 ZNS QLC SSD。注意，每个 CSAL 系统都包含一段长度可配置的内存空间（默认为 3GB）、一块高性能 SSD 和一块 QLC SSD。内存保存 L2P 表，其中包括完整的一级表以及部分二级表。高性能 SSD 保存完整的两级 L2P 映射表和写缓冲。CSAL 将写缓冲组织为一系列日志（即 data chunk）。每个 data chunk 由多个 4KB 数据段组成，每个数据段都带有自己的元数据（作为 64B padding）。QLC SSD 由多个固定大小、只允许追加的 zone 组成，每个 zone 的格式与 HP-SSD 中的 chunk 相同。我们将在 §4.2 中进一步说明上述结构的详细布局。注意，基于 QLC 的 ZNS SSD 目前可能尚不易获得。作为替代，可以使用多块 TLC ZNS SSD，或使用通过 SPDK zoned block device 进行 ZNS 模拟的标准 QLC SSD。

**流程。** CSAL 有三类主要写流程，包括用户写、data compaction 和垃圾回收。首先，当用户（即 VM）发出写请求时，CSAL 将数据打包为一系列 4KB 数据段和 64B 元数据 padding，然后将它们追加到 HP-SSD 中当前 chunk 的末尾。接着，CSAL 更新内存中的 L2P 表，并向客户端返回“write_success”。CSAL 会周期性地执行 compaction；该流程根据工作负载信息合并有效数据段（数据段在更新或删除后可能已经失效），将它们以较大的 128KB 顺序写刷写到 QLC SSD，并更新 L2P 表。当 QLC SSD 上的可用空间不足时，CSAL 会在 QLC SSD 中执行垃圾回收，并相应更新 L2P 表。客户端读流程则很直接：通过 L2P 表定位 PBA，再从相应的高性能 SSD 和/或 QLC SSD 读取数据。我们将在 §4.3 中详细讨论这些流程。

**关键挑战。** 在设计讨论和测试运行中，我们认识到 CSAL 的一个主要挑战是崩溃一致性。任意时刻，一个 LBA 地址都可能被三类写流程同时触及，即客户端写、compaction 和 GC。我们将在 §4.4 中讨论不同场景及相应的解决方案。

### 4.2 数据结构与布局

**L2P 表。** 图 7(a) 展示了 L2P 表的设计。每个表项的索引是 4KB 主机 LBA，内容是设备（HP-SSD 或 QLC SSD）上对应的 4KB PBA，从而实现从主机地址到设备地址的直接映射。对于 16TB 地址空间（高性能 SSD 提供 730GB，QLC SSD 提供 15.36TB），LBA 和 PBA 均为 32 位。CSAL 采用两级表设计，将每 1K 个表项（每项 4 Byte）组织为一个 4KB 页。因此，为了定位一个到达 I/O 的 PBA，CSAL 首先通过 `LBA / page_size` 找到页，然后通过计算页内偏移（即 `LBA % page_size`）确定表项。实践中，CSAL 只在内存中保存页表本身（约 32MB），并使用另外 2GB DRAM 缓存最近访问过的页。我们将在 §4.4 中进一步讨论如何保障 L2P 表的崩溃一致性。

**内存布局。** 图 7(b) 展示了 CSAL 的内存布局。除页表和页缓存外，CSAL 还维护一个 Sequential ID（SID）、chunk/zone 状态以及空闲 chunk/zone 列表。回顾一下，chunk 和 zone 都是只允许追加且大小相同（本文场景中为 1GB），区别仅在于 chunk 位于 HP-SSD，而 zone 是 QLC SSD 的基本单位。下面介绍各组件的功能。

- **SID。** SID 是一个 8 Byte、从 0 开始单调递增的 Universally Unique IDentifier（UUID）。打开新的 chunk/zone 时，SID 会加一，并分配给该 chunk/zone。CSAL 使用 SID 解决 LBA 冲突（详细用法见 §4.4）。
- **Chunk/Zone 状态。** 内存记录每个 zone/chunk 的状态，包括其 SID、状态（例如 opened、closed 或 free）、chunk/zone ID，以及指向追加位置的写指针。CSAL 还维护一个 bitmap，用于反映 chunk/zone 内每个 4KB 单元（称为一个 block）是否有效（即是否 stale）。
- **空闲 Chunk/Zone 列表。** CSAL 维护当前空闲 chunk 和 zone 的列表，以免在分配时扫描 chunk/zone 状态。
- **P2L。** CSAL 还构建物理地址到逻辑地址的映射，以加速 compaction。注意，在 DRAM 中，CSAL 只维护当前打开 chunk/zone 的 P2L。chunk/zone 关闭后，相应的 P2L 会被刷写到 SSD，并从内存中释放（详细用法见 §4.3）。

**盘上布局。** 图 7(c) 展示了高性能 SSD 布局的两个部分：元数据区和数据区。元数据区主要用于持久化内存数据结构，其中包括最近同步的 SID、chunk/zone 状态以及完整的两级 L2P 表。CSAL 将数据区组织为一系列 chunk。每个 chunk 又包含多组一个 4KB block（存放数据）和一个 64B padding（存放元数据，包括 SID 和 LBA）。同一时间只有一个 chunk 处于打开状态并接收写入。注意，CSAL 利用 Variable Sector Size（VSS）支持来启用 64B padding。对于不具备这种能力的驱动器，CSAL 可以简单地将这些 padding 合并为单独的数据 block。QLC SSD 的盘上布局与高性能 SSD 相同，区别在于 QLC SSD 只有数据区，并且会打开两个 zone：一个供 compaction 使用，另一个供垃圾回收使用。

![图 7](assets/CSAL/figure-07.png)

**图 7：** CSAL 数据结构与布局。

### 4.3 控制流与数据流

**读。** CSAL 处理读请求的过程很直接。首先，CSAL 通过 `LBA / 4KB`（即 `page_size`）定位页。如果目标页尚未加载到内存，CSAL 会从高性能 SSD 取回该页，并通过 `LBA % 4KB` 获得页内偏移。最后，CSAL 将 PBA 发往相应设备（HP-SSD 或 QLC SSD）以读取数据。

**写。** 图 8(a) 展示了用户写流程。CSAL 作为日志结构块存储运行，总是将到达的写作为一组组 4KB 数据 block 和 64B 元数据 padding，追加到 HP-SSD 中当前打开的 chunk。元数据包括不可变的顺序 ID（与当前打开的 chunk 相同）、该 block 的 LBA 以及用户 ID。由于多个逻辑磁盘共享同一缓存空间，CSAL 将逻辑磁盘按不同 VM 分组，并用唯一用户 ID 标记其数据（在图 8 中以不同颜色表示）。随后，与读流程类似，CSAL 定位 L2P 表项，并修改 L2P 表中对应 LBA 到 PBA 的映射。最后，CSAL 更新有效性 bitmap，将先前的 LBA 标记为无效（即 stale），并将最新的 LBA 标记为有效。

**Compaction。** HP-SSD 在 CSAL 中充当只允许追加的写缓冲。由于容量有限，HP-SSD 最终会耗尽空间，需要将 chunk 逐出到 QLC zone。当空闲 chunk 少于阈值（默认 20%）时，CSAL 会周期性触发 compaction。图 8(b) 展示了 compaction 过程。首先，CSAL 扫描所有已关闭的 chunk，并通过检查有效性 bitmap 选出有效 block 比例最低的 chunk。然后，CSAL 从选中的 chunk 中读取有效 block 及其 VM ID（存放在 64B padding 空间中），再按用户 ID 将数据聚合到 DRAM 缓冲中。最后，当缓冲达到 512KB 时，CSAL 将数据批量追加到各 VM 对应的 compaction（CP）zone（在图 8(b) 中以不同颜色表示）；当所有有效数据都迁移到 zone 后，CSAL 释放选中的 chunk（将其重置并移入空闲 chunk 列表）。CSAL 会反复执行这一 compaction 过程，直到空闲 chunk 数量大于或等于阈值。

与 dm-zoned 方案相比，这里有两个显著差异。第一，CSAL 并不采用简单的一对一转储策略，而是将多个 4KB block（通常为 256K 个）合并起来，以填满整个 zone（每个 1GB）。第二，CSAL 还会按 VM 对 block 执行 compaction，把生命周期相近的数据（即来自同一用户的数据）归组，并将其刷写到相同 zone 中（如图 8(b) 所示，不同 VM 的数据会迁移到物理隔离的 zone 中）。这是一种尽力而为的方法，用于降低 NAND 级写放大。

**垃圾回收。** 由于采用日志结构设计，QLC SSD 不可避免地需要垃圾回收（GC）来回收 stale 数据占用的空间。图 8(c) 展示了 GC 过程；除阈值外，它采用与 compaction 相同的策略。默认情况下，CSAL 预留 ZNS SSD 的 10% 空间用于 over-provisioning，并在空闲 zone 少于 5 个时执行 GC。GC 过程会周期性检查已关闭（即已使用）的 zone，其中既包括 compaction 使用的 zone，也包括 GC 重写使用的 zone；它选出有效 block 比例最低的 zone，最后将有效数据批量写入各 VM 对应的 GC zone（在图 8(c) 中以不同颜色表示）。注意，CSAL 不会把 compaction 写和 GC 写混入同一个 zone，而是为每个 VM 维护独立的 GC zone。

预留 over-provisioning 空间并设置 GC 阈值，使 CSAL 只在没有足够空闲空间时才执行空间回收。此时，整个系统的无效 block 比例达到最高，因此只需要迁移少量有效 block。此外，GC 过程将 GC 重写数据与 compaction 重写数据隔离，通过分离生命周期不同的数据（来自不同 VM 的数据）来降低 NAND 级写放大。

进一步而言，通过三类写流，用户数据被放置到三个层次中。频繁更新的数据（短生命周期）存放在 HP-SSD 的写缓冲中；很少更新的数据（长生命周期）存放在 ZNS SSD 的 GC zone 中；其余数据则存放在 ZNS SSD 的用户 zone 中（这类数据在不同用户之间具有不同生命周期，并在物理上隔离于不同 zone）。

![图 8](assets/CSAL/figure-08.png)

**图 8：** CSAL 数据流。图中不同颜色（绿色、红色和黄色）的数据表示它们来自不同用户（即不同 VM）。CSAL 将同一用户的数据归组到底层高密度 QLC SSD 的同一批 zone 中。

### 4.4 崩溃与并发一致性

在 CSAL 中，三类写流程都是异步的，并且都需要更新内存中的 L2P 表。因此，CSAL 必须保证在写重排序和崩溃情况下数据仍然一致。接下来介绍 CSAL 用于维护一致性的详细机制。为便于理解，我们不直接介绍完整成熟版本，而是先从朴素设计开始，再讨论各项优化带来的改进。

**朴素方案。** 回顾一下，对于每个 4KB 数据 block，CSAL 都会附加一个 64B padding，其中包含 LBA 和不可变 SID。现在描述一种不使用任何持久化元数据的朴素恢复过程。对于 L2P 表，可以直接扫描高性能 SSD 和 QLC SSD 上的数据区，获取每个数据 block 的 PBA 以及对应 LBA（来自 padding），从而重建映射。获得 L2P 表后，便可以恢复 chunk 和 zone 状态。首先，CSAL 通过将不含任何数据 block 的 zone 标记为空闲 zone、其余 zone 标记为已关闭，来恢复 zone 状态。其次，CSAL 通过扫描 L2P 表重建有效性 bitmap 并恢复 SID。

**解决 LBA 冲突。** 注意，由于数据 block 可能已经失效，恢复过程中存在三种可能导致多个 PBA 指向同一 LBA 的场景。第一，一个 LBA 在最近更新后可能位于打开的 chunk 中，而其较早版本在 compaction 后已位于 QLC SSD 中。第二，compaction/GC 期间可能发生崩溃，导致不同 PBA 指向同一 LBA（例如一个位于 chunk 中，另一个位于 zone 中）。第三，由于频繁更新，chunk 中可能包含多个指向同一 LBA 的数据 block。为解决冲突，CSAL 总是信任 SID 最高的数据 block（即第一种场景）。如果 SID 相同但数据来自不同 SSD（即一个来自 chunk，另一个来自 zone），由于 SID 不可变（即 compaction/GC 不会更新数据 block 的 SID），这意味着它们保存的是相同数据。对于 SID 相同且来自同一 chunk 的第三种场景，由于数据 block 是追加写入的，CSAL 将使用 PBA 最大的数据 block。注意，上述原则也可用于解决异步写导致的写重排序。

**优化 1：增加 P2L 表。** 显然，朴素方案需要扫描整个地址空间，效率很低。在本文场景中，以 6GB/s 的顺序读吞吐读取整个地址空间（约 16TB）需要接近一小时，这是难以承受的开销。因此，当 chunk/zone 写满并关闭时，CSAL 还会在其中附带一个 Physical to Logical（P2L）表，记录该 chunk/zone 内所有数据 block 的反向地址映射。此外，CSAL 将 chunk/zone 状态持久化到高性能 SSD 的元数据区。这样，恢复时不再需要扫描整个地址空间，而只需扫描每个 zone/chunk 的尾部，并检查三个打开的对象（一个打开的 chunk，以及分别用于 compaction 和 GC 的两个打开的 zone）。这将 16TB 读取缩减为 32GB 的 P2L 表扫描（每个数据 block 包含一个 64bit SID、一个 32bit LBA 和一个 32bit PBA），外加检查三个打开的 chunk/zone（即 3GB）。

**优化 2：增加 checkpoint 与 clean flag。** 回顾一下，由于内存容量有限，CSAL 会在高性能 SSD 的元数据区跟踪完整的二级 L2P 表。因此，可以利用已经持久化的 L2P 表加速恢复：增加 clean flag 和 checkpoint。CSAL 在正常关机时设置二值 clean flag，从而只需重新加载高性能 SSD 中的元数据区即可完成简单恢复。checkpoint 本质上是一个 SID，表示该 SID 之前的所有 L2P 表项都已安全记录在高性能 SSD 中。因此，恢复时可以首先从元数据区加载 L2P 表，然后只检查 SID 高于 checkpoint 的表项。假设每写入 1TB 数据设置一次 checkpoint，那么只需读取 16GB 的 L2P 表、最多 1GB 的 P2L 表项（即来自 1TB 未持久化写的数据），以及 3GB 的打开 chunk/zone。更重要的是，checkpoint 使 CSAL 无需执行代价高昂（就 CPU 和内存而言）且数据量巨大的 LBA 冲突解决过程。相比之下，采用这两种优化后，从崩溃中恢复现在只需要约 5 秒（详细结果见 §6.4）。

![图 9](assets/CSAL/figure-09.png)

**图 9：** CSAL 实现。

## 5 实现

在图 9 中，我们展示了 CSAL 的实现。我们借助用户态存储工具包 SPDK [3]，将 CSAL 暴露为一个虚拟块设备。CSAL 包含两个块设备：一块高性能 SSD 和一块 ZNS QLC SSD。通过 SPDK，CSAL 向 SPDK 块层注册一个虚拟块设备，为使用通用块接口的应用提供服务。

由于 SPDK 应用会为每个线程使用一个专用 CPU 核，CSAL 会为每个应用线程创建多个 I/O 队列。来自不同线程（即不同用户）的 I/O 会被分发到不同 I/O 队列，从而避免多线程日志记录开销。进一步地，CSAL 使用一个专用 CPU 核，并在其上运行一个抽象线程，以轮询模式处理内部事件。单个专用 CPU 核可以消除 I/O 路径中由锁引起的软件开销，并在不使用任何锁的情况下保证一致性。CSAL 在该线程中注册三个 poller，分别处理客户端、compaction 和 GC 任务的 I/O（注意，poller 是 SPDK 中一种应在指定线程上被反复调用的函数抽象）。

## 6 评估

在本节中，我们将 CSAL 与基于 HDD 的方案以及三种早期尝试进行比较。我们通过测量裸设备性能（§6.2）、写放大（§6.3）、各项技术的有效性（§6.4）、基于应用的基准测试（§6.5）、资源消耗（§6.6）和现场部署统计（§6.7）来评估这些候选方案。

### 6.1 实验设置

**环境。** 表 3 列出了实验环境的基本信息。我们使用一块 800GB Intel P5800X Optane SSD [6] 作为高性能 SSD（HP-SSD）。由于目前尚不易获得基于 ZNS 的 QLC SSD，我们提供了两种替代方案：一块标准非 ZNS 的 Intel P5316 QLC SSD，容量为 15.36TB [51]（通过 SPDK zoned block device [11] 模拟 ZNS 功能），以及 4 块支持 ZNS 的 WD ZN540 TLC SSD，每块容量为 4TB [7]。为保证公平性，我们将 4 块 ZN540 SSD 组合在一起，并限制其性能，使其容量和性能与一块 P5316 SSD 相匹配（即 15.36TB 容量、6GB/s 读带宽和 2.5GB/s 写带宽）。

**测试对象。** 我们将 CSAL 与传统的 8 块 HDD 方案以及三种早期尝试进行比较。我们将已部署系统作为基于 HDD 的方案（记作 HDDs，详见 §2）。对于三种初步尝试，我们复用相同的设置（分别记作 QLC、Open-CAS 和 dm-zoned，详见 §3），并沿用 CSAL 的实现细节（在 Intel QLC P5316 SSD 上运行的 CSAL 记作 CSAL-BLK，在 4 块 ZN540 TLC SSD 上运行的 CSAL 记作 CSAL-ZNS）。

**资源分配。** 对于裸 QLC SSD、Open-CAS、CSAL-BLK 和 CSAL-ZNS，我们为 SPDK 的 I/O polling 分配一个超线程 CPU 核。对于 dm-zoned，我们不限制其用于 I/O 中断处理的 CPU 资源。我们将每种方案的内存使用限制为 3GB，这一容量足以保存 Open-CAS 的全部 cache line 元数据。CSAL-BLK/ZNS 使用这 3GB 内存保存顶层 L2P 表并缓存 L2P 页。HDD、裸 QLC SSD 和 dm-zoned 的内存占用都很小，因此不受所分配的 3GB DRAM 限制。

| 项目 | 配置 |
|---|---|
| CPU | 2× Intel 8369B @ 2.90GHz |
| Memory | 256GB DDR4 Memory |
| High Performance SSD | 1× Intel P5800X 800GB |
| Non-ZNS QLC SSD | 1× Intel P5316 15.36TB |
| ZNS TLC SSD | 4× WD ZN540 4TB (ZNS) |
| OS | Linux CentOS Kernel 4.19 |

**表 3：** 系统配置。

### 6.2 裸设备性能

#### 实验设置

我们将各候选方案作为裸块设备进行测试，使用 direct 模式（FIO [5] 中的 `direct=1`），且不挂载任何文件系统。我们使用 FIO 生成工作负载。具体而言，对于 QLC SSD、Open-CAS 和 CSAL-BLK/ZNS，我们使用用户态的 `spdk_bdev` 作为 `io_engine`；对于 dm-zoned，我们使用 Linux AIO [41]。测试前，我们先用两遍全盘顺序写，再用 4KB 随机写预热 SSD 四小时。对于裸设备，我们首先评估写和读（两者都包括均匀和偏斜工作负载），然后评估混合读写。

![图 10](assets/CSAL/figure-10.png)

**图 10：均匀写工作负载。**（a）随机写；（b）顺序写。

#### 均匀写

我们重新运行 §3 中的测试，其中设置了若干顺序和随机工作负载。在每个工作负载中，8 个 FIO job 以队列深度 128 向来自 8 个 VM 的 8 个虚拟磁盘发起 I/O。所有工作负载均覆盖整个 LBA 范围。请注意，图 10 中 HDDs、原始 QLC、Open-CAS 和 dm-zoned 的性能与图 3 中相同。图 10(a) 比较了随机写的性能。CSAL-BLK 和 CSAL-ZNS 全程达到相近的性能，并且相比 HDDs、原始 QLC 和 Open-CAS 分别最高快 97.37×、61.6× 和 8.28×。图 10(b) 展示了各候选方案的顺序写性能。HDDs、CSAL-BLK 和 CSAL-ZNS 都持续提供 2GB/s 带宽，并且相比原始 QLC、Open-CAS 和 dm-zoned 分别最高实现 81.45×、2.22× 和 5.24× 的加速。

这种优异性能源于 CSAL 在 HP-SSD 中以 4KB 为粒度合并更新，并将这些更新以 512KB 顺序写的形式刷入底层 TLC/QLC SSD。因此，在顺序场景中，CSAL-BLK 和 CSAL-ZNS 都达到了接近最优的性能（即以 ZN540 和 Intel P5316 的带宽为上限）。由于 GC 的影响，随机写下的性能带宽相对较低。请注意，SSD 已经过预热，因此随机写的尺寸越小，GC 的影响越大。

#### 偏斜写

接下来，我们进一步评估各候选方案在两种写尺寸（即 4KB 和 64KB）以及不同偏斜程度下的性能，包括无偏斜（即均匀）、轻度偏斜（Zipf 0.8）和重度偏斜（Zipf 1.2）。图 11 给出了除 dm-zoned 外每个候选方案的结果；dm-zoned 的性能可以忽略不计，始终低于 10MB/s。可以看到，CSAL-ZNS 始终提供最高带宽，其次是 CSAL-BLK。请注意，偏斜程度越高，意味着对相同 LBA 的更新越频繁，因此更有利于基于缓存的方案（即 Open-CAS、CSAL-BLK 和 CSAL-ZNS）。Open-CAS 由于 IU 粒度较大（64KB）而出现性能损失。此外，CSAL-BLK 的性能较低，这是由 SPDK ZNS 模拟导致的 NAND 级写放大造成的，因为 GC 流和 compaction 流仍会被非 ZNS 的 Intel P5316 SSD 的 Flash Translation Layer（FTL）合并。

![图 11](assets/CSAL/figure-11.png)

**图 11：Zipf 分布下的随机写。**（a）4KB 写；（b）64KB 写。

#### 均匀读

图 12 展示了均匀读工作负载，包括随机读（图 12(a)）和顺序读（图 12(b)）。在所有随机和顺序工作负载中，所有使用 QLC 的候选方案都显著高于 8 块 HDD 的组合性能。Open-CAS 和 CSAL-BLK/ZNS 表现出相近的性能，而 dm-zoned 的性能略低于 Open-CAS 和 CSAL-BLK/ZNS。QLC 本身的读性能已经远高于 HDDs，因此 QLC 的读性能满足本地磁盘的服务级目标（即吞吐量与 8× HDDs 的组合相同或更高）。由于 dm-zoned 并非针对 NVMe SSD 优化，其软件例程会带来一定开销，导致性能略低于 Open-CAS 和 CSAL。

![图 12](assets/CSAL/figure-12.png)

**图 12：均匀读工作负载。**（a）随机读；（b）顺序读。

#### 偏斜读

图 13 展示了 4KB（图 13(a)）和 64KB（图 13(b)）块尺寸下的偏斜读工作负载，包括无偏斜（即均匀）、轻度偏斜（即 Zipf 0.8）和重度偏斜（即 Zipf 1.2）。可以看到，与均匀读工作负载不同，Open-CAS 的性能高于其他所有候选方案。这在意料之中，因为 HP-SSD 的 4KB 随机性能高于 QLC SSD。此外，Open-CAS 会将频繁使用的数据从 QLC 回填到缓存层，而 CSAL 和 dm-zoned 在读取时不会迁移数据。对于 64KB 偏斜读，原始 QLC 达到与 HP-SSD 相近的性能，因此所有候选方案之间没有明显差异。我们设计 CSAL 时侧重于优化写和耐久性，因为 QLC 读性能已经达到令人满意的水平。因此，无论从 HP-SSD 还是 QLC SSD 读取，其性能都能满足本地磁盘的服务级目标（即吞吐量与 8× HDDs 的组合相同或更高）。

![图 13](assets/CSAL/figure-13.png)

**图 13：Zipf 分布下的随机读。**（a）4KB 读；（b）64KB 读。

#### 混合读写

对于读写混合性能，我们设置两种场景：64KB 随机读工作负载搭配 4KB 随机写，或搭配 64KB 随机写。对于 4KB 写，我们使用 7 个 FIO job 执行写、1 个 FIO job 执行读；对于 64KB 写场景，我们使用 4 个 FIO job 执行写、另外 4 个 job 执行读。两种场景中，我们都将每个 job 的带宽限制为 700MB/s。我们再次观察到 CSAL-BLK 和 CSAL-ZNS 取得最高性能（见图 14）。这表明，我们的线程模型和轮询模式能够在混合读写工作负载下良好工作，而这是阿里云本地磁盘的典型场景。

![图 14](assets/CSAL/figure-14.png)

**图 14：混合随机读写。**（a）64KB 写和 64KB 读；（b）4KB 写和 64KB 读。

### 6.3 测量写放大

接下来，我们测量写放大因子（Write Amplification Factor，WAF），以进一步验证 CSAL 设计带来的收益。我们通过将 NAND 写入总量（由设备内部监控机制，即 SMART [25] 报告）除以逻辑写入总量（通过 FIO 获得）来计算 WAF。

图 15 展示了三种偏斜程度下 4KB 和 64KB 随机写的 WAF，包括无偏斜（均匀）、轻度偏斜（Zipf-0.8）和重度偏斜（Zipf-1.2）。首先，我们观察到所有案例中的一个明显趋势：分布越偏斜，WAF 越低。这是因为对相同 LBA 的频繁更新（高度偏斜的分布）意味着更多写入被缓存（即 HP-SSD）吸收，从而向底层 TLC/QLC SSD 刷入的数据更少。

其次，我们注意到各候选方案在 4KB 随机写工作负载下的 WAF 差异非常显著，而在 64KB 工作负载下差异不那么明显。原因是原始 QLC 和 Open-CAS 受 QLC SSD 较大 IU 尺寸（64KB）的限制，因而始终承受相当可观的设备级写放大（即在缓存未命中时，4KB 写会触发 64KB 刷写）。因此，当写尺寸增大时（即 64KB 随机写工作负载），写放大得到缓解。

最后，可以看到 CSAL-ZNS 始终以较小幅度优于 CSAL-BLK（例如见图 15(b)）。这一结果与我们在图 11 中的性能比较相呼应，并验证了我们此前的假设：CSAL-BLK 中的 zone 模拟会导致写放大，因为 GC 流和 compaction 流可能被 FTL 合并。

![图 15](assets/CSAL/figure-15.png)

**图 15：写放大。**（a）4KB 写；（b）64KB 写。

### 6.4 评估 CSAL 特性

#### Compaction/GC 效率

现在，我们进一步考察 I/O 流量，以分析 compaction 和 GC 的效率。图 16 绘制了 4KB 均匀随机写工作负载下的读/写吞吐量，包括 VM 流量和后端流量。可以看到，Open-CAS 和 dm-zoned 的回收过程吞吐量都低得多。这是因为 Open-CAS 在将数据从缓存层刷入 QLC SSD 时会产生小的随机写。由于缓存空间有限，并非所有写入都能在 Open-CAS 中合并，因此 flush 时的写尺寸在 4KB 到 64KB 左右波动，用户写也因此受限于 QLC SSD 的小随机写性能（约 50MB/s）。dm-zoned 在回收过程中持续在 ZNS SSD 的顺序 zone 和 HP-SSD 的随机 zone 之间迁移数据。虽然这一过程通过两类回收操作合计产生约 700MB/s 的吞吐量，但由于 zone 粒度映射，用户写仍然被阻塞（低于 10MB/s）。与上述两者不同，CSAL 通过将 4KB 用户写聚合为大型顺序缓冲区，优化了从 HP-SSD 到 QLC SSD 的写流量。因此，CSAL 最大化了这一过程中的数据流量。

![图 16](assets/CSAL/figure-16.png)

**图 16：4KB 随机写下的后端流量。** dm-zoned 执行从随机 zone 到顺序 zone 的回收（RC-1），以及从顺序 zone 到随机 zone 的回收（RC-2）。Open-CAS 仅执行 flushing。CP 和 GC 分别表示 compaction 和 garbage collection。（a）Open-CAS；（b）dm-zoned；（c）CSAL-ZNS。

图 17 展示了 64KB 均匀随机写工作负载下的后端吞吐量。Open-CAS 在 64KB 写工作负载下表现出较高的后端吞吐量（约 430MB/s），但这一吞吐量仍低于 CSAL（参见 Open-CAS 的 flush 与 CSAL 的 CP 之间的差异）；dm-zoned 仍表现出与 4KB 写工作负载相近的吞吐量（两类回收过程合计约 700MB/s）。这是因为 Open-CAS 在缓存 flush 期间产生 64KB 随机写，从而将用户写限制在 QLC SSD 的 64KB 随机写性能上。4KB 写与 64KB 写之间的差异在于，Open-CAS 可以避免由 64KB indirection unit 导致的设备级写放大。对于 dm-zoned，它仍必须在随机 zone 和顺序 zone 之间迁移数据以回收 zone 空间，这导致用户写因 zone 粒度映射而被阻塞。对于 CSAL，由于 compaction 过程中的写聚合，4KB 和 64KB 写工作负载之间没有显著差异。

![图 17](assets/CSAL/figure-17.png)

**图 17：64KB 随机写下的后端流量。** dm-zoned 执行从随机 zone 到顺序 zone 的回收（RC-1），以及从顺序 zone 到随机 zone 的回收（RC-2）。Open-CAS 仅执行 flushing。CP 和 GC 分别表示 compaction 和 garbage collection。（a）Open-CAS；（b）dm-zoned；（c）CSAL-ZNS。

#### VM 与 GC 隔离

为了评估 CSAL 中两种隔离技术的有效性，即把 GC 与 compaction 分离（GC-isolation）以及按用户对数据分组（user-isolation），我们将 8 个 CSAL-ZNS 磁盘（即分区）分别分配给 8 个 VM。我们运行工作负载，然后测量无隔离、GC-isolation 和 user-isolation 下的 WAF。我们运行两组工作负载。第一组是在每个 VM 上运行偏斜工作负载，包括均匀、Zipf-0.8 和 Zipf-1.2。第二组是混合工作负载，其中 4 个 VM 执行顺序写，另外 4 个执行均匀随机写。对于每个工作负载，我们进一步指定两种写尺寸：4KB 和 64KB。

图 18 展示了 GC 过程中计算得到的 WAF 结果。在偏斜工作负载中，工作负载越偏斜，CSAL 通过 GC-isolation 获得的收益越大（灰色柱与紫色柱对比）。此外，在混合工作负载中，启用 user-isolation 的 CSAL 可以进一步降低写放大。

![图 18](assets/CSAL/figure-18.png)

**图 18：CSAL GC 写放大。** user-isolation 表示在 GC-isolation 的基础上再加入 user-isolation，从而同时启用 GC-isolation 和 user-isolation。（a）4KB 写；（b）64KB 写。

#### 崩溃恢复

为了测量故障切换时间，我们复用相同的配置，并在 VM 中运行与 §6.2 相同的均匀工作负载。我们等待 compaction 和 GC 被触发，然后使 CSAL 运行时进程崩溃。表 4 展示了 §4.4 中提出的不同策略下的运行时元数据恢复时间。借助优化 1（即使用 P2L 表）和优化 2（即 L2P checkpoint），CSAL 将恢复时间从朴素方案的 2622.64 秒降至 5.14 秒。请注意，Open-CAS 和 dm-zoned 不支持脏崩溃恢复，因此未列入此处。

| 策略 | Disk (s) | P2L (s) | L2P (s) | Others (s) | Total (s) |
|---|---:|---:|---:|---:|---:|
| Naive | 2621 | - | - | 1.64 | 2622.64 |
| OPT-1 | 0.5 | 5.3 | - | 1.64 | 7.44 |
| OPT-2 | 0.5 | 0.33 | 2.67 | 1.64 | 5.14 |

**表 4：CSAL 运行时元数据恢复时间。** OPT-1 表示优化 1（启用 P2L 表）；OPT-2 表示优化 2（启用 L2P checkpoint）。

#### L2P 页缓存

接下来，我们评估 CSAL 在不同 L2P 页缓存配置下运行写工作负载的性能，包括非缓存模式（即所有 L2P 页都从磁盘读取）、2GB 缓存（即默认配置）和全缓存模式（即所有页在首次加载后都被缓存）。

对于非缓存模式，我们将用于 L2P 页的 DRAM 限制为 10KB，这意味着几乎所有 L2P 页都需要从磁盘换入。在全缓存模式下，我们将用于 L2P 页的最大 DRAM 设置为 20GB（大于所有页），这意味着所有页在首次从磁盘加载后都会存储在 DRAM 中。图 19 展示了 4KB 和 64KB 写工作负载下的性能结果。在均匀工作负载中，采用 full-cache 的 CSAL 优于 non-cache 和 2GB cache 两种模式，并且领先幅度很大（相比 non-cache 模式提升 23%，相比 2GB cache 模式提升 20%）。当工作负载变得更加偏斜（即 Zipf-1.2）时，采用 2GB cache 的 CSAL 逐渐追上 full-cache 的 CSAL，在 4KB 写下性能仅低 3%，在 64KB 写下性能仅低 2%。

![图 19](assets/CSAL/figure-19.png)

**图 19：不同 L2P 缓存配置下的性能。**（a）4KB 写；（b）64KB 写。

### 6.5 端到端应用性能

我们使用两种广泛使用的数据库评估各候选方案：Aerospike [10] 和 RocksDB [9]。

**Aerospike 数据库。** Aerospike Certifying Toolkit（ACT）[1] 提供了一对程序，分别用于测试 Aerospike Database 的数据存储与索引存储性能（即 `ACT_storage` 和 `ACT_index`）。ACT 采用一种不同的基准测试策略：它发出大量事务，并且只将延迟阈值内完成的事务认定为有效。在图 20 中，对于 `ACT_storage`，所有候选方案都达到与 raw QLC 相同的性能，因为该负载主要由大块顺序写构成（类似于图 10(b) 中的 128KB 顺序写）。此外，在 `ACT_index`（以小块随机写为主的负载）中，基于 CSAL 的方案大幅领先于其他方案（事务数最多高出 80.91%），这与图 10(a) 的趋势一致。

![图 20](assets/CSAL/figure-20.png)

**图 20：** Aerospike 数据库性能。(a) ACT storage；(b) ACT index。纵轴为 `Transaction/second (K)`，候选方案包括 QLC、Open-CAS、CSAL-BLK 和 CSAL-ZNS。

**RocksDB。** 我们按如下方式准备 RocksDB 的实验环境。第一，为仅在 TLC/QLC SSD 上运行 RocksDB，我们在非 ZNS QLC SSD 上挂载 XFS 文件系统（记作 XFS），并在 ZNS TLC SSD 上使用 ZenFS（记作 ZenFS）。第二，我们使用 SPDK 和 BlobFS，使 RocksDB 能够运行在 Open-CAS、CSAL-BLK 和 CSAL-ZNS 之上。注意，由于 dm-zoned 的性能可忽略不计，结果中未包含该方案。第三，我们使用 db_bench [2] 中的 `fill_random` 负载预热数据库。我们禁用内部 cache，并强制 RocksDB 以 direct 模式运行。最后，我们评估 db_bench 中的两种负载（即 `over_write` 和 `read_while_writing`），二者均使用 10 亿个 key。key 大小为 20 字节，value 大小为 400 字节；RocksDB 的 block size 设为 4KB。

图 21 给出了使用 db_bench 的评估结果。在两个基准测试中，CSAL-ZNS 和 CSAL-BLK 分别排名第一和第二。具体而言，在 `overwrite` 负载中，CSAL-ZNS 相对 ZenFS 和 Open-CAS 分别取得 1.72× 和 2.20× 的加速；在 `read_while_writing` 负载中，其速度可达 ZenFS 和 Open-CAS 的 1.82× 和 2.24×。可以看到，通过降低两个层级的写放大，CSAL 能够为数据密集型应用带来端到端性能提升。

![图 21](assets/CSAL/figure-21.png)

**图 21：** RocksDB 性能。(a) Overwrite；(b) Read while writing。纵轴为 `Operation/second (M)`，候选方案包括 XFS、ZenFS、Open-CAS、CSAL-BLK 和 CSAL-ZNS。

### 6.6 资源与成本分析

CSAL 和 Open-CAS 都使用一个 CPU 核进行 polling-mode 处理。与此同时，由于回收过程中频繁迁移数据，dm-zoned 的 CPU 利用率约为 120%（即 1.2 个核）。在内存使用方面，CSAL 使用 2.12GB（其中 2GB 用于 L2P page cache，约 120MB 用于其他 runtime 元数据）；在 64KB cache line 配置下，Open-CAS 使用 1GB 内存（占 cache 容量的 0.125%）保存元数据。raw QLC 和 dm-zoned 使用的内存均少于 20MB。

### 6.7 现场部署性能

截至目前，我们已在阿里云数千个 ECS 节点上部署 CSAL。与上一代基于 HDD 的本地磁盘（24×2TB HDD，搭配 48 核 Xeon Cascade CPU）相比，支持 CSAL 的服务器（800GB HP-SSD 和 15.36TB QLC SSD，搭配 64 核 Xeon Ice Lake CPU）在达到相同 SLO 的同时，可以承载两倍的实例数。我们进一步搭建了 current-gen 和 next-gen 两个 HDFS 集群，每个集群均使用三台同级别 ECS 实例。从图 22 可以看到，在 TPCx-HS 中，CSAL 集群在 HSGen、HSSort 和 HSValidate 三个阶段的效率分别比对照集群提升 70.91%、103.92% 和 193.22%。此外，在 TPC-DS 中，两个集群的性能相近，基于 CSAL 的实例小幅领先（约 1.81%）。这表明，基于 CSAL 的 ECS 实例能够提供与基于 HDD 的实例相近甚至更好的性能。

![图 22](assets/CSAL/figure-22.png)

**图 22：** 真实生产环境中的大数据评估。`Elapsed time`（越低越好）表示在不同类型任务下处理固定规模数据（本文为 3TB）所用的时间。该指标反映 ECS 节点的综合效率，包括计算与存储。(a) TPCx-HS：HSGen、HSSort、HSValidate；(b) TPC-DS：DataGen、SQL。图中对比 current-gen 和 next-gen ECS cluster。

## 7 相关工作

**基于 ZNS 的解决方案。** 大量工作致力于优化 ZNS 接口 [17]，覆盖块层、文件系统 [33, 35, 49, 57] 以及 Key-Value store [36–38, 45, 47, 54, 56, 62]。CSAL 与上述工作不同：我们并非优化某些特定层次，而是聚焦于为云本地磁盘构建基于 ZNS 的端到端软件栈。

**混合存储系统。** 另一类相关工作是利用高速设备（例如 DRAM）的性能和大容量驱动器 [26, 29, 32, 39, 40, 50] 的容量的混合存储系统。CSAL 与上述工作（大多基于 TLC）不同：CSAL 旨在利用企业级 QLC SSD 的大容量，同时通过维护两级 L2P table 实现细粒度数据访问，从而避免由此产生的写放大。

**FTL 优化。** 其他工作聚焦于 Flash Translation Layer（FTL）优化 [27, 46]。它们通过重新设计数据放置策略，从设备层面解决性能开销。[59] 的作者还详细分析了基于 SSD 的负载特征及其性能影响。我们在设计 FTL 时借鉴了上述工作中的部分关键洞察，但我们的工作聚焦于采用高密度 SSD 的云本地磁盘。

## 8 结论

本文探讨了一个紧迫的话题：云本地磁盘的未来。通过多种失败尝试，我们识别出使高密度 SSD 成为本地磁盘的关键因素。基于这些经验，我们提出了 CSAL 设计，并对其性能进行了广泛评估。目前，我们已在大型集群中部署 CSAL，并开源了源代码。

## 致谢

我们衷心感谢所有匿名审稿人和指导委员会提出的富有洞见的意见，这些意见帮助改进了本文。我们也感谢阿里云和 Solidigm 的工程师，他们为 CSAL 的开源以及在真实生产系统中的部署付出了努力。本研究得到 NSFC（62102424）和阿里巴巴研究学者（Alibaba Research Fellow，ARF）计划的支持。作者还感谢 Amber Bi、Keely Xu 和 Livia Liu 的支持。

## 参考文献

> 参考文献按学术惯例保留英文书目信息。

1. Aerospike Certification Tool (ACT). https://github.com/aerospike/act
2. Benchmarking tools. https://github.com/facebook/rocksdb/wiki/Benchmarking-tools
3. Build Ultra High-Performance Storage Applications with the Storage Performance Development Kit. https://spdk.io/
4. dm-zoned. https://www.kernel.org/doc/html/latest/admin-guide/device-mapper/dm-zoned.html
5. FIO. https://fio.readthedocs.io/en/latest/
6. Intel Optane™ SSD P5800X Series. https://www.intel.com/content/www/us/en/products/docs/memory-storage/solid-state-drives/data-center-ssds/optane-ssd-p5800x-p5801x-brief.html
7. Internal Drives Ultrastar DC ZN540 from Western Digital. https://www.westerndigital.com/en-il/products/internal-drives/ultrastar-dc-zn540-nvme-ssd#0TS2094
8. Open Cache Acceleration Software. https://open-cas.github.io/index.html
9. A persistent key-value store for fast storage environments. https://rocksdb.org
10. The scalable multi-model real-time database. https://aerospike.com/
11. 2021. SPDK v21.04: ZNS NVMe bdev, PMR, ADQ initiator, RPM. https://github.com/spdk/spdk/releases/tag/v21.04
12. AWS. 2022. Amazon EC2 D3 & D3en Instances - Run dense storage workloads with the highest capacity local storage in the cloud. https://aws.amazon.com/ec2/instance-types/d3/
13. AWS. 2022. Amazon EC2 I3 Instances - Storage optimized for high transaction workloads. https://aws.amazon.com/ec2/instance-types/i3
14. AWS. 2022. Amazon EC2 I3ne Instances - Dense SSD storage instances for data-intensive workloads. https://aws.amazon.com/ec2/instance-types/i3en
15. Microsoft Azure. 2022. Lasv3-series - Azure Virtual Machines. https://learn.microsoft.com/en-us/azure/virtual-machines/lasv3-series
16. Microsoft Azure. 2022. Lsv3-series - Azure Virtual Machines. https://learn.microsoft.com/en-us/azure/virtual-machines/lsv3-series
17. Matias Bjørling, Abutalib Aghayev, Hans Holmberg, Aravind Ramesh, Damien Le Moal, Gregory R Ganger, and George Amvrosiadis. 2021. ZNS: Avoiding the Block Interface Tax for Flash-based SSDs. In Proceedings of the 2021 USENIX Annual Technical Conference (ATC).
18. Alibaba Cloud. 2022. D2c, compute-intensive big data instance family. https://www.alibabacloud.com/help/en/elastic-compute-service/latest/instance-families-with-local-ssds#section-ogb-jlc-y4v
19. Alibaba Cloud. 2022. D2s, storage-intensive big data instance family. https://www.alibabacloud.com/help/en/elastic-compute-service/latest/big-data-instance-families#section-eum-nil-2ui
20. Alibaba Cloud. 2022. I3, instance family with local SSDs. https://www.alibabacloud.com/help/en/elastic-compute-service/latest/instance-families-with-local-ssds#section-ogb-jlc-y4v
21. Intel Corporation. 2021. Achieving Optimal Performance & Endurance on Coarse Indirection Unit SSDs. https://www.colfax-intl.com/downloads/intel-achieving-optimal-perf-iu-ssds.pdf
22. Tom Coughlin. 2021. Seagate: High Capacity HDDs Have Better TCO Than SSDs. https://www.forbes.com/sites/tomcoughlin/2021/02/25/seagate-high-capacity-hdds-have-better-tco-than-ssds/
23. Ian Cutress. 2020. Intel Launches Cooper Lake: 3rd Generation Xeon Scalable for 4P/8P Servers. https://www.anandtech.com/show/15862/intel-launches-cooper-lake-3rd-generation-xeon-scalable-for-4p8p-servers
24. Western Digital. 2022. Western Digital Extends HDD Technology and Areal Density Leadership Across Smart Video, Network Attached Storage (NAS) and IT/Data Center Channel Segments. https://www.westerndigital.com/company/newsroom/press-releases/2022/2022-07-19-western-digital-extends-hdd-technology-and-areal-density-leadership
25. NVM Express. 2023. Features for Error Reporting, SMART, Log Pages, Failures and management capabilities in NVMe Architectures. https://nvmexpress.org/resource/features-for-error-reporting-smart-log-pages-failures-and-management-capabilities-in-nvme-architectures/
26. Akira Goda. 2020. 3-D NAND technology achievements and future scaling perspectives. IEEE Transactions on Electron Devices (TED) 67, 4 (2020), 1373–1381.
27. Aayush Gupta, Youngjae Kim, and Bhuvan Urgaonkar. 2009. DFTL: a flash translation layer employing demand-based selective caching of page-level address mappings. ACM SIGPLAN Notices 44, 3 (2009), 229–240.
28. Jonmichael Hands. 2022. SupermeRAID and Solidigm D5-P5316 QLC NVMe: Case Study. https://www.graidtech.com/case-study-supremeraid-solidigm-d5-p5316-qlc-nvme/
29. Soojun Im and Dongkun Shin. 2010. ComboFTL: Improving performance and lifespan of MLC flash memory using SLC flash buffer. Journal of Systems Architecture 56, 12 (2010), 641–653.
30. Shehbaz Jaffer, Kaveh Mahdaviani, and Bianca Schroeder. 2022. Improving the Reliability of Next Generation SSDs using WOM-v Codes. In Proceedings of the 20th USENIX Conference on File and Storage Technologies (FAST).
31. Charles P. Jefferies. 2022. Seagate Exos X20 20TB Enterprise HDD Review. https://www.storagereview.com/review/seagate-exos-x20-20tb-enterprise-hdd-review
32. Pranav Kalavade. 2020. 4 bits/cell 96 Layer Floating Gate 3D NAND with CMOS under Array Technology and SSDs. In Proceedings of the 2020 IEEE International Memory Workshop (IMW).
33. Juwon Kim, Minsu Kim, Muhammad Danish Tehseen, Joontaek Oh, and YouJip Won. 2022. IPLFS: Log-Structured File System without Garbage Collection. In Proceedings of the 2022 USENIX Annual Technical Conference (ATC).
34. KIOXIA. 2022. XL-FLASH Storage Class Memory (SCM). https://www.kioxia.com/en-jp/business/memory/xlflash.html
35. Changman Lee, Dongho Sim, Jooyoung Hwang, and Sangyeun Cho. 2015. F2FS: A New File System for Flash Storage. In Proceedings of the 13th USENIX Conference on File and Storage Technologies (FAST).
36. Hee-Rock Lee, Chang-Gyu Lee, Seungjin Lee, and Youngjae Kim. 2022. Compaction-Aware Zone Allocation for LSM Based Key-Value Store on ZNS SSDs. In Proceedings of the 14th ACM Workshop on Hot Topics in Storage and File Systems (HotStorage).
37. Cheng Li, Hao Chen, Chaoyi Ruan, Xiaosong Ma, and Yinlong Xu. 2021. Leveraging NVMe SSDs for Building a Fast, Cost-effective, LSM-tree-based KV Store. ACM Transactions on Storage (TOS) 17, 4 (2021), 1–29.
38. Jinhong Li, Qiuping Wang, and Patrick PC Lee. 2022. Efficient LSM-Tree Key-Value Data Management on Hybrid SSD/HDD Zoned Storage. arXiv preprint arXiv:2205.11753 (2022).
39. Yan Li. 2020. 3D NAND Memory and Its Application in Solid-State Drives: Architecture, Reliability, Flash Management Techniques, and Current Trends. IEEE Solid-State Circuits Magazine 12, 4 (2020), 56–65.
40. Shuwen Liang, Zhi Qiao, Sihai Tang, Jacob Hochstetler, Song Fu, Weisong Shi, and Hsing-Bung Chen. 2019. An Empirical Study of Quad-Level Cell (QLC) NAND Flash SSDs for Big Data Applications. In Proceedings of the 2019 IEEE International Conference on Big Data (BigData).
41. Linux. 2022. AIO - POSIX asynchronous I/O overview. https://linux.die.net/man/7/aio
42. Zhiye Liu. 2022. Intel Sapphire Rapids Workstation Specs Leaked: Up To 56 Cores 350W TDP. https://www.tomshardware.com/news/intel-xeon-sapphire-rapids-ws-specs-leaked-up-to-56-cores-350w-tdp
43. Zhiye Liu. 2022. Intel's Xeon Emerald Rapids CPUs Could Wield Up To 64 Cores. https://www.tomshardware.com/news/intels-xeon-emerald-rapids-cpus-could-wield-up-to-64-cores
44. Chris Mellor. 2019. WD and Tosh talk up penta-level cell flash. https://blocksandfiles.com/2019/08/07/penta-level-cell-flash/
45. Gijun Oh, Junseok Yang, and Sungyong Ahn. 2021. Efficient Key-Value Data Placement for ZNS SSD. Applied Sciences 11, 24 (2021), 11842.
46. Yubiao Pan, Yongkun Li, Huizhen Zhang, Hao Chen, and Mingwei Lin. 2020. GFTL: Group-level mapping in flash translation layer to provide efficient address translation for NAND flash-based SSDs. IEEE Transactions on Consumer Electronics 66, 3 (2020), 242–250.
47. Madhurima Ray, Krishna Kant, Peng Li, and Sanjeev Trika. 2020. FlashKey: A High-Performance Flash Friendly Key-value Store. In Proceedings of the 2020 IEEE International Parallel and Distributed Processing Symposium (IPDPS).
48. Samsung. 2022. Samsung Z-SSD SZ985. https://semiconductor.samsung.com/newsroom/tech-blog/samsung-z-ssd-sz985/
49. Margo Seltzer, Keith Bostic, Marshall McKusick, and Carl Staelin. 1993. An Implementation of a Log-Structured File System for UNIX. In USENIX Winter.
50. Kent Smith. 2019. Using QLC SSDs to Improve Cost/Performance Tradeoffs for Warm Data. In Proceedings of the 2019 Flash Memory Summit.
51. Lyle Smith. 2021. Intel P5316 SSD Review (30.72TB). https://www.storagereview.com/review/intel-p5316-ssd-review-30-72tb
52. Solidigm. 2022. Solidigm Demonstrates World's First Penta-Level Cell SSD at Flash Memory Summit. http://news.solidigm.com/en-WW/217006-solidigm-demonstrates-world-s-first-penta-level-cell-ssd-at-flash-memory-summit
53. Solidigm. 2023. Introducing the Solidigm D7-P5810 - an ultra-fast SLC SSD for write-intensive workloads. https://news.solidigm.com/en-WW/230095-introducing-the-solidigm-d7-p5810-an-ultra-fast-slc-ssd-for-write-intensive-workloads
54. Yuzhe Tang, Arun Iyengar, Wei Tan, Liana Fong, Ling Liu, and Balaji Palanisamy. 2015. Deferred Lightweight Indexing for Log-structured Key-value Stores. In Proceedings of the 15th IEEE/ACM International Symposium on Cluster, Cloud and Grid Computing (CCGrid).
55. Tiffany Trader. 2021. Intel Launches 10nm 'Ice Lake' Datacenter CPU with Up to 40 Cores. https://www.hpcwire.com/2021/04/06/intel-launches-10nm-ice-lake-datacenter-cpu-with-up-to-40-cores/
56. Qiuping Wang, Jinhong Li, Patrick PC Lee, Tao Ouyang, Chao Shi, and Lilong Huang. 2022. Separating Data via Block Invalidation Time Inference for Write Amplification Reduction in {Log-Structured} Storage. In Proceedings of the 20th USENIX Conference on File and Storage Technologies (FAST).
57. Jian Xu and Steven Swanson. 2016. NOVA: A Log-structured File System for Hybrid Volatile/Non-volatile Main Memories. In Proceedings of the 14th USENIX Conference on File and Storage Technologies (FAST).
58. Shuai Xue, Shang Zhao, Quan Chen, Gang Deng, Zheng Liu, Jie Zhang, Zhuo Song, Tao Ma, Yong Yang, Yanbo Zhou, Keqiang Niu, Sijie Sun, and Minyi Guo. 2020. Spool: Reliable Virtualized NVMe Storage Pool in Public Cloud Infrastructure. In Proceedings of the 2020 USENIX Annual Technical Conference (ATC).
59. Gala Yadgar, Moshe Gabel, Shehbaz Jaffer, and Bianca Schroeder. 2021. SSD-based workload characteristics and their performance implications. ACM Transactions on Storage (TOS) 17, 1 (2021), 1–26.
60. Ziye Yang, James R Harris, Benjamin Walker, Daniel Verkamp, Changpeng Liu, Cunyin Chang, Gang Cao, Jonathan Stern, Vishal Verma, and Luse E Paul. 2017. SPDK: A Development Kit to Build High Performance Storage Applications. In Proceedings of the 2017 IEEE International Conference on Cloud Computing Technology and Science (CloudCom).
61. Ziye Yang, Changpeng Liu, Yanbo Zhou, Xiaodong Liu, and Gang Cao. 2018. SPDK Vhost-NVMe: Accelerating I/Os in Virtual Machines on NVMe SSDs via User Space Vhost Target. In 2018 IEEE 8th International Symposium on Cloud and Service Computing (SC2). IEEE, 67–76.
62. Ting Yao, Jiguang Wan, Ping Huang, Yiwen Zhang, Zhiwen Liu, Changsheng Xie, and Xubin He. 2019. GearDB: A GC-free Key-value Store on HM-SMR Drives with Gear Compaction. In Proceedings of the 17th USENIX Conference on File and Storage Technologies (FAST).

## 附录 A：Artifact 附录

### A.1 摘要

我们提供 EuroSys 2024 论文《CSAL: the Next-Gen Local Disks for the Cloud》的 artifact。该 artifact 包含如何获取项目源代码、从零构建项目，以及复现论文主要实验结果的方法。注意，CSAL 已在 SPDK v22.09 之后合入上游 SPDK：<https://github.com/spdk/spdk>，采用 BSD 3-clause 许可证。

所有实验都应在配备高性能 Storage Class Memory（SCM）SSD 和高密度 QLC SSD 的真实硬件平台上进行。CSAL 运行时至少需要 3GB DRAM。

### A.2 Artifact 检查清单

- **编译环境：** GCC 4.9；Python 3.12。
- **运行环境：** 使用 CSAL 运行 SPDK 需要 root 权限。
- **硬件：** 企业级 NVMe SCM SSD 和 QLC SSD。我们建议使用 Intel P5800X [6] 或 Solidigm D7-P5810 [53] SCM SSD 作为缓存，并使用 Intel P5316 [51] QLC SSD 作为大容量层。
- **内存要求：** 至少为 CSAL 运行时预留 3GB 内存；虚拟机还需要额外内存（建议至少 16GB）。
- **Artifact 指南：** <https://github.com/ARDICS/CSAL_AE>
- **源代码：** <https://github.com/spdk/spdk>。CSAL 实现位于 `spdk/lib/ftl`。
- **代码许可证：** BSD 3-clause。
- **归档地址：** <https://doi.org/10.5281/zenodo.10086260>
- **构建 CSAL 所需时间：** 少于 30 分钟。
- **完成实验所需时间：** 约 50 小时。

### A.3 说明

**如何获取。** 从 SPDK GitHub 仓库 <https://github.com/spdk/spdk> 获取源代码，并使用 v22.09 或更高版本。

**如何构建。** artifact 仓库 <https://github.com/ARDICS/CSAL_AE> 提供了关于如何构建和复现实验的详细用户指南。我们还提供了用于复现实验的脚本。注意，这些脚本仅覆盖裸设备性能（参见 §6.2）。

### A.4 其他

我们将继续在 SPDK 中维护 CSAL 项目，并定期发布新功能和优化。关于后续活动，请关注 SPDK 社区。
