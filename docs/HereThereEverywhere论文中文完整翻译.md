# 此处、彼处与无处不在：云中本地存储的过去、现在与未来

> **完整中文翻译**  
> 会议：24th USENIX Conference on File and Storage Technologies（FAST 2026）  
> 原文：*Here, There and Everywhere: The Past, the Present and the Future of Local Storage in Cloud*  
> 原论文：[FAST_2026_166_Here_There_and_Everywhere...pdf](<../papers/usenix/FAST/2026/FAST_2026_166_Here_There_and_Everywhere_The_Past_the_Present_and_the_Future_of_Local_Storage_in_Cloud.pdf>)  
> 说明：按原文章节完整翻译，保留全部图、表、实验数据和 87 篇参考文献。

Leping Yang¹、Yanbo Zhou²、Gong Zeng²、Li Zhang²、Saisai Zhang²、Ruilin Wu²、Chaoyang Sun²、
Shiyi Luo²、Wenrui Li²、Keqiang Niu²、Xiaolu Zhang²、Junping Wu²、Jiaji Zhu²、Jiesheng Wu²、
Mariusz Barczak³、Wayne Gao³、Ruiming Lu¹、Erci Xu¹\*、Guangtao Xue¹

¹上海交通大学
²阿里巴巴集团
³Solidigm

\*通讯作者：Erci Xu，邮箱：jostep90@gmail.com。

## 摘要

云本地存储凭借接近物理设备的性能和可负担的价格，已成为众多厂商广泛提供的一项热门服务。本文重新审视阿里云的云本地存储演进历程。我们系统性地分析和评估了从用户态栈到硬件卸载等不同方法的动机、架构及其优缺点。我们还探讨了本地存储的未来，包括通过集成弹性块存储（EBS）形成混合方案，以实现更好的性能、可用性和成本效率。

## 1 引言

云本地存储（即临时存储）是许多厂商广泛提供的一项服务，例如 AWS [11]、Azure [14] 和阿里巴巴 [18]。在该服务中，磁盘以物理方式连接到计算服务器，并通过虚拟化以虚拟磁盘（VD）的形式暴露给客户机虚拟机（VM）。

存储设备尤其是 SSD 一直在快速演进：近年来 IOPS 增长了两倍（从 500K [33, 61] 增至 1.5M [64]），吞吐量则从 3 GB/s（PCIe Gen3）翻倍至 6 GB/s（PCIe Gen4）。然而，要充分利用如此高的性能，对云本地存储而言仍具挑战。在阿里云，我们最初为 HDD 使用基于内核的栈；在高 IOPS 负载下，由于频繁的上下文切换，该栈无法在 SSD 上提供令人满意的性能。因此，我们以第一代基于 NVMe SSD 的云本地存储 ESPRESSO[^1] 开启了这段历程。借助 SPDK [68]，我们将该栈迁移到用户态，并使用轮询来减少上下文切换。每台服务器（12 块 PCIe Gen3 NVMe SSD）最高可提供 38.4 GB/s 吞吐量（每块 SSD 3.2 GB/s）和 5,760K IOPS（每块 SSD 480K IOPS）。然而在 ESPRESSO 中，每个线程管理一个 VD，并绑定到一个专用 CPU 核。因此，尽管 ESPRESSO 于 2017 年前后成功上线，并部署在数千台服务器上，它仍无法支持裸金属实例，CPU 利用效率较低（约为 60%），并且仍会遭遇 VM 与 hypervisor 之间的上下文切换。

[^1]: 为提升可读性，本文将三代本地盘——ESPRESSO、DOPPIO 和 RISTRETTO——命名为不同类型浓缩咖啡的名称，后一代均比前一代更浓烈。因此，LATTE 指本地盘与云盘的组合。

随后，我们开发了 DOPPIO，将虚拟化和 I/O 处理卸载到基于商用 ASIC 的数据处理单元（DPU）。每个 DPU 管理两块物理连接的 SSD。硬件辅助避免了使用宿主 CPU（即具备裸金属就绪能力），缓解了 CPU 效率低下的问题，并用快速硬件中断代替软件中断。通过 6 个 DPU（12 块 PCIe Gen3 NVMe SSD），每台 DOPPIO 服务器最高可实现 38.4 GB/s 吞吐量（每块 SSD 3.2 GB/s）和 6M IOPS（每块 SSD 500K IOPS）。我们再次成功将 DOPPIO 扩展到数千台服务器。但是，DOPPIO 仍有其局限。基于 ASIC 的 DPU 处理能力有限，因此无法充分利用具备 1.5M IOPS 的最新 NVMe SSD。此外，ASIC 固定的硬件逻辑无法很好地支持新兴云特性（例如逻辑卷管理）。虽然使用高性能 FPGA 可以缓解其中一些问题，但这会带来较高的能耗成本和资本支出（CapEx）。

2023 年，我们构建了 RISTRETTO，通过协同设计融合了片上系统（SoC）的灵活性与 ASIC 的效率。RISTRETTO 是一块带 ASIC 和 SoC 的 PCIe 扩展板（SoC 内嵌 4 个 ARM Cortex-A72 [8] 核和 64 GB DRAM）。ASIC 以模拟 NVMe 控制器的方式处理 VD 请求，使 SoC 能够访问 SSD，并封装 NVMe 数据包。SoC 提供一个可定制的块抽象层。RISTRETTO 可提供接近物理设备的性能：在 PCIe Gen4 NVMe SSD 上，单个 VD 可达 900K IOPS；8 个 VD 合计可达 7.2M IOPS。

尽管 RISTRETTO 提供的性能与物理设备相近，但其固有缺点（例如可用性和弹性较弱）使本地盘在许多场景中成为不利选择，例如需要动态扩展的大语言模型系统（LLMsys）。高性能弹性块存储（EBS）已经能够以较强的可用性和弹性提供 30µs 延迟和 1M IOPS（例如阿里云 EBS [79]），但其高得多的价格会阻碍用户将其作为替代方案。因此，我们提出一个名为 LATTE 的概念验证（PoC），将本地盘（即 RISTRETTO）与更实惠的标准 EBS 集成起来，共同作为本地存储提供服务。通过集成基于机器学习的 I/O 调度器和缓存准入控制，LATTE 兼具本地盘和 EBS 的优势，在资本支出合理增加的情况下，提供接近物理设备的性能和高可用性。

本文的贡献总结如下：

- 我们分析了现网中三代云本地存储的演进，讨论了它们的架构、优势、局限和设计权衡。
- 我们提出 LATTE，这是一种由阿里云 EBS 支持的混合本地存储方案，可同时实现接近物理设备的性能、高可用性和有竞争力的成本效益。
- 我们在系列微基准测试和由跟踪（trace）驱动的宏基准测试中，广泛评估了从 ESPRESSO 到 RISTRETTO 乃至 LATTE 的不同本地存储方案。

## 2 云本地存储：背景

**概述。** 图 1 展示了阿里云本地存储栈的典型三层布局，包括客户机层中的虚拟机（VM）、宿主操作系统层中的虚拟机监控器（hypervisor），以及硬件层中的物理磁盘。客户机 VM（又称计算实例）可以挂载一个或多个虚拟磁盘（VD）。这些 VD 由直接连接到运行 VM 的同一批物理服务器上的 SSD 或 HDD 提供（即同机部署）。宿主操作系统实现两个基本功能：虚拟化，将物理磁盘的分区封装为虚拟块设备；以及 I/O 管理，促进 VD 与物理磁盘之间的通信和数据传输。

![图 1：典型三层本地存储栈](assets/HereThereEverywhere/figure-01.png)

**图 1：典型的三层本地存储栈（§2）。**

**接近物理设备的性能。** 与典型弹性云块存储服务（例如 AWS [12] 和阿里云 EBS [19]）中的计算与存储解耦不同，云本地存储中的磁盘以物理方式连接到计算服务器，而不是通过数据中心网络连接。这种架构加快了虚拟磁盘与物理磁盘之间的数据传输。表 1 列出了企业级 NVMe SSD（物理盘）与一个云本地存储虚拟磁盘（本地 VD）之间的性能比较。可以看到，本地存储 VD 表现出与物理 NVMe SSD 相近的性能，例如由于虚拟化开销，延迟仅相差数微秒。云本地存储的一个典型用例是为云场景提供缓存，例如为内容分发网络（CDN）提供服务，以及为大数据分析存储中间结果。

| 磁盘类型 | IOPS（K，读/写） | 吞吐量（GB/s，读/写） | 延迟（µs，读/写） |
| --- | ---: | ---: | ---: |
| 物理盘 | 1,000 / 180 | 6.9 / 4.1 | 75 / 15 |
| 本地 VD | 900 / 180 | 6.7 / 4.0 | 77 / 17 |

**表 1：两类磁盘之间的性能比较（§2）。斜杠左侧指读，右侧指稳定状态下的写。物理盘数据来自一款典型的 PCIe Gen4 SSD [62]；本地存储 VD 是阿里云的 RISTRETTO。**

**弹性和可用性保障有限。** 将磁盘直接安装在计算节点上，也会导致弹性和可用性受限。首先，由于 VD 由底层磁盘提供，本地存储的弹性通常受限于 SSD 的粒度（即至少订阅一块磁盘）。此外，VD 通常不受复制或纠删码等冗余机制保护，因此责任被转移给客户端应用。例如，用户需要在多个 VM 之上构建具有三副本复制（例如 HDFS [26]、Ceph [9]）或主从复制（例如 MySQL [56]）的分布式系统，以提供数据保护和可用性。

## 3 ESPRESSO：基于 SPDK 的栈

### 3.1 基于内核的实践已逐渐过时

**栈概述。** 我们最初的本地存储栈构建在 HDD 之上。该栈使用 Virtio [60]——一种基于 KVM 的半虚拟化技术——在 VM 中的虚拟磁盘（VD）与宿主操作系统中的内核存储栈之间传输 I/O。VM 可以挂载一个由一个或多个 HDD（的某个分区）提供支持的 VD。图 2(a) 描述了带有详细步骤（以圆圈数字表示）的控制流/数据流。假设 VM 向 VD（即 `/dev/vda`）发起一个写请求。首先，客户机操作系统通过 Virtio 驱动操作虚拟 I/O 队列，以便与宿主内核中的 KVM 模块交互（①）。KVM 模块激活 hypervisor（②）来解析 Virtio 请求，然后通过内核栈向底层磁盘发起 I/O（③）。接着，HDD 将数据 DMA 写入数据缓冲区（④）。完成后，磁盘产生中断以通知宿主内核，宿主内核再将 I/O 完成结果返回给 hypervisor（⑤）。最后，hypervisor 调用 KVM（⑥）向客户机操作系统产生中断，表示 I/O 已完成（⑦）。读过程类似。

**对 NVMe SSD 不可行。** 该栈在 HDD 上运行良好，但无法在 NVMe SSD 上提供令人满意的性能。具体而言，该栈下的一个 VD 最多只能达到底层 NVMe PCIe Gen3 SSD 最大 IOPS 的 9.54%，却可能占用最高约 140% 的 CPU 利用率（即 1.4 个 CPU 核）。当 VM 挂载来自多块 NVMe SSD 的 VD 时，情况会进一步恶化。根本原因在于，NVMe SSD 的 IOPS 比 HDD 高出数个数量级，延迟也低得多。这会触发频繁且昂贵的上下文切换，进而导致严重的 CPU 争用和同步开销。注意，图 2(a) 中存在三类上下文切换，分别由 VM_Exit（①、⑦）、系统调用（③、⑥）和中断（⑤）引起。

![图 2：基于内核、ESPRESSO 和 DOPPIO 的存储栈架构比较](assets/HereThereEverywhere/figure-02.png)

**图 2：基于内核的栈（a）、基于 ESPRESSO 的栈（b）与基于 DOPPIO 的栈（c）之间的架构比较。**

### 3.2 ESPRESSO 设计

**架构。** 与内核栈相比，ESPRESSO 最显著的变化是利用存储性能开发套件（SPDK）[68] 将该栈从内核态迁移到用户态。我们再次用 VM 发起写请求的示例来说明，对应图 2(b)（以圆圈大写字母表示）。在 ESPRESSO 中，vhost-user 进程主动轮询来自客户机操作系统虚拟 I/O 队列的入站 I/O 请求（Ⓐ）。随后，Vhost 通过用户态栈将该新 I/O 转发给底层 SSD（Ⓑ）。SSD 将数据 DMA 写入数据缓冲区（Ⓒ）。与此同时，vhost-user 持续主动轮询来自 SSD 的 I/O 完成结果（Ⓓ）。最后，vhost-user 与 KVM 模块交互（Ⓔ），向客户机操作系统产生中断，表示 I/O 已完成（Ⓕ）。

**收益。** ESPRESSO 带来以下收益：

- 采用基于 SPDK 的用户态栈，并使用轮询模式事件处理，避免了由 VM_Exit（Ⓐ 对 ①）、系统调用（Ⓑ 对 ③）和中断（Ⓓ 对 ⑤）引起的频繁上下文切换。
- 将专用 CPU 核绑定到负责轮询的 I/O 线程，并为每个线程采用无共享数据结构。这提高了 CPU 亲和性，并尽量降低了 CPU 争用和同步开销的影响。
- ESPRESSO 栈主要构建在成熟的开源软件和库之上。因此，开发过程直接明了，并且拥有丰富的社区支持。

**现网部署。** 借助 ESPRESSO，我们于 2017 年上线了第一代基于 NVMe SSD 的本地存储实例，随后扩展到数万台物理服务器。ESPRESSO 栈服务器由 PCIe Gen3 NVMe SSD 提供支持。当节点使用全部 12 块 SSD 时，物理服务器最高可实现 38.4 GB/s 吞吐量（3.2 GB/s × 12）和 5,760K IOPS（480K × 12）。与基于 HDD 的栈相比，ESPRESSO 将软件开销降低了 82.35%。对于 8 个 VD（由 8 块 NVMe SSD 提供支持，这是 ESPRESSO 中我们最大的实例），使用四个核（400% CPU 利用率）时性能最高可达 3,848K IOPS，远高于相同配置下的先前设计（440K IOPS，340% CPU 利用率）。

![图 3：本地存储栈活动 CPU 使用率](assets/HereThereEverywhere/figure-03.png)

**图 3：本地存储栈中的 CPU 活跃使用率（§3.2）。结果指轮询模式软件中用于处理实际事件/请求的 CPU 周期。左图结果基于本地存储生产集群的现网统计。**

**局限。** 大规模部署之后，ESPRESSO 栈的局限性也逐渐显现。我们将其归纳为 `SWL_1-3`（软件局限性，SoftWare Limitation），具体如下。

- `SWL_1`：不支持裸金属服务。ESPRESSO 栈需要专用宿主 CPU 核来处理 I/O（即 12 块 SSD 需要 6 个核），这使我们无法在支持 ESPRESSO 的节点上，为运行高性能应用（例如 OLAP）或只是希望以最小改动将部署从线下迁移到云上的用户提供裸金属服务。这些用户期望从云上获得完全相同数量和能力的核心。
- `SWL_2`：未高效使用宿主 CPU。ESPRESSO 中的每个专用核都专门用于处理请求。然而，如图 3(a) 所示，第 99 百分位的实际利用率低于 CPU 利用率的 60%。注意，这不能简单地通过收割空闲 CPU 来运行其他任务加以弥补，因为突发 I/O 会导致 CPU 利用率不可预测（如图 3(b) 所示），而且任务上下文切换的代价很高。
- `SWL_3`：仍无法摆脱上下文切换。ESPRESSO 完成 I/O 时，SPDK 会触发 eventfd [1] 来通知 VM 请求已完成。这会因系统调用和 VM_Exit（即图 2(b) 中的 Ⓔ 和 Ⓕ）而产生额外的上下文切换，处理这些操作还需额外 5–12µs。因此，如图 4 所示，随着队列深度增加，ESPRESSO 与物理盘之间的性能差距会扩大。图 5 中原始 ESPRESSO 与在 VM 内使用轮询模式驱动的修改版 ESPRESSO（即 I/O 完成时不发生上下文切换，记为 ESPRESSO-M）的延迟分解显示，客户机操作系统和 hypervisor 的软件延迟（图中的 VM 柱）降低了 60.3%，vhost 栈的软件延迟降低了 65.6%；对于许多仍依赖中断的用户遗留应用而言，这种上下文切换不可避免。

![图 4：单盘单 FIO 作业性能比较](assets/HereThereEverywhere/figure-04.png)

**图 4：单块盘上运行一个 FIO [2] 作业时的性能比较（§3.2）。结果来自 4KB 随机读。**

![图 5：软件延迟分解](assets/HereThereEverywhere/figure-05.png)

**图 5：软件延迟分解（§3.2）。结果针对队列深度为 1 的 4KB 随机读测得。ESPRESSO-M 是采用轮询模式的修改版客户机 NVMe 驱动。注意，VM 柱包含客户机操作系统与 hypervisor 开销。**

## 4 DOPPIO：一种 ASIC 卸载存储栈

### 4.1 DOPPIO 设计

**基于 ASIC 的卸载。** 数据处理单元（Data Processing Unit，DPU）由传统 NVMe RAID 卡或 NVMe 交换机（例如 Marvell NevoX [52]）演进而来，可为主机提供虚拟化能力（例如 SR-IOV [54]）。用户可以使用 SR-IOV 创建虚拟功能（Virtual Function，VF），以模拟各种 PCI 设备（例如 NVMe SSD），并将 VF 直接挂载到 VM 中。因此，这些 DPU 有望将本地存储栈卸载到硬件，并解决 ESPRESSO 中的 SWL_1-3 限制。由于基本计算逻辑基于 ASIC 而非 CPU 核，这类 DPU 能以更低的成本和能耗提供相近的处理能力。通常，基于 ASIC 的 DPU 的成本和功耗分别约为基于 SoC 的 DPU 的 1/20 和 1/3。因此，DOPPIO 选择使用商用现成的基于 ASIC 的 DPU，而不是 SoC。

**架构。** 在 DOPPIO 中，DPU 配备 ASIC、128KB 内部 SRAM、DMA 引擎和 16 条 PCIe Gen3 通道。DPU 直接插入主机 PCIe 总线。每个 DPU 可通过片上 PCIe 根复合体（Root Complex，RC）管理两个 PCIe Gen3 NVMe SSD。进一步地，我们使用 DPU 将每个 NVMe SSD 划分为一个或多个独立命名空间，并将每个命名空间注册为一个 VF；该 VF 再通过 PCI 直通分配给 VM，作为虚拟磁盘（VD）。

图 2(c) 进一步展示了控制流/数据流及其过程。VM 向 VD 发出 I/O 后，DPU 可通过 DMA 引擎从主机取回 NVMe 请求（A），并处理硬件定义的功能（例如限流、设备共享），然后再将 I/O 转发给 SSD（C）。SSD 完成 I/O 操作后（E），DPU 通过 MSI 中断（硬件中断）通知客户机操作系统（F）。注意，DPU 的 DRAM 用作用户数据的中间缓冲区。DPU 应将数据从主机移入其中间缓冲区（B）。在 SSD 完成从中间缓冲区对用户数据的 DMA 读/写之前（D），I/O 完成不会向 VM 确认。

**收益。** 借助 DPU，DOPPIO 获得以下收益：

- DOPPIO 不需要主机 CPU 参与 I/O 处理（即支持裸金属实例，无 SWL_1），并减轻主机 CPU 利用率压力（即 SWL_2）。
- DOPPIO 通过硬件辅助虚拟化（SR-IOV）减少系统调用和 VM_Exit 的上下文切换开销（即图 2(a) 中 ESPRESSO 的 E 和 F 所表示、由软件中断引入的开销，即 SWL_3）。DOPPIO 通过 DPU 支持的硬件中断缓解这一开销。在相同测试下，图 4 和图 5 展示了 DOPPIO 带来的延迟和 IOPS 改善（接近物理性能）。
- 我们保留了通过 ASIC 单元执行硬件定义功能和管理存储设备的能力。

**现场部署。** 我们于 2019 年推出由 DOPPIO 支持的本地存储，并在随后两年（2019—2021 年）扩展到数千个节点。最大的 DOPPIO 实例提供 38.4GB/s 吞吐量（3.2GB/s × 12）和 6M IOPS（500K × 12）。此外，与 ESPRESSO 相比，由 DOPPIO 支持的服务器可提供裸金属实例，或额外提供 6 个 vCPU 核来承载普通 VM。

**限制。** 在多年现场部署中，DOPPIO 表现出以下限制（记为 HWL_1-2）。

- **HWL_1：难以跟上 SSD 的演进。** 在表 2 中，我们列出了 2017 年至 2023 年间两个企业级 NVMe SSD 型号系列（V-1 和 V-2）的 4K 随机读/写 IOPS。尽管 SSD 性能在代际之间翻倍甚至增至三倍，商用 ASIC 的迭代周期可能更长，往往会落后于 SSD 的演进。从数据上看，当一个 DPU 连接两个 Gen4 SSD 时，一个 DOPPIO VD 最多只能达到 1.3M IOPS，见图 6(a)。
- **HWL_2：对云特性的支持不足。** ASIC 通常针对特定功能进行优化，其逻辑在制造时即已硬连线。因此，与 ESPRESSO 相比，DOPPIO 不够灵活，难以纳入需要主机管理的新兴技术（例如逻辑卷管理和 ZNS [15]）。

![图 6：多盘性能可扩展性](assets/HereThereEverywhere/figure-06.png)

**图 6：** 多驱动器上的性能可扩展性（§4.1）。注意，对于 DOPPIO，吞吐量（b）受 DOPPIO 的 PCIe 通道限制（8 条 Gen3 通道）。

| SSD 型号 | 2017 读 | 2017 写 | 2020 读 | 2020 写 | 2023 读 | 2023 写 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| V-1 | 490K | 38K | 920K | 135K | 1.1M | 390K |
| V-2 | 430K | 40K | 1M | 180K | 1.5M | 250K |

**表 2：** 2017—2023 年 NVMe SSD 性能演进（§4.1）。结果指来自两家 SSD 厂商（表中记为 V1 和 V2）的 4KB 持续随机读/写 IOPS。

## 5 RISTRETTO：一种 ASIC/SoC 协同设计的存储栈

来自 ESPRESSO 和 DOPPIO 的现场经验推动我们进一步探索本地盘设计，采用软硬件协同设计，目标是：(1) 消除主机 CPU 使用，以实现裸金属就绪并避免 VM 核预留；(2) 支持中断直通，以避免管理程序处理延迟；(3) 确保性能可随 SSD 技术演进扩展；(4) 为厂商提供灵活的云特性支持。遵循这些目标，我们开发了 RISTRETTO，这是一种采用 ASIC 与 SoC 协同设计的云本地存储栈。

### 5.1 RISTRETTO 设计

图 7 展示了 RISTRETTO 的整体架构。高层来看，RISTRETTO 作为一块 PCIe 扩展卡运行，卡上安装多个 NVMe SSD，并直接连接到主机服务器。RISTRETTO 通过 SR-IOV 将 SSD 分区或整块 SSD 注册为虚拟功能（Virtual Function，VF）。每个 VF 分配给一个 VM，并作为虚拟磁盘挂载。

![图 7：RISTRETTO 架构](assets/HereThereEverywhere/figure-07.png)

**图 7：** RISTRETTO 架构（§5.1）

RISTRETTO 有两个主要组件：ASIC 和 ARM SoC（见图 7 右侧）。ASIC 包含 DMA 引擎和片上存储器，用于存储卸载和加速。SoC 配备 ARM Cortex-A72 [8] 处理器（4 核，主频 2.50GHz）和 64GB DRAM，用于运行 Linux 操作系统和软件栈。ASIC 与 SoC 通过内部 PCIe 总线互连，并集成在一块定制 PCIe 板上；该板具有 32 条 PCIe Gen4 通道，通过 PCIe 根复合体连接到主机服务器，并通过 PCIe 端点管理 SSD。我们使用 ASIC 逻辑元件实现所提出的硬件设计，该设计支持超过 1,000 个用于 NVMe 控制器模拟的 VF。硬件对模拟的 NVMe 寄存器和 I/O 完成事件采用轮询（round-robin polling）。

下面介绍 ASIC 虚拟化后端和基于 ASIC 的 SSD 驱动设计（图 8 中上方和下方的蓝色区域），并描述 SoC 上的运行时软件（图 8 中的黄色区域）及其块抽象层如何支持云特性。

**ASIC 虚拟化后端。** RISTRETTO 中的 ASIC（见图 8 上方蓝色区域）提供虚拟化后端功能。(1) 它可以将虚拟功能配置为虚拟 NVMe 设备，并作为标准 NVMe 存储分配给 VM。(2) VM 的 I/O 完成通知使用 MSI；这些 MSI 由 ASIC 通过 PCIe 子系统向特殊主机地址执行 DMA 写而触发。(3) 为从客户机 VM 传输 NVMe 命令，ASIC 获取新的命令偏移，向对应的主机内存范围发起 DMA 读，并将 I/O 完成写入主机中的 NVMe CQ 内存范围。此外，ASIC 建立带虚拟队列（VQ）的 ASIC 到 SoC 通道，用于传输用户请求。

**基于 ASIC 的 SSD 驱动。** RISTRETTO 通过 ASIC 建立 SoC 到 ASIC 通道（见图 8 下方蓝色区域），并通过虚拟队列与 SoC 交互。ASIC 将数据封装到物理区域页（PRPs）或分散聚集列表（SGL）中，从而将块请求转换为标准 NVMe 请求。ASIC 通过将 DMA 路由到客户机操作系统来实现直接数据传输（零拷贝）。当 SSD 通过 PCIe 总线向 SoC 发起 DMA 请求时，ASIC 会将该 DMA 请求路由到主机内存空间。

**SoC 上的运行时软件。** 运行时软件构建于 ARM SoC 上的 SPDK 应用框架中（见图 8 黄色区域），持续轮询来自虚拟队列的传入 I/O，以与 ASIC 交互，并通过 ASIC 到 SoC 通道确定队列映射；RISTRETTO 在绑定到专用 CPU 核的线程上注册 SPDK 轮询器，用于 I/O 获取。此外，我们设计了两项软件功能：(1) 将块抽象层实现为 SPDK BDEV（块设备），用于处理常见块 I/O 和云特性，从而支持高级存储特性，包括逻辑卷管理（LVM）、RAID、缓存（Caching），以及面向 ZNS SSD [15] 等新硬件设备的闪存转换层（FTL）。(2) 运行时软件通过 SoC 到 ASIC 通道与 ASIC 交互，并使用 SPDK 轮询器反复轮询虚拟队列以检查 I/O 完成。为尽量减少 CPU 负载，运行时软件被设计为只处理块级请求，并将块请求直接转发给 ASIC。

**多队列支持。** 对于 RISTRETTO 中的每个块设备，运行时软件在 ASIC 到 SoC 通道和 SoC 到 ASIC 通道中分配多个虚拟队列，其数量与 VM 的 NVMe 队列数匹配。例如，如果客户机操作系统启用多个队列对（例如 4 个 NVMe 队列），RISTRETTO 运行时会在 ASIC 到 SoC 通道中分配四个虚拟队列用于 VM 通信，并在 SoC 到 ASIC 通道中分配四个虚拟队列用于底层 SSD 通信。

![图 8：RISTRETTO 设计](assets/HereThereEverywhere/figure-08.png)

**图 8：** RISTRETTO 设计（§5）

### 5.2 RISTRETTO 数据流

我们结合图 8 用一个示例说明 RISTRETTO 中的典型 I/O 过程（以大写字母标识）。首先，用户应用通过 NVMe 驱动向虚拟磁盘发送 I/O 请求（A）；该驱动将 NVMe 命令提交到提交队列（SQ），并用当前 SQ 尾指针更新虚拟门铃寄存器（映射的 ASIC BAR）。

其次，RISTRETTO NVMe 控制器收到门铃通知，并使用其 DMA 引擎取回新的 NVMe 命令（B）。需要主机 IOMMU 来完成从客户机内存到主机内存的地址转换。然后，NVMe 控制器解析 NVMe PRP/SGL，将其转换为块 I/O（bio），并提交到 ASIC 到 SoC 通道中的虚拟队列（VQ）（C）。

第三，运行时软件从 VQ 轮询请求，获取新的 I/O 请求，并将其提交到块抽象层（D）。在块抽象层中，RISTRETTO 执行云特性。例如，RISTRETTO 中的主机侧 FTL 通过 B+ 树索引将 ZNS SSD 的逻辑块地址（LBA）转换为物理块地址（PBA）。

第四，RISTRETTO 将新的块 I/O 转发到 SoC 到 ASIC 通道的 VQ（E）。ASIC 反复检查来自 VQ 的传入请求（F），将接收到的块请求封装为标准 NVMe 数据包（例如 PRP 和 SGL），并通过标准 NVMe 队列对与 NVMe SSD 交互。

第五，SSD 收到门铃通知，并从 RISTRETTO 的 DRAM 中取回 NVMe 命令（G）。解析命令后，SSD 发出 DMA 请求（H），ASIC 捕获该请求并将其路由到客户机操作系统中的用户数据缓冲区（I）。

最后，I/O 完成后，SSD 将 I/O 返回给 NVMe 队列对（J）。收到 I/O 完成后，ASIC 解析 NVMe 请求，并将已完成的请求移入 VQ（K）。运行时软件反复轮询 VQ，并为云特性处理块级完成。之后，运行时软件将已完成的请求移入 VQ（L）。RISTRETTO NVMe 控制器主动轮询 ASIC 到 SoC 通道中的 VQ 以检查响应（M），并通过 DMA 将已完成的 I/O 返回到主机的 NVMe CQ（N），随后向客户机操作系统发出硬件中断。

**收益。** 这里我们从定性角度总结 RISTRETTO 的优势，并在 §7 中进行评估。

- 与 DOPPIO 类似，RISTRETTO 将整个 I/O 栈卸载到 DPU（ASIC 和 SoC）。因此，RISTRETTO 不依赖主机 CPU（无 SWL_1-2）。
- 受 DOPPIO 硬件中断机制的启发，我们使 ASIC 能通过使用 Intel VT-D 的 PCI 直通，直接向客户机操作系统注入硬件中断（MSI）（即缓解 SWL_3）。
- 重新设计 ASIC 以利用高度并行执行，提高了适应存储设备演进的计算能力（即 HWL_1）。
- 利用 SoC CPU 的通用性实现云定义特性，例如 LVM 和 FTL（即 HWL_2）。
- 通过卸载 ASIC 与 SoC 之间的组件和交互，与仅使用 SoC 卸载的方案（§4.1 中成本更高的选项）相比，RISTRETTO 以优化后的总拥有成本实现了更强的计算能力。

**现场部署。** 我们于 2023 年推出 RISTRETTO 本地存储实例，至今已将部署规模扩展到数千个节点。最大的 RISTRETTO 实例由 8 个 NVMe SSD 支持，对应 8 个 VD，存储容量为 30.72TB（3.84TB × 8）。一个 RISTRETTO 实例中的所有 VD 可提供总计 48GB/s 的吞吐量（6GB/s × 8）和 7.2M IOPS（900K × 8），相较 DOPPIO 将每个 VD 的 IOPS 提高了 80%，同时通过基于 SoC 的卸载节省更多 CPU 资源，并提供 LVM 和 FTL 等云定义特性。

**限制。** 尽管 RISTRETTO 已实现接近物理性能并具备灵活的云特性支持，但它在某些场景中仍有局限（记为本地盘限制，即 LDL_1-3）。

- **LDL_1：可用性。** 本地盘发生故障时（例如年故障率约为 0.44% [65]），本地存储用户通常可以容忍数据丢失，因为用例通常是承载缓存数据（例如 CDN）。然而，我们观察到用户往往仍会经历小时级的服务不可用。这是因为用户可能拥有多个本地 SSD，并要求它们全部正常运行才能运行其服务。在这种情况下，虽然我们可以分配一个带 SSD 的新节点，但用户仍可能需要将数据从其余正常工作的本地盘迁移到新节点，从而产生高开销。因此，本地存储用户仍然希望磁盘具备高可用性。
- **LDL_2：弹性。** 近期许多应用场景需要高度弹性的存储容量（例如持久化临时检查点、在 LLMsys 中拉取模型参数和 KV 缓存）。物理共置使磁盘无法向上扩展（上限受 SSD 容量限制）。
- **LDL_3：可访问性。** 一个不太广为人知的事实是，本地存储仅限于存在主要本地存储用户（拥有超过 1K 块磁盘）的某些地域。这是因为物理共置不同于云盘的计算存储分离，会限制可访问性，并可能因用户不足而导致广泛利用率不足。

## 6 本地存储的未来

RISTRETTO 的局限性凸显出，需要解决本地存储在可扩展性、可用性和灵活性方面的问题。幸运的是，这些关键特性正是弹性块存储（Elastic Block Storage，EBS）的固有优势；EBS 是下文提出的本地存储未来形态中的关键组件，这些形态包括阿里巴巴 EBS 的性能优化版本 EBSX，以及本地盘与云盘组合而成的存储栈 LATTE。

### 6.1 将 EBSX 用作本地存储

**概述。** 弹性块存储（EBS）是现代云（例如 AWS [12]、Azure [13] 和阿里云 [19]）的基础组件。它以虚拟块设备的形式提供存储服务，具备高性能、高可用性和弹性，因此吸引了我们将其作为本地存储的替代方案。下面概述阿里巴巴 EBS 架构 [79]。

- 阿里巴巴 EBS 的计算端由多台服务器组成，每台服务器运行一个客户端，并可承载若干台 VM。一台 VM 可以挂载一个或多个 VD。用户可以将 VD 作为块设备访问，宿主服务器则通过客户端将 I/O 请求转发到存储集群。
- 存储端在自研分布式文件系统 [50] 之上使用专用存储服务器。这些服务器采用日志结构设计，将 VD 写入转换为文件系统中的仅追加写入，并在该文件系统中以三副本或在线纠删码（EC）压缩格式存储数据。

**将 EBSX 用作本地存储的优劣。** 与物理共置的本地存储相比，得益于计算与存储解耦，EBS 天然提供更好的可用性、可扩展性和可访问性（即缓解 LDL_1-3）。此外，阿里云还提供了名为 EBSX 的高性能版本；借助持久内存（PMem）和 100Gbps 高速网络 [79]，EBSX 可实现 30µs 延迟、6GB/s 吞吐量和最高 1M IOPS。遗憾的是，这种方案会带来高得多的价格。例如，在性能和容量相当的情况下，一块 1M IOPS/4TB 容量的 EBSX 虚拟盘价格可能达到本地盘（RISTRETTO）的约 20×[^2]。除了使用昂贵硬件之外，另一个关键因素是 EBS 提供好得多的数据可靠性（例如通过纠删码或三路复制实现），而这对于本地存储场景而言往往过度。

[^2]: 本文中的所有价格均基于标价。

![图 9：本地-云组合 LATTE 架构](assets/HereThereEverywhere/figure-09.png)

图 9：本地-云组合：LATTE 架构（§6.2）

### 6.2 LATTE：本地盘与云盘组合存储

EBSX 高得多的价格标签当然会让许多人不愿采用云盘作为替代方案。然而，这也促使我们不要只依赖高性能 EBSX，而是将本地盘与更具成本效益的云盘组合起来，共同作为一种本地存储解决方案。前端（即本地盘）可以作为高性能缓冲区，吸收 I/O、控制尾延迟并缓存热数据。后端则由更具成本效益的 EBS 支持。

基于这一想法，我们提出了 LATTE。分层/混合存储并不一定是新概念（例如 Ziggurat [82]、NOVA [73]、Flashield [22]），但许多工作需要进行根本性改动，不适合我们的用户态栈。例如，Flashield 构建在 Memcached [3] 之上，而 Ziggurat 需要修改内核。因此，我们选择基于 CSAL [85] 构建 LATTE；CSAL 是一个开源 SPDK 存储加速框架，由我们与 Solidigm 共同开发，并已在我们站点广泛部署。CSAL 使用高性能 Optane 吸收所有传入的写 I/O，将其压实为固定大小的块，再追加到下层 QLC SSD。

LATTE 对 CSAL 的利用方式是：用本地盘（即 RISTRETTO）替换 Optane，并用远程云盘替换 QLC SSD。此外，我们进一步改进了三个部分。第一，我们集成机器学习（ML）分派器，以判断传入 I/O 应存储在前端（即本地盘）还是后端（即云盘）。第二，我们使用 S3-FIFO [76] 结构代替经典 LRU，以实现更好的缓存。第三，我们移除了日志结构压实和 GC，因为云盘本身已经原生支持这些能力 [79]。

**关键流程。** 在高层次上，下面以图 9 所示为例说明写入和读取步骤：

- 对于写路径（图 9(a)），存在写入缓存和绕过缓存写入两种路径。当应用发送写 I/O 请求（Ⓐ）时，该请求首先被路由到 ML 分派器模块（Ⓑ）。随后，每次 I/O 的推理会指导请求写入缓存（Ⓒ）或后端（Ⓓ）。这有助于处理前端磁盘故障：此时请求会被自动路由到后端。写 I/O 完成后，更新逻辑到物理（L2P）地址表，记录数据是写入后端（Ⓕ）还是缓存（Ⓖ），并通知 VM（Ⓗ）。注意，前端还会定期聚合写入并刷写到后端（Ⓔ）。
- 对于读路径（图 9(b)），我们使用 S3-FIFO 的三个 FIFO 队列结构 [76]，记录频繁访问的数据块，并将其从 EBS 提升到基于 RISTRETTO 的本地缓存。具体而言，读请求首先检查 L2P（Ⓑ），以确定数据位于前端（Ⓒ）还是后端（Ⓓ）。如果数据在缓存中，则直接返回给 VM（Ⓔ）。否则，准入控制器会评估该数据块是否应被提升到缓存（Ⓘ）。如果该块被频繁访问，则将其发送给 VM（Ⓕ），同时插入缓存（Ⓙ）。当缓存空间不足并触发压实时，系统会评估该数据块是否值得保留在缓存中（Ⓖ）。如果它缺乏保留价值或已经失效，则将其淘汰到后端（Ⓗ）。每当数据块被提升或淘汰时，都会及时更新其对应的 L2P 映射，以确保数据一致性（Ⓚ）。

注意，LATTE 可以维持写入顺序。写入缓存和刷写到后端这两条路径都采用仅追加模式，并且二者在压实期间的写入顺序相同。该机制避免了传统回写方法 [41,59] 中与乱序淘汰和数据不一致相关的问题。此外，L2P 映射会持续跟踪数据的最新位置，以确保读一致性，这与 CSAL 中的数据管理方式相同。

**基于 ML 的分派器。** LATTE 实现高性能的关键在于 I/O 路径选择，以避免后端设备拥塞。受近期使用机器学习模型预测 I/O 延迟的研究（例如 LinnOS [27] 和 Heimdall [44]）启发，我们构建了一个轻量级、基于 ML 的 I/O 分派模型，包括以下内容：

- 模型输入/输出。我们采集每次 I/O 的缓存与后端延迟、I/O 大小以及队列深度（QD）轨迹。模型以滑动窗口（默认 5 个 I/O）作为输入，输出二分类结果（即把 I/O 转发到缓存或后端）。我们通过比较缓存、后端延迟以及 QD 拥塞情况来标注滑动窗口，使模型能够学习用于避免 I/O 阻塞的最优路由选择。
- 模型选择。我们选择线性 SVM [23] 来实现快速边界学习，推理延迟最多为 200 ns，这一开销可以忽略不计（即 SSD 延迟高于 10 µs）。模型的稀疏参数（5×6 输入对应 30 次权重更新）占用不到 1KB 空间，即使在 1M IOPS 下，CPU 开销也低于 10%。
- 模型重训练。考虑到 I/O 模式的变化，我们每 60 秒采集一次 LATTE 的吞吐量和平均延迟，用于统计分析。如果方差高于预定义阈值（默认 10%），我们就使用短 I/O 轨迹重新训练模型，并相应更新权重。鉴于轨迹数据集规模较小且模型轻量，该过程平均仅需 5s。

我们提供了一个关于快速有效重训练过程的详细示例。如图 10 所示，我们在一个 LATTE VD 上以 800MB/s 运行写任务，并在 120 秒后将吞吐量提高到 1.6GB/s。模型参数在开始时随机初始化。在 60s 时（a），模型采集 I/O 轨迹，并在几秒后更新权重，从而使延迟下降。在 120s 时（b），由于吞吐负载翻倍，延迟显著上升。再过 60s 后（c），监控器检测到吞吐量变化，并使用过去 60s 采集的轨迹在几秒内重新训练模型，从而大幅降低延迟。

![图 10：机器学习模型权重更新导致的平均延迟变化](assets/HereThereEverywhere/figure-10.png)

图 10：吞吐率变化时，ML 模型权重更新所引起的平均延迟变化。结果在 4KB 随机写任务、吞吐量从 800MB/s 到 1.6GB/s 的条件下测试。

**准入与淘汰。** 我们基于 Solidigm AppendCache [5] 实现缓存准入和淘汰控制；Solidigm AppendCache 将基于 S3-FIFO 的三队列结构集成到 SPDK 中。首次读未命中时，数据块不会被立即插入缓存。相反，它会记录在一个仅维护 I/O 元数据的候选队列中；只有当该块作为准入候选被访问超过一次时，才会被提升到缓存。这种设计旨在解决如下问题：整个 I/O 轨迹中较短的请求子序列（例如 10%）通常具有更高比例的“一次性命中”（one-hit-wonder，例如 72%）；该比例表示轨迹中仅被请求一次的对象占比 [76]。当缓存占用超过容量阈值并触发淘汰时，淘汰控制器会参考访问记录，只将最近访问过的数据块保留在缓存中，从而提高缓存中热数据的比例。结果表明，在实际在线 I/O 轨迹中，LATTE 的缓存设计实现了超过 82% 的读命中率，并且在读写混合的数据库工作负载中性能接近 EBSX（详见 §7.3）。

**优势。** 通过构建本地盘与云盘的混合存储栈，LATTE 将实现以下优势：

- 可负担成本下的高性能。LATTE 利用本地盘卸载突发 I/O 并控制尾延迟，同时使用更具成本效益的标准 EBS 作为后端。我们的评估表明，LATTE 的性能可与 EBSX 相当，而标价仅为其 1/5 至 1/10（见 §7.4）。
- 可用性。LATTE 中的所有数据最终都会通过压实或刷写被路由到 EBS 后端。因此，长期来看，LATTE 可以实现与标准 EBS 相同的可用性和可靠性保证。在回写模式下，磁盘崩溃时本地盘中未刷写的数据可能会丢失，但 LATTE 仍可通过路由到后端进行访问（即不存在 LDL_1）。此外，用户可以发出 O_DIRECT/O_SYNC 命令，以触发 LATTE 的写穿模式，确保数据始终在 EBS 上有一份副本，从而实现更强的持久性。
- 弹性。本地盘与云盘的组合使 LATTE 能够（临时）扩展到容量更大的后端。此外，我们的 EBS 具备 IOPS 伸缩能力，使 LATTE 可以弹性增加或减少 IOPS（上限为 1M IOPS），从而缓解 LDL_2。
- 可访问性。由于用户不再依赖本地盘提供容量（即容量由 EBS 提供），我们可以将一个本地盘共享并切分为多个 LATTE 实例。新兴的高带宽 SSD 进一步促进了这一点（例如 PCIe Gen5 SSD 可提供 14 GB/s 带宽 [63]）。因此，厂商可能不再需要为每个节点配备 8-12 块 SSD，而只需一块 SSD 即可支持 LATTE，从而带来更好的可访问性（即缓解 LDL_3）。

**未来工作。** 目前，LATTE 仍是一个概念验证（PoC），尚未在现场部署。在开发过程中，我们也识别出了若干挑战。我们还将发布现场轨迹，希望社区能够合作并探索这一方向上的机会。

- 服务质量。一个本地盘可以在多个 LATTE 实例之间共享。在同时发生 I/O 突发时，用户可能会经历明显的性能下降。因此，由于工作负载特性不断变化，厂商很难维持 QoS。
- 更低的成本。回想一下，EBS 价格的一个关键因素包括冗余（EC 或复制）。鉴于本地存储用户并不要求高可靠性，因此我们对构建可靠性支持更弱的 EBS 以进一步降低资本支出的可能性很感兴趣。
- 更智能的路由/缓存。我们现有的 ML 分派器实现可以达到 95.6% 的精度，而在我们的 I/O 轨迹中，带数据提升的缓存可以将平均命中率提高到 87.3%。其他方法（例如 [27,72,81]）虽然可能提供更好的 I/O 准入控制或更高的读命中率，但通常会在计算和时间两方面带来更高开销。

## 7 评估

### 7.1 实验设置

**候选方案。** 我们测试三类本地存储：本地磁盘（即 ESPRESSO、DOPPIO 和 RISTRETTO）、物理磁盘（即一款具有代表性的企业级 NVMe SSD 型号 M-1，三个本地磁盘方案均使用该磁盘[^3]，并将其作为性能上界），以及云盘（即标准 EBS、EBSX 和 LATTE）。需要注意，LATTE 的缓存部分使用 RISTRETTO。

**环境。** 表 3 给出了测试平台的详细信息。对于三代本地磁盘，我们使用一台 VM 挂载最多 8 个虚拟磁盘（VD），其中每个 VD 分别由一块底层本地磁盘独立提供后端存储。在 128 个超线程 vCPU 核中，我们将 120 个核分配给 VM，并把其余 8 个核保留给 SPDK；三代本地存储栈均采用这一配置。对于云盘，一台 VM 只能挂载一个 EBS VD 进行测试，因为其性能（吞吐量/IOPS）受网络带宽限制，而不受所挂载 VD 数量的限制；标准 EBS 的网络带宽为 4GB/s，EBSX 为 6GB/s。对于 LATTE，我们通过定制的 CSAL FTL 将一个 RISTRETTO 和一个标准 EBS 组合起来，并将其作为 SPDK 块设备挂载到 VM 中。对于物理磁盘，我们始终使用主机操作系统进行测试（即不使用 VM）。

**表 3：实验系统配置。** 我们启用 Xeon CPU 的超线程技术。主机可见 128 个超线程核心（线程）；其中每个核心都可以配置为 VM 的 vCPU 核，或在主机上运行软件。

| 组件 | 配置 |
|---|---|
| CPU | Intel Xeon CPU @ 2.90GHz（64 核） |
| 内存 | 16 × 64GB DDR4 DRAM |
| 存储 | 8 × 3.84TB PCIe Gen4 SSD |
| 操作系统 | Linux CentOS Kernel 4.19 |
| VM | 120 vCPU、1TB 内存、SSD/虚拟磁盘 |

### 7.2 微基准测试

**设置。** 我们使用直接模式 FIO [2]（即设置 `"direct=1"`），并以 libaio 作为 I/O 引擎来生成工作负载。所有候选方案均采用相同流程进行预处理：先执行两次全盘顺序写，随后执行 8 小时的 4KB 随机写。除受垃圾回收（GC）影响的写 IOPS 实验外，后续所有实验均采用这一预处理。所有实验重复三次并取平均值。我们关注三个指标：延迟、IOPS 和吞吐量。对于延迟和 IOPS 测试，我们使用一个 FIO 作业，在（虚拟）磁盘的整个 LBA 范围内发送 4KB 随机读或写请求；随后测量延迟和 IOPS 随队列深度（QD）从 8 增加到 128 的变化。对于吞吐量测试，我们使用一个 FIO 作业，在 QD 为 128 时生成 128KB 顺序读写 I/O。根据 §7.3 中轨迹分析的命中率，我们将 LATTE 的默认读命中率设为 75%。所有测试均以 60 秒的 `ramp_time` 开始，以预热测试环境，并为初始化 LATTE 的机器学习模型提供 I/O 轨迹。此外，我们在表 4 中汇总了本地磁盘在单 VD 和 8 个 VD 上测试得到的最大读性能，并在图 15 中给出了跨多个 VD 和物理磁盘的读扩展性结果。

**表 4：阿里巴巴本地存储栈的性能评估（§7.2）。** 结果分别对应 1 个 VD 和扩展到 8 个 VD 时的最大 4KB 随机读 IOPS，以及 128KB 顺序读吞吐量。

| 存储栈 | 1 VD 读 IOPS（K） | 8 VD 读 IOPS（K） | 1 VD 吞吐量（GB/s） | 8 VD 吞吐量（GB/s） |
|---|---:|---:|---:|---:|
| ESPRESSO | 572 | 4,608 | 6.5 | 51.5 |
| DOPPIO | 661 | 5,281 | 4.1 | 31.2 |
| RISTRETTO | 949 | 7,385 | 6.7 | 53.4 |

![图 11：不同队列深度下的读延迟](assets/HereThereEverywhere/figure-11.png)

**图 11：不同队列深度下的读延迟比较（§7.2）。** 测试持续 600 秒。工作负载在记录性能数据前运行 60 秒（FIO `ramp_time`）。结果来自 4KB 随机读。（a）平均延迟；（b）P99.9 尾延迟。

**读延迟。** 图 11 给出了平均读延迟（a）和 99.9 分位尾延迟（b）。除更高的 99.9 分位尾延迟外，DOPPIO 的结果与其他方案相当，而 ESPRESSO 表现出最高的延迟。RISTRETTO 在各个队列深度下都接近物理磁盘的性能。这表明 RISTRETTO 中的两条 NVMe 命令路径（VM→ASIC-SoC→SSD）只会引入很小的延迟，而 DOPPIO 则增加了数据 DMA 开销（VM→DPU）。ESPRESSO 受到软件中断的影响（参见 §3.2 中的 SWL_3），在深队列深度下尤其明显。标准 EBS 因两跳网络开销而表现出最差延迟，而 EBSX 通过持久内存（PMem）和高速互连接近本地磁盘。LATTE 的结果则较为混合：平均延迟与 EBSX 相当，但由于请求可能被路由到后端 EBS，尾延迟仍然较高。

![图 12：不同队列深度下的写延迟](assets/HereThereEverywhere/figure-12.png)

**图 12：不同队列深度下的写延迟比较（§7.2）。** 持续测试时间（600 秒）和 FIO `ramp_time`（60 秒）与读延迟测量相同。结果来自 4KB 随机写。（a）平均延迟；（b）P99.9 尾延迟。

**写延迟。** 图 12 给出了写延迟（平均延迟（a）和 99.9 分位延迟（b））。除 QD 为 128 的情况外，RISTRETTO 和 DOPPIO 都表现出接近物理磁盘的性能。ESPRESSO 因软件开销和双重 DMA 而具有最高延迟。标准 EBS 的延迟最差，而 LATTE 通过基于机器学习的调度实现了最低延迟。由于 GC 的影响，所有本地磁盘在 QD 为 128 时的 99.9 分位尾延迟都超过 1ms。

![图 13：不同队列深度下的 4KB 随机读写 IOPS](assets/HereThereEverywhere/figure-13.png)

**图 13：不同队列深度下的 4KB 随机读写 IOPS 比较（§7.2）。** 持续测试时间和 FIO `ramp_time` 与延迟测量相同。（b）中的写 IOPS 受 SSD 垃圾回收的上限约束。（a）读；（b）带 GC 的写；（c）不带 GC 的写。

**读 IOPS。** 图 13(a) 给出了读 IOPS 结果。物理设备始终提供最高的 IOPS，其后依次是 RISTRETTO、DOPPIO 和 ESPRESSO。得益于 ASIC 的处理能力以及通过多个虚拟队列实现的并行执行，RISTRETTO 始终能够达到接近物理设备的 IOPS。与其他方案相比，ESPRESSO 的性能明显更低，这印证了我们关于上下文切换影响的论点（即 §3.2 中的 SWL_3）。对于云盘，标准 EBS 由于两跳网络和带宽限制，IOPS 始终最差。EBSX 在达到 PMem 上限之前取得了好得多的结果。LATTE 由于有效的数据提升机制，并充分利用缓存和后端，具有最佳 IOPS。

**写 IOPS。** 对于填满 VD 后的随机写 IOPS（图 13(b)），本地磁盘再次表现出与物理磁盘相似的 IOPS。当 SSD 进入稳定状态（GC 被激活）时，随机写 IOPS 约为 230K。图 13(c) 表明，在未触发 GC 时，RISTRETTO 可以达到物理 SSD 的 IOPS 上限。相反，EBS 存储架构由于内部采用仅追加语义和统一的垃圾回收管理，避免了 GC 的影响。因此，EBSX 和 LATTE 在随机写中取得了高得多的 IOPS（图 13(b)）。

![图 14：队列深度 128 下的读写吞吐量](assets/HereThereEverywhere/figure-14.png)

**图 14：相同队列深度 128 下的读写吞吐量比较（§7.2）。** 测试在 60 秒 `ramp_time` 后持续 600 秒。结果来自 128KB 顺序读写。

**吞吐量。** 在图 14 中，除 DOPPIO 的读带宽外，所有本地磁盘都能跑满 Gen4 SSD。DOPPIO 在一块 Gen4 SSD 上仅达到约 4.1GB/s 的吞吐量（仅为物理磁盘的 59.4%），这是由于其 PCIe 通道限制（每块 SSD 仅使用 4 条 PCIe Gen3 通道）。标准 EBS 和 EBSX 的吞吐量受各自网络带宽限制，分别为 4GB/s 和 6GB/s。得益于双路径调度和准入控制，LATTE 在 75% 命中率下实现了高得多的 8.9GB/s 读带宽和 7.8GB/s 写带宽。

![图 15：读可扩展性](assets/HereThereEverywhere/figure-15.png)

**图 15：读扩展性比较。** 结果包括最大 4KB 随机读 IOPS（a）和 128KB 顺序读吞吐量（b）。

**扩展性。** 图 15(a) 表明，得益于 ASIC 强大的计算能力和并行执行设计，随着 SSD 数量增加，RISTRETTO 始终能够匹配物理磁盘的 IOPS。此外，由于 VM 与主机之间的软件中断（即 §3.2 中的 SWL_3），ESPRESSO 的 IOPS 始终较低。DOPPIO 由于计算能力有限（如 §4.1 的 HWL_1 所述，每个 DPU 的计算能力为 1.3M），其 IOPS 低于物理磁盘和 RISTRETTO。图 15(b) 表明，除 DOPPIO 外，所有候选方案都能提供接近物理磁盘的性能。原因在于，与 IOPS 或延迟不同，吞吐量——尤其是在顺序写下——受虚拟化的影响往往较小。由于 SSD 在物理上连接的是 DPU 而不是主机（即 §4.1 中的 HWL_1），DOPPIO 遭受了相当大的吞吐量损失。

![图 16：不同命中率下 LATTE 的读 IOPS 与延迟](assets/HereThereEverywhere/figure-16.png)

**图 16：不同命中率下 LATTE 的读 IOPS 和延迟比较（§7.2）。** 命中率通过向 LATTE 缓存填充不同比例的数据来构造。结果来自固定命中率下的 4KB 随机读。（a）IOPS；（b）平均延迟。

![图 17：不同命中率下 LATTE 的读吞吐量](assets/HereThereEverywhere/figure-17.png)

**图 17：不同命中率下 LATTE 的读吞吐量比较（§7.2）。** 数据构造方法和配置与图 16 相同。

**不同缓存命中率下的 LATTE。** 我们分别测试 LATTE 在 0%、25%、50%、75% 和 100% 读命中率下的表现，并在前述实验设置下将其 IOPS、平均延迟和吞吐量与 RISTRETTO 和 EBSX 进行比较。在图 16 中，LATTE 的读 IOPS 随命中率逐步提高，而平均延迟逐步下降；由于 RISTRETTO 作为缓存提供的性能远高于标准 EBS，LATTE 在 75% 命中率时甚至优于 RISTRETTO。在图 17 中，当命中率达到 50% 时，LATTE 的带宽进一步超过 RISTRETTO 和 EBSX，因为 LATTE 同时使用了前端和后端的聚合带宽。有趣的是，当命中率达到 100%（即所有请求都在前端命中）时，IOPS 和吞吐量都低于 75% 命中率场景，因为此时数据只能从 RISTRETTO 读取，而后端 EBS 带宽没有被利用。

### 7.3 宏基准测试

**回放现场轨迹。** 我们在每个候选方案上回放来自三个生产集群部署的三条现场 I/O 轨迹进行评估，包括社交网络（轨迹 1）、AI 模型推理（轨迹 2）和大数据 Shuffle（轨迹 3）。I/O 轨迹的基本信息如表 5 所示。图 18 表明，本地磁盘的延迟低于标准 EBS 和 EBSX。这是可以理解的，因为本地磁盘与 VM 在物理上位于同一位置；但另一个因素是大量突发 I/O 会加剧网络附加存储的延迟峰值。有利的一面是，LATTE 可以利用机器学习调度器和准入控制器，借助缓存吸收短期突发请求，从而显著降低写延迟，因此比同类云盘方案提供好得多的结果。值得注意的是，三条轨迹的读命中率分别达到 90.23%、88.79% 和 82.80%，表明 LATTE 能够有效地将频繁访问的数据提升到本地存储缓存中。

**表 5：三条 I/O 轨迹的基本信息（§7.3）。** 我们从现实世界的不同在线场景中采样了三条轨迹。I/O 轨迹的总读/写覆盖大小达到 TB 级，持续时间为 2–8 小时。

| 名称 | 持续时间 | I/O 数量 | 轨迹大小 |
|---|---:|---:|---:|
| 社交网络 | 2 小时 | 2,592,118 | 1,019.33 GB |
| AI 模型推理 | 8 小时 | 52,134,142 | 1,024.00 GB |
| 大数据 Shuffle | 6 小时 | 83,861,317 | 2,568.79 GB |

![图 18：不同存储类型上的轨迹回放](assets/HereThereEverywhere/figure-18.png)

**图 18：不同存储类型上的轨迹回放（§7.3）。** 每条轨迹覆盖超过 1TB 的块大小，并持续数小时。不同轨迹呈现出不同的读/写延迟结果。（a）读延迟；（b）写延迟。

**基于 MySQL 的 Sysbench。** 对于每个候选方案，我们启动一个实例作为 MySQL [56] 服务器，并运行 SysBench [69]。我们准备的数据库包含 10 张表，每张表有 1 亿行，总计 240GB。MySQL 服务器运行在采用 XFS [29] 文件系统的 VD 上。我们使用 SysBench 工具，以 4 个线程对候选方案进行只读、只写和读写混合工作负载的基准测试。图 19 给出了 QPS（每秒查询数）和每次查询的平均延迟。在只读和混合工作负载中，RISTRETTO 在所有类别中都占优。例如，在只读工作负载中，RISTRETTO 相较 DOPPIO 和 ESPRESSO 分别实现了 1.22 倍和 1.77 倍的 QPS 提升，并分别降低了 17.97% 和 43.75% 的延迟。除只读工作负载外，LATTE 的 QPS 接近 EBSX；在只读工作负载中，EBSX 能够充分利用其 PMem 作为高速读缓存。值得注意的是，在只写工作负载中，LATTE 的 QPS 和延迟甚至优于 RISTRETTO。这验证了在机器学习调度下，LATTE 能够充分利用缓存降低写延迟，并在写旁路设计中同时利用本地存储和云 EBS 存储的带宽。

![图 19：本地存储实例上的 MySQL 性能](assets/HereThereEverywhere/figure-19.png)

**图 19：本地存储实例上的 MySQL 性能（§7.3）。** 在每个实例上测试的 MySQL 数据库均准备为 10 张表、每张表 1 亿行（总计 240GB 数据），随后执行只读、只写和读写混合工作负载测试。（a）MySQL QPS；（b）MySQL 延迟。

### 7.4 资源消耗

**表 6：用户购买不同存储产品时 4TB 容量的月度价格（§7.4）。** 本表展示了单 FIO 作业评估（§7.2）中测试的不同存储栈类型的最大读 IOPS 和吞吐量性能，以及它们对应的 4TB 容量月度价格。价格以 RISTRETTO 为基线进行归一化。

| 类型 | 读 IOPS | 读吞吐量 | 单价 |
|---|---:|---:|---:|
| RISTRETTO | 550K | 6.7GB/s | 1 |
| EBSX | 450K | 6.0GB/s | 19 |
| LATTE（Max） | 750K | 8.9GB/s | 13 |
| LATTE（Auto） | 750K | 8.9GB/s | 2.1 ∼4.0 |

**硬件需求。** 在扩展多块 SSD 时（例如本地存储栈中最多 8 块 NVMe SSD），RISTRETTO 总共需要 SoC 的 4 个 ARM 核，而 ESPRESSO 需要 8 个 Xeon 核。需要注意，ARM 核（2.50GHz）是为 SoC 设计的，其频率低于主机 Xeon 核（2.90GHz）。借助 ASIC，RISTRETTO 将本地存储栈的每核性能大幅提升了 50% 以上。此外，RISTRETTO 需要两个 DPU，而 DOPPIO 为支持 8 块 NVMe SSD 最多需要 4 个 DPU，性能反而更低。

**资本支出（CapEx）。** 所有本地磁盘和 EBS 均已部署（可现成采购）。基于它们的标价，我们在相同容量（4TB）下比较候选方案；性能水平采用 §7.1 中测试的结果，表 6 中的价格以 RISTRETTO 为基准进行标准化（即单位价格设为 1）。由于采用高端硬件（例如 Optane）、专有软件栈，以及使存储成本增至三倍的 3 副本复制，EBSX 的 CapEx 高得多（约为 19）。LATTE 是一个有趣的案例。如果我们强制后端始终提供最高 IOPS（即 LATTE Max），单位价格约为 13。然而，如果我们启用 IOPS 自动伸缩（即 LATTE Auto），则根据工作负载不同，单位价格会降至约 2.1∼4.0。需要注意，如 LATTE 未来工作部分所述，如果我们降低 EBS 的可靠性支持（例如两副本或更宽的 EC），该价格还可以进一步降低。

[^3]: 为保证公平性，我们在测试 ESPRESSO、DOPPIO 和 RISTRETTO 时使用同一款 SSD 型号，以反映存储栈带来的差异。需要注意，实际部署可以使用不同类型的 SSD。

## 8 讨论

**针对阿里云的定制。** 一个担忧是，我们的存储架构设计可能特定于阿里云技术栈，从而限制了其对其他从业者的借鉴意义。我们在此说明，本地存储在许多云提供商中都很流行 [11,14,18]。讨论阿里巴巴本地存储的三代演进及其格式，并结合 EBS 云存储，为相关方提供了重新思考或改进基础设施的机会。此外，我们使用开源软件（例如带 FTL 模块的 SPDK）和现成硬件（例如 ASIC）实现了全部三代本地存储，以加快开发速度。这些实践可以为学术界和工业界其他感兴趣的相关方提供指导。

**静态资源绑定。** 本地存储设计通常会将计算资源（vCPU 核数和内存容量）与本地磁盘的分配绑定在一起。这样做是为了避免以下情况：如果用户只订阅一种资源（例如全部 vCPU 核），其他资源就会被闲置（即其他租户无法再租用本地 SSD，因为没有可用的 CPU）。然而，如果用户无法充分利用已分配的资源，资源仍然可能被闲置。LATTE 等方案可能缓解这种情况，因为服务器需要安装的磁盘更少（即磁盘可以被共享和切分）。

**部署于存储解耦场景。** 尽管本文中的许多设计面向本地存储，但通过集成作为访问网络附加存储资源连接端点的网络接口卡（NIC），这些架构也可以适配存储解耦系统。例如，RISTRETTO 的块抽象层支持多种存储后端，如 NVMe-over-Fabrics [4] 和 RADOS [6,70]，从而为 VM 提供虚拟磁盘。

## 9 相关工作

**优化 NVMe 存储栈。** 许多工作对 NVMe SSD 的存储栈进行了优化，包括 I/O 虚拟化 [7, 28, 30, 38–40, 57, 58, 74, 77, 78] 以及文件/块层 [24, 25, 31, 36, 43, 47, 67, 71, 75, 84]。例如，一类工作侧重于为 NVMe 存储栈实现轮询模式 [24,47,75]，以进一步优化 I/O 虚拟化，例如 Mdev-NVMe [58]、Vhost-NVMe [78] 和 Spool [74]。然而，由于会占用主机 CPU，或要求 VM 内使用轮询模式驱动，这些方法可能遇到与 ESPRESSO 类似的限制。其他工作，例如 XRP [84]、blk-switch [31]、uDepot [43] 和 DevFS [36]，通过优化存储栈来尽量减少软件开销，但通常只关注我们所讨论问题的一个方面（即 RISTRETTO 中的 SoC）。

**硬件辅助的 NVMe 存储。** 近期研究采用专用硬件来卸载存储栈 [17,20,21,34,45,46,80]，例如 BM-Store [17] 和 FVM [45]；这些方案提升了性能，但面临可扩展性和可升级性方面的挑战。SmartNIC 将软件栈卸载到 SoC 核上 [10,37,48,49,53,55]，但它们通常需要多个设备，从而增加功耗和成本。计算型 SSD 可以加速压缩和加密等特定任务 [16,42,66,86]，但受空间和能耗限制。RISTRETTO 的不同之处在于，它同时利用 ASIC 进行存储卸载，并利用 SoC 提供用户定义的云功能。

**面向混合存储的机器学习。** 还有大量工作研究分层存储，以平衡成本层与性能层 [22,32,35,73,82,83,85]。然而，这些方法的架构与 LATTE 存在显著差异，因此不适合直接部署在我们的环境中。由于我们此前的存储栈由用户空间的 SPDK 实现，并利用定制软件和硬件来最大化性能，像 Flashield [22]（基于 Memcached [3]）和 Ziggurat [82]（修改内核结构）这样的方法无法直接应用。虽然 CSAL [85] 也构建在 SPDK 之上，但其仅支持写缓存的限制以及缺少缓存准入控制，会在整体吞吐量上造成瓶颈，并因缓存命中率低而导致较高的读延迟。LATTE 从这些经验中汲取教训，通过其回写结构同时利用缓存和后端的吞吐能力，同时通过缓存准入和淘汰控制提高缓存命中率并降低延迟。现代系统进一步采用基于 ML 的缓存，或工作负载感知的层级提升与淘汰机制 [27,51,72,81,87]，这表明在异构环境中，将分层存储与高级缓存调度相结合对于可扩展性和效率仍然至关重要。LATTE 从上述工作中受益，并进一步使用基于 ML 的 I/O 调度器 [27,44,76] 来指导请求。

## 10 结论

在本文中，我们重新审视并探索了云本地存储栈的设计。经过多年的现场部署，我们从基于软件的 ESPRESSO 方法和基于硬件的 DOPPIO 方法中总结出一系列优缺点，并提出了 ASIC/SoC 协同设计的 RISTRETTO，以实现云本地存储的尽力而为性能。此外，通过将 EBS 用作存储后端，我们设计了延迟优化的 EBSX 作为本地存储后端，以及本地-云混合的 LATTE 存储栈，使云功能得以实现，同时降低用户成本。

## 致谢

我们衷心感谢我们的指导者 Peter Macko 和匿名审稿人，感谢他们帮助我们显著改进了本文。我们感谢阿里巴巴集团和 Solidigm 的工程师为高性能设备和框架开发提供的支持。本工作得到国家自然科学基金委员会（NSFC）资助项目（批准号 623B2072）以及阿里巴巴集团通过阿里巴巴创新研究计划的支持。

## 参考文献

按学术惯例保留原文书目信息

1. eventfd-Linux man page, 2025. URL: https://linux.die.net/man/2/eventfd.
2. Flexible I/O Tester, 2025. URL: https://github.com/axboe/fio.
3. Memcached, 2025. URL: https://memcached.org/.
4. NVMe-oF Specification, 2025. URL: https://nvmexpress.org/developers/nvme-of-specification/.
5. Solidigm S3 Fuse, 2025. URL: https://www.solidigm.com/products/technology/solidigm-s3-fuse-poc-for-ai-workloads.html.
6. Abutalib Aghayev, Sage Weil, Michael Kuchnik, Mark Nelson, Gregory R Ganger, and George Amvrosiadis. File systems unfit as distributed storage backends: lessons from 10 years of Ceph evolution. In Proceedings of the 27th ACM Symposium on Operating Systems Principles (SOSP), 2019.
7. Sungyong Ahn, Kwanghyun La, and Jihong Kim. Improving I/O Resource Sharing of Linux Cgroup for NVMe SSDs on Multi-core Systems. In Proceedings of the 8th USENIX Workshop on Hot Topics in Storage and File Systems (HotStorage), 2016.
8. Arm. Cortex-A72, 2025. URL: https://www.arm.com/products/silicon-ip-cpu/cortex-a/cortex-a72.
9. Ceph authors and contributors. Ceph - The Future of Storage, 2025. URL: https://ceph.io.
10. Shinichi Awamoto, Erich Focht, and Michio Honda. Designing a storage software stack for accelerators. In Proceedings of the 12th USENIX Conference on Hot Topics in Storage and File Systems (HotStorage), 2020.
11. AWS. Amazon EC2 I4i Instances, 2025. URL: https://aws.amazon.com/ec2/instance-types/i4i/.
12. AWS. Amazon Elastic Block Store (EBS), 2025. URL: https://aws.amazon.com/ebs/.
13. Azure. Introduction to Azure managed disks, 2025. URL: https://learn.microsoft.com/en-us/azure/virtualmachines/managed-disks-overview.
14. Microsoft Azure. Lsv3-series - Azure Virtual Machines, 2024. URL: https://learn.microsoft.com/en-us/azure/virtual-machines/lsv3-series.
15. Matias Bjørling, Abutalib Aghayev, Hans Holmberg, Aravind Ramesh, Damien Le Moal, Gregory R Ganger, and George Amvrosiadis. ZNS: Avoiding the Block Interface Tax for Flash-based SSDs. In Proceedings of the 2021 USENIX Annual Technical Conference (ATC), 2021.
16. Wei Cao, Yang Liu, Zhushi Cheng, Ning Zheng, Wei Li, Wenjie Wu, Linqiang Ouyang, Peng Wang, Yijing Wang, Ray Kuan, et al. POLARDB Meets Computational Storage: Efficiently Support Analytical Workloads in Cloud-Native Relational Database. In Proceedings of the 18th USENIX Conference on File and Storage Technologies (FAST), 2020.
17. Yiquan Chen, Jiexiong Xu, Chengkun Wei, Yijing Wang, Xin Yuan, Yangming Zhang, Xulin Yu, Yi Chen, Zeke Wang, Shuibing He, et al. BM-Store: A Transparent and High-performance Local Storage Architecture for Bare-metal Clouds Enabling Large-scale Deployment. In Proceedings of the IEEE International Symposium on High-Performance Computer Architecture (HPCA), 2023.
18. Alibaba Cloud. Local disks, 2024. URL: https://www.alibabacloud.com/help/en/elastic-compute-service/latest/local-disks.
19. Alibaba Cloud. Elastic Block Storage devices, 2025. URL: https://www.alibabacloud.com/help/en/elastic-compute-service/latest/block-storage-overview-elastic-block-storage-devices.
20. David Cock, Abishek Ramdas, Daniel Schwyn, Michael Giardino, Adam Turowski, Zhenhao He, Nora Hossle, Dario Korolija, Melissa Licciardello, Kristina Martsenko, et al. Enzian: an open, general, CPU/FPGA platform for systems software research. In Proceedings of the 27th ACM International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS), 2022.
21. Niv Dayan, Moshe Twitto, Yuval Rochman, Uri Beitler, Itai Ben Zion, Edward Bortnikov, Shmuel Dashevsky, Ofer Frishman, Evgeni Ginzburg, Igal Maly, et al. The end of Moore’s law and the rise of the data processor. Proceedings of the VLDB Endowment, 14(12):2932–2944, 2021.
22. Assaf Eisenman, Asaf Cidon, Evgenya Pergament, Or Haimovich, Ryan Stutsman, Mohammad Alizadeh, and Sachin Katti. Flashield: a hybrid key-value cache that controls flash write amplification. In 16th USENIX Symposium on Networked Systems Design and Implementation (NSDI 19), pages 65–78, 2019.
23. Rong-En Fan, Kai-Wei Chang, Cho-Jui Hsieh, Xiang-Rui Wang, and Chih-Jen Lin. LIBLINEAR: A library for large linear classification. the Journal of machine Learning research, 9:1871–1874, 2008.
24. Hossein Golestani, Amirhossein Mirhosseini, and Thomas F Wenisch. Software data planes: You can’t always spin to win. In Proceedings of the ACM Symposium on Cloud Computing (SoCC), 2019.
25. Abel Gordon, Nadav Amit, Nadav Har’El, Muli Ben-Yehuda, Alex Landau, Assaf Schuster, and Dan Tsafrir. ELI: Bare-metal performance for I/O virtualization. ACM SIGPLAN Notices, 47(4):411–422, 2012.
26. Apache Hadoop. HDFS Architecture Guide, 2022. URL: https://hadoop.apache.org/docs/r1.2.1/hdfs_design.html.
27. Mingzhe Hao, Levent Toksoz, Nanqinqin Li, Edward Edberg Halim, Henry Hoffmann, and Haryadi S Gunawi. LinnOS: Predictability on unpredictable flash storage with a light neural network. In 14th USENIX Symposium on Operating Systems Design and Implementation (OSDI 20), pages 173–190, 2020.
28. Asias He and Red Hat. Virtio-blk performance improvement. In KVM Forum, 2012.
29. Christoph Hellwig. XFS: the big storage file system for Linux. ; login:: the magazine of USENIX & SAGE, 34(5):10–18, 2009.
30. Jian Huang, Anirudh Badam, Laura Caulfield, Suman Nath, Sudipta Sengupta, Bikash Sharma, and Moinuddin K Qureshi. FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs. In Proceedings of the 15st USENIX Conference on File and Storage Technologies (FAST), 2017.
31. Jaehyun Hwang, Midhul Vuppalapati, Simon Peter, and Rachit Agarwal. Rearchitecting Linux Storage Stack for µs Latency and High Throughput. In Proceedings of the 15th USENIX Symposium on Operating Systems Design and Implementation (OSDI), 2021.
32. Soojun Im and Dongkun Shin. ComboFTL: Improving performance and lifespan of MLC flash memory using SLC flash buffer. Journal of Systems Architecture, 56(12):641–653, 2010.
33. Intel. Intel Solid State Drive Data Center Family for PCIe, 2015. URL: https://www.intel.com/content/dam/www/public/us/en/documents/product-briefs/intel-ssd-dc-family-for-pcie-brief.pdf.
34. Myoungsoo Jung. OpenExpress: Fully hardware automated open research framework for future fast NVMe devices. In Proceedings of the 2020 USENIX Conference on Usenix Annual Technical Conference (ATC), 2020.
35. Pranav Kalavade. 4 bits/cell 96 Layer Floating Gate 3D NAND with CMOS under Array Technology and SSDs. In 2020 IEEE International Memory Workshop (IMW), pages 1–4, 2020.
36. Sudarsun Kannan, Andrea C Arpaci-Dusseau, Remzi H Arpaci-Dusseau, Yuangang Wang, Jun Xu, and Gopinath Palani. Designing a true direct-access file system with DevFS. In Proceedings of the 16th USENIX Conference on File and Storage Technologies (FAST), 2018.
37. Jongyul Kim, Insu Jang, Waleed Reda, Jaeseong Im, Marco Canini, Dejan Kostić, Youngjin Kwon, Simon Peter, and Emmett Witchel. LineFS: Efficient SmartNIC offload of a distributed file system with pipeline parallelism. In Proceedings of the ACM SIGOPS 28th Symposium on Operating Systems Principles (SOSP), 2021.
38. Jungkil Kim, Sungyong Ahn, Kwanghyun La, and Wooseok Chang. Improving I/O performance of NVMe SSD on virtual machines. In Proceedings of the 31st Annual ACM Symposium on Applied Computing (SAC), 2016.
39. Sang-Hoon Kim, Jaehoon Shim, Euidong Lee, Seongyeop Jeong, Ilkueon Kang, and Jin-Soo Kim. NVMeVirt: A Versatile Software-defined Virtual NVMe Device. In Proceedings of the 21st USENIX Conference on File and Storage Technologies (FAST), 2023.
40. Tae Yong Kim, Dong Hyun Kang, Dongwoo Lee, and Young Ik Eom. Improving performance by bridging the semantic gap between multi-queue SSD and I/O virtualization framework. In Proceedings of the 31st Symposium on Mass Storage Systems and Technologies (MSST), 2015.
41. Ricardo Koller, Leonardo Marmol, Raju Rangaswami, Swaminathan Sundararaman, Nisha Talagala, and Ming Zhao. Write policies for host-side flash caches. In 11th USENIX Conference on File and Storage Technologies (FAST 13), pages 45–58, 2013.
42. Gunjae Koo, Kiran Kumar Matam, Te I, HV Krishna Giri Narra, Jing Li, Hung-Wei Tseng, Steven Swanson, and Murali Annavaram. Summarizer: trading communication with computing near storage. In Proceedings of the 50th Annual IEEE/ACM International Symposium on Microarchitecture (MICRO), 2017.
43. Kornilios Kourtis, Nikolas Ioannou, and Ioannis Koltsidas. Reaping the performance of fast NVM storage with uDepot. In Proceedings of the 17th USENIX Conference on File and Storage Technologies (FAST), 2019.
44. Daniar H Kurniawan, Rani Ayu Putri, Peiran Qin, Kahfi S Zulkifli, Ray AO Sinurat, Janki Bhimani, Sandeep Madireddy, Achmad Imam Kistijantoro, and Haryadi S Gunawi. Heimdall: Optimizing Storage I/O Admission with Extensive Machine Learning Pipeline. In Proceedings of the Twentieth European Conference on Computer Systems, pages 1109–1125, 2025.
45. Dongup Kwon, Junehyuk Boo, Dongryeong Kim, and Jangwoo Kim. FVM: FPGA-assisted virtual device emulation for fast, scalable, and flexible storage virtualization. In Proceedings of the 14th USENIX Conference on Operating Systems Design and Implementation (OSDI), 2020.
46. Dongup Kwon, Wonsik Lee, Dongryeong Kim, Junehyuk Boo, and Jangwoo Kim. SmartFVM: A Fast, Flexible, and Scalable Hardware-based Virtualization for Commodity Storage Devices. ACM Transactions on Storage (TOS), 18(2):1–27, 2022.
47. Damien Le Moal. I/O latency optimization with polling. In Vault Linux Storage and Filesystems Conference, 2017.
48. Huaicheng Li, Mingzhe Hao, Stanko Novakovic, Vaibhav Gogte, Sriram Govindan, Dan RK Ports, Irene Zhang, Ricardo Bianchini, Haryadi S Gunawi, and Anirudh Badam. Leapio: Efficient and portable virtual nvme storage on arm socs. In Proceedings of the 25th International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS), 2020.
49. Junru Li, Youyou Lu, Qing Wang, Jiazhen Lin, Zhe Yang, and Jiwu Shu. AlNiCo: SmartNIC-accelerated Contention-aware Request Scheduling for Transaction Processing. In Proceedings of the 2022 USENIX Annual Technical Conference (ATC), pages 951–966, 2022.
50. Qiang Li, Qiao Xiang, Yuxin Wang, Haohao Song, Ridi Wen, Wenhui Yao, Yuanyuan Dong, Shuqi Zhao, Shuo Huang, Zhaosheng Zhu, et al. More than capacity: Performance-oriented evolution of pangu in alibaba. In 21st USENIX Conference on File and Storage Technologies (FAST 23), pages 331–346, 2023.
51. Yan Li, Shiqiang Chen, Yu Wang, and Bo Li. Machine Learning-Based Caching: A Survey and Future Research Directions. IEEE Communications Surveys & Tutorials, 20(3):2356–2387, 2018.
52. Marvell. Intelligent NVMe PCIe Gen3 Switch, 2025. URL: https://www.marvell.com/products/system-solutions/nvme-switches.html.
53. Rui Miao, Lingjun Zhu, Shu Ma, Kun Qian, Shujun Zhuang, Bo Li, Shuguang Cheng, Jiaqi Gao, Yan Zhuang, Pengcheng Zhang, et al. From luna to solar: the evolutions of the compute-to-storage networks in Alibaba cloud. In Proceedings of the ACM SIGCOMM 2022 Conference, 2022.
54. Microsoft. Overview of Single Root I/O Virtualization (SR-IOV), 2024. URL: https://learn.microsoft.com/en-us/windows-hardware/drivers/network/overview-of-single-root-i-o-virtualization--sr-iov-.
55. Jaehong Min, Ming Liu, Tapan Chugh, Chenxingyu Zhao, Andrew Wei, In Hwan Doh, and Arvind Krishnamurthy. Gimbal: enabling multi-tenant storage disaggregation on SmartNIC JBOFs. In Proceedings of the 2021 ACM SIGCOMM 2021 Conference, pages 106–122, 2021.
56. MySQL. MySQL, 2025. URL: https://www.mysql.com/.
57. Bo Peng, Ming Yang, Jianguo Yao, and Haibing Guan. A Throughput-Oriented NVMe Storage Virtualization With Workload-Aware Management. IEEE Transactions on Computers, 70(12):2112–2124, 2020.
58. Bo Peng, Haozhong Zhang, Jianguo Yao, Yaozu Dong, Yu Xu, and Haibing Guan. MDev-NVMe: A NVMe storage virtualization solution with mediated pass-through. In Proceedings of the 2018 USENIX Annual Technical Conference (ATC), 2018.
59. Dai Qin, Angela Demke Brown, and Ashvin Goel. Reliable writeback for client-side flash caches. In 2014 USENIX Annual Technical Conference (USENIX ATC 14), pages 451–462, 2014.
60. Rusty Russell. virtio: towards a de-facto standard for virtual I/O devices. ACM SIGOPS Operating Systems Review, 42(5):95–103, 2008.
61. SAMSUNG. Samsung SSD PM963, 2016. URL: https://www.compuram.de/documents/datasheet/Samsung_PM963-1.pdf.
62. SAMSUNG. Optimized for data center storage, 2025. URL: https://semiconductor.samsung.com/us/ssd/datacenter-ssd/.
63. SAMSUNG. Samsung PCIe 5.0 SSD PM1743, 2025. URL: https://semiconductor.samsung.com/ssd/enterprise-ssd/pm1743/.
64. SAMSUNG. Samsung PM1733 NVMe SSD, 2025. URL: https://semiconductor.samsung.cn/ssd/enterprise-ssd/pm1733/.
65. SAMSUNG. Samsung PM9A3 NVMe PCIe SSD, 2025. URL: https://download.semiconductor.samsung.com/resources/brochure/SamsungPM9A3NVMePCIeSSD.pdf.
66. Robert Schmid, Max Plauth, Lukas Wenzel, Felix Eberhardt, and Andreas Polze. Accessible near-storage computing with FPGAs. In Proceedings of the 15th European Conference on Computer Systems (EuroSys), 2020.
67. Ji Yong Shin, Mahesh Balakrishnan, Tudor Marian, and Hakim Weatherspoon. Gecko: Contention-oblivious disk arrays for cloud storage. In Proceedings of the 11th USENIX Conference on File and Storage Technologies (FAST), 2013.
68. SPDK. Build Ultra High-Performance Storage Applications with the Storage Performance Development Kit, 2025. URL: https://spdk.io/.
69. Sysbench. Sysbench, 2025. URL: https://github.com/akopytov/sysbench.
70. Sage A Weil, Scott A Brandt, Ethan L Miller, Darrell DE Long, and Carlos Maltzahn. Ceph: A scalable, high-performance distributed file system. In Proceedings of the 7th symposium on Operating systems design and implementation (OSDI), 2006.
71. Youjip Won, Jaemin Jung, Gyeongyeol Choi, Joontaek Oh, Seongbae Son, Jooyoung Hwang, and Sangyeun Cho. Barrier-Enabled IO Stack for Flash Storage. In Proceedings of the 16th USENIX Conference on File and Storage Technologies (FAST), 2018.
72. Daniel Lin-Kit Wong, Hao Wu, Carson Molder, Sathya Gunasekar, Jimmy Lu, Snehal Khandkar, Abhinav Sharma, Daniel S. Berger, Nathan Beckmann, and Gregory R. Ganger. Baleen: ML Admission & Prefetching for Flash Caches. In 22nd USENIX Conference on File and Storage Technologies (FAST 24), pages 347–371, Santa Clara, CA, February 2024. USENIX Association.
73. Jian Xu and Steven Swanson. NOVA: A log-structured file system for hybrid Volatile/Non-volatile main memories. In 14th USENIX Conference on File and Storage Technologies (FAST 16), pages 323–338, 2016.
74. Shuai Xue, Shang Zhao, Quan Chen, Gang Deng, Zheng Liu, Jie Zhang, Zhuo Song, Tao Ma, Yong Yang, Yanbo Zhou, et al. Spool: Reliable Virtualized NVMe storage pool in public cloud infrastructure. In Proceedings of the 2020 USENIX Annual Technical Conference (ATC), 2020.
75. Jisoo Yang, Dave B Minturn, and Frank Hady. When poll is better than interrupt. In Proceedings of the 10th USENIX Conference on File and Storage Technologies (FAST), 2012.
76. Juncheng Yang, Yazhuo Zhang, Ziyue Qiu, Yao Yue, and Rashmi Vinayak. FIFO queues are all you need for cache eviction. In Proceedings of the 29th Symposium on Operating Systems Principles, pages 130–149, 2023.
77. Zhengyu Yang, Morteza Hoseinzadeh, Ping Wong, John Artoux, Clay Mayers, David Thomas Evans, Rory Thomas Bolt, Janki Bhimani, Ningfang Mi, and Steven Swanson. H-NVMe: A hybrid framework of NVMe-based storage system in cloud computing environment. In Proceedings of the 36th IEEE International Performance Computing and Communications Conference (IPCCC), 2017.
78. Ziye Yang, Changpeng Liu, Yanbo Zhou, Xiaodong Liu, and Gang Cao. SPDK vhost-nvme: Accelerating i/os in virtual machines on nvme ssds via user space vhost target. In Proceedings of the 2018 IEEE 8th International Symposium on Cloud and Service Computing (SC2), 2018.
79. Weidong Zhang, Erci Xu, Qiuping Wang, Xiaolu Zhang, Yuesheng Gu, Zhenwei Lu, Tao Ouyang, Guanqun Dai, Wenwen Peng, Zhe Xu, et al. What’s the Story in EBS Glory: Evolutions and Lessons in Building Cloud Block Store. In 22nd USENIX Conference on File and Storage Technologies (FAST 24), pages 277–291, 2024.
80. Xiantao Zhang, Xiao Zheng, Zhi Wang, Hang Yang, Yibin Shen, and Xin Long. High-density multi-tenant bare-metal cloud. In Proceedings of the 25th International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS), 2020.
81. Yu Zhang, Ke Zhou, Ping Huang, Hua Wang, Jianying Hu, Yangtao Wang, Yongguang Ji, and Bin Cheng. A Machine Learning Based Write Policy for SSD Cache in Cloud Block Storage. In 2020 Design, Automation & Test in Europe Conference & Exhibition (DATE), pages 1279–1282, 2020.
82. Shengan Zheng, Morteza Hoseinzadeh, and Steven Swanson. Ziggurat: A Tiered File System for Non-Volatile Main Memories and Disks. In 17th USENIX Conference on File and Storage Technologies (FAST 19), pages 207–219, Boston, MA, February 2019. USENIX Association.
83. Shengan Zheng, Morteza Hoseinzadeh, Steven Swanson, and Linpeng Huang. TPFS: A High-Performance Tiered File System for Persistent Memories and Disks. ACM Trans. Storage, 19(2), March 2023.
84. Yuhong Zhong, Haoyu Li, Yu Jian Wu, Ioannis Zarkadas, Jeffrey Tao, Evan Mesterhazy, Michael Makris, Junfeng Yang, Amy Tai, Ryan Stutsman, et al. XRP: In-Kernel Storage Functions with eBPF. In Proceedings of the 16th USENIX Symposium on Operating Systems Design and Implementation (OSDI), 2022.
85. Yanbo Zhou, Erci Xu, Li Zhang, Kapil Karkra, Mariusz Barczak, Wayne Gao, Wojciech Malikowski, Mateusz Kozlowski, Łukasz Łasek, Ruiming Lu, et al. CSAL: the next-gen local disks for the cloud. In Proceedings of the Nineteenth European Conference on Computer Systems, pages 608–623, 2024.
86. You Zhou, Fei Wu, Weizhou Huang, and Changsheng Xie. LiveSSD: A low-interference RAID scheme for hardware virtualized SSDs. IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems (TCAD), 40(7):1354–1366, 2020.
87. Yuanyuan Zhu, Fang Guo, Tianqi Chen, and Ming Liu. Workload-Aware Data Tiering for Heterogeneous Storage Systems. In Proceedings of the 2020 IEEE International Conference on Big Data (BigData), pages 151–162. IEEE, 2020.
