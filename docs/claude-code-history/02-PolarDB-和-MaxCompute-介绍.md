# PolarDB 和 MaxCompute 介绍

- 会话 ID：`28afe235-73f5-4dec-b942-a5b5a290ee53`
- 时间范围：2026-10-12T12:29:47.681Z ~ 2026-10-13T13:32:23.901Z

---

## 用户

@"/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx"
介绍  PolarDB  和 MaxCompute

## Claude Code

我先读一下这篇关于 Pangu 的论文，看它在什么语境下提到 PolarDB 和 MaxCompute，再结合这个背景给你介绍。

> [调用工具 `Bash`] `{"command": "cd /tmp && mkdir -p pangu_doc_read && python3 -I -c \"\nimport zipfile, re, sys\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ig ...`

这篇 Pangu 论文里 PolarDB 和 MaxCompute 只是被顺带提到——作为"构建在盘古存储之上"的众多阿里云服务的两个例子（和 EBS、OSS、NAS 并列），论文本身并没有展开介绍它们。所以下面我结合这个背景，给你介绍这两个产品是什么、以及它们和盘古的关系。

## PolarDB（云原生关系型数据库）

PolarDB 是阿里云自研的云原生关系型数据库，兼容 MySQL、PostgreSQL 以及 Oracle 语法。它最核心的设计是**存储与计算分离**：

- **计算层**：一写多读的架构，一个主节点负责读写，多个只读节点共享同一份数据，可以快速弹性扩容只读副本。
- **存储层**：底层数据不放在本地磁盘，而是放在一个共享的分布式存储上——在阿里巴巴的技术栈里，这正是**盘古（Pangu）**提供的能力。多个计算节点挂载同一份存储，避免了传统主从复制那样每个节点各存一份数据。

PolarDB 的定位是在线事务处理（OLTP），面向需要高并发、低延迟、强一致的业务场景（订单、交易、账户等）。因为存算分离，它能做到秒级扩缩容、存储容量按需增长（可达 PB 级），这背后依赖盘古提供的高性能、高可靠分布式存储。

## MaxCompute（大数据计算平台）

MaxCompute（原名 ODPS，Open Data Processing Service）是阿里云的大数据离线计算平台，面向**海量数据分析（OLAP / 批处理）**，而不是在线事务。它的特点：

- 处理规模通常是 TB 到 EB 级的数据，适合数据仓库、离线报表、数据挖掘、机器学习特征工程等场景。
- 用户用类 SQL 的方式提交作业，平台自动做分布式调度和并行计算，不需要自己管理集群。
- 底层同样把数据存储托管给**盘古**，依赖它的大容量、高吞吐和可靠性来存放海量表数据。

## 两者的区别与共同点

| | PolarDB | MaxCompute |
|---|---|---|
| 定位 | 在线事务（OLTP） | 离线大数据分析（OLAP/批处理） |
| 处理方式 | 实时读写、低延迟 | 大批量、高吞吐 |
| 数据规模 | GB~PB 级 | TB~EB 级 |
| 接口 | 兼容 MySQL/PG/Oracle | 类 SQL 作业 |

它们的共同点，也是论文提到它们的原因：**两者都把底层存储建立在盘古之上**。论文开头把 EBS、OSS、NAS、PolarDB、MaxCompute 列在一起，是为了说明盘古作为阿里巴巴/阿里云**统一存储底座**的地位——从块存储、对象存储到数据库、大数据平台，这些差异巨大的上层服务都复用同一套盘古存储，因此盘古的性能演进会直接影响到所有这些产品。

如果你想深入，我可以帮你从论文里提取盘古具体为这类上层服务做了哪些性能优化（比如低延迟 I/O 路径、用户态协议栈等）。需要的话告诉我。

## 用户

1艾字节 等于多少EB

## Claude Code

1 艾字节就等于 1 EB——"艾字节"是 EB（Exabyte）的中文名称，二者是同一个单位的两种写法，不是换算关系。

所以论文里说盘古"存储容量达艾字节级别"，就是说达到 EB 级别。顺带一提单位的换算关系是:

1 EB(艾字节) = 1024 PB(拍字节) = 1024² TB(太字节) = 1024³ GB。

## 用户

Pangu 1.0基于Linux Ext4[6]与内核空间TCP[7]设计了一个分布式内核空间文件系统,  和普通的 HDFS集群有什么区别

## Claude Code

我先从论文里把 Pangu 架构相关的描述提取出来，确保回答贴合这篇文章的语境。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

这是个概念对比问题，我直接基于论文语境回答。核心结论先说：**Pangu 1.0 和 HDFS 在底层 I/O 栈上其实是同一类——都走内核态（ext4 本地文件系统 + 内核 TCP），都是"主节点管元数据 + 多台存储节点存数据"的分布式架构。** 真正的区别不在 I/O 路径，而在定位、文件模型、元数据扩展性和实现方式上。

先解释"内核态"这个词在论文里的分量。论文强调 Pangu 1.0 是"内核态文件系统"，是为了和后面 Pangu 2.0 做对比——2.0 才搬到用户态（USSOS、用户态 TCP/RDMA、append-only 持久层）。所以在 1.0 这个阶段，它和 HDFS 一样，数据读写要经过内核 ext4、网络走内核 TCP，性能都被 HDD 的毫秒级延迟和 Gbps 网络卡住。从这个角度看，Pangu 1.0 和 HDFS 是"同代人"。

它们真正不一样的地方：

**1. 定位不同。** HDFS 是为 Hadoop 大数据批处理（MapReduce）而生的专用文件系统，典型模式是"一次写入、多次读取"（write-once-read-many），追求吞吐、不在乎延迟。Pangu 从一开始就是阿里的**统一存储平台**，上面要承载块存储、对象存储、NAS、数据库等差异巨大的服务，所以它不能只服务一种工作负载。

**2. 文件模型不同。** HDFS 基本只有一种模型：大块（默认 128MB/256MB）、不可修改、不支持真正的随机写。Pangu 1.0 按不同存储服务的需求，支持多种文件类型——临时文件、日志文件、**随机访问文件**。能支持随机访问，是 HDFS 做不到的（也正因为随机访问文件在后来 SSD 上表现差，才促成了 2.0 的文件系统重构）。

**3. 元数据扩展性不同。** HDFS 早期是**单 NameNode**，所有元数据放在一个节点的内存里，既是单点故障也是扩展瓶颈（后来才有 Federation/HA 来缓解）。Pangu 的 Master 从设计上就要支撑"数万亿个文件"的规模，元数据管理走的是可横向扩展的路线。

**4. 实现方式不同。** HDFS 用 Java 写、跑在 JVM 上，有 GC 停顿和运行时开销；Pangu 是 C++ 原生实现，更贴近硬件、开销更低。

快速对照：

| | Pangu 1.0 | 普通 HDFS 集群 |
|---|---|---|
| I/O 栈 | 内核态（ext4 + 内核 TCP） | 内核态（本地 FS + 内核 TCP，Java socket） |
| 定位 | 统一存储平台，多服务共用 | 大数据批处理专用 |
| 文件模型 | 多类型，含随机访问 | 大块、一次写多次读，无随机写 |
| 元数据 | 可扩展 Master，面向万亿文件 | 早期单 NameNode，有扩展瓶颈 |
| 实现 | C++ 原生 | Java / JVM |

一句话总结：**Pangu 1.0 不是"更快的 HDFS"，而是"更通用、元数据更能扩、文件模型更丰富的分布式存储底座"；而在最影响性能的 I/O 路径上，它和 HDFS 一样还停留在内核态，这个限制要到用户态的 Pangu 2.0 才被打破。**

如果你想继续，我可以帮你梳理 2.0 从内核态转到用户态（USSOS + RDMA）具体解决了哪些 HDFS 式架构的性能瓶颈。

## 用户

他们用的文件系统是否相同

## Claude Code

需要分两个层次来回答，因为"文件系统"这个词在这里有两层含义——**底层单机本地文件系统**和**上层分布式文件系统**。

**底层本地文件系统：基本相同。** Pangu 1.0 明确构建在 Linux **Ext4** 之上（论文原文如此），也就是每台存储节点用 ext4 来管理本地磁盘上的数据。HDFS 的 DataNode 同样是把每个数据块当成普通文件，存放在节点本地的文件系统上——通常也是 ext4 或 xfs。所以在"单机用什么本地文件系统存块"这一层，两者是同一类做法,都复用了 Linux 内核的本地文件系统,自己不碰裸盘。这也正是论文强调 1.0 是"内核态文件系统"的原因:数据读写要经过内核 ext4。

**上层分布式文件系统：不同，是两套独立的系统。** Pangu 和 HDFS 是各自独立实现的分布式文件系统,只是都选择把 ext4 当作本地落盘的后端。它们在元数据管理、文件模型、协议、客户端接口上都不一样(就是上一条回答里讲的那些区别)。打个比方:两栋房子都用同一种砖(ext4),但建筑设计、户型、承重结构完全是两套。

**一个关键对比点：** 这种"把块存成本地文件、依赖内核 ext4"的做法,恰恰是 Pangu 2.0 要摆脱的东西。2.0 转向用户态,用自研的 append-only 持久化层和自管理的 chunk 布局,绕开内核 ext4 和内核 TCP,直接榨取 SSD + RDMA 的性能。而 HDFS 至今主流做法仍然是块落在本地 ext4/xfs 上。所以可以说:**Pangu 1.0 和 HDFS 在"本地文件系统"这一层是同路人,但 Pangu 后来走上了一条 HDFS 没走的路。**

一句话:单机落盘的本地文件系统(ext4)相同或同类;但作为分布式文件系统,Pangu 和 HDFS 是两套完全不同、各自独立实现的系统。

## 用户

Ext4 格式解析

[Request interrupted by user]

Ext4 格式介绍

## Claude Code

Ext4（Fourth Extended Filesystem）是 Linux 上最经典、使用最广泛的本地文件系统，2008 年并入内核主线，长期是大多数发行版的默认选择。它是 Ext3 的继任者，向后兼容，但在容量、性能和可靠性上都有大幅改进。前面提到 Pangu 1.0 把它当作每台存储节点的本地落盘后端，就是看中它成熟稳定。下面从几个关键维度介绍它的格式设计。

## 整体磁盘布局

Ext4 把整个分区划分成多个**块组（Block Group）**,每个块组结构相同,这样元数据分散存放,既减少磁盘寻道、又避免单点损坏毁掉全盘。一个典型分区的布局是:

- 开头是 **1024 字节的引导区（boot block）**,文件系统不使用。
- 之后是若干个块组,每个块组依次包含:超级块(Superblock)、块组描述符表(Group Descriptor Table)、块位图(Block Bitmap)、inode 位图(inode Bitmap)、inode 表(inode Table),最后是真正的数据块(Data Blocks)。

**Superblock** 记录整个文件系统的全局信息(总块数、块大小、inode 数量、挂载次数、特性标志等)。它在多个块组里有备份,主副本坏了可以用备份恢复。

**块(Block)** 是分配的基本单位,常见大小 1KB/2KB/4KB,默认 4KB。

## inode:文件的核心元数据

Ext4 里每个文件/目录对应一个 **inode**,存放元数据:权限、属主、时间戳、大小、以及指向数据块的位置信息。注意 inode **不存文件名**——文件名放在目录项里,目录项再指向 inode 号。Ext4 的 inode 默认 256 字节(Ext2/3 是 128 字节),多出的空间用于存纳秒级时间戳、扩展属性等。

Ext4 相比前代最重要的改进之一就是时间戳精度提升到**纳秒级**,并把 2038 年问题推后。

## Extent:取代间接块的寻址方式

这是 Ext4 对 Ext3 最大的格式变化。

- **Ext3 用"块映射(block mapping)"**:inode 里存一串指向数据块的指针,大文件要靠多级间接块(indirect blocks)来寻址,一个大文件可能需要成千上万条映射记录,元数据开销大、碎片多。
- **Ext4 改用"区段(Extent)"**:一个 extent 用"起始块 + 连续长度"来描述一段连续的物理块。一个连续的大文件可能只需几条 extent 记录就能描述完,大幅减少元数据、降低碎片、提升顺序读写性能。inode 里内嵌一棵 **extent 树(HTree 式的 B+ 树结构)** 来管理这些 extent。

## 其他关键特性

**日志(Journaling)**:Ext4 继承了 Ext3 的日志机制(由 JBD2 层实现),写数据前先把操作记进日志,崩溃后可以重放日志恢复一致性,避免每次都要 fsck 全盘扫描。有三种模式:`journal`(数据和元数据都记日志,最安全最慢)、`ordered`(默认,只记元数据但保证数据先于元数据落盘)、`writeback`(只记元数据,最快但崩溃后数据可能不一致)。

**延迟分配(Delayed Allocation)**:写入时先不立即分配磁盘块,而是攒在内存里,等真正要刷盘时再一次性分配。这样能分配出更连续的空间,减少碎片、提升吞吐。

**多块分配(Multiblock Allocation)**:一次调用就分配多个连续块,配合延迟分配效果更好。

**目录索引(HTree)**:大目录用哈希 B 树索引,查找文件名从线性扫描变成接近 O(1),大目录下性能大幅提升。

**容量上限**:单文件最大 16 TB(4KB 块时),文件系统最大 1 EB,远超 Ext3 的 16 TB 卷上限。

## 和论文语境的联系

Ext4 的日志、延迟分配这些机制在 HDD + 毫秒级延迟的时代是优点,保证了可靠性和吞吐。但在 Pangu 2.0 面对 SSD + RDMA 的 100 微秒级目标时,这套内核态路径(经过 VFS、ext4、页缓存、JBD2 日志、内核 TCP)反而成了瓶颈——数据多次拷贝、频繁中断、日志双写放大。这正是 Pangu 2.0 要绕开内核 ext4、改用用户态 append-only 持久化层的原因:append-only 的写模式本身就规避了随机写和日志开销,更贴合 SSD 特性。

简单说,Ext4 是一个为通用场景、机械硬盘时代精心打磨的本地文件系统;它的"全能稳健"恰恰是它在极致低延迟存储场景下被专用方案取代的原因。

如果你想深入某一块(比如 extent 树的具体结构,或日志恢复流程),告诉我。

## 用户

分析机器 jswj-bigdata-ssm-01 上使用本地文件系统格式

## Claude Code

这是查询远程主机信息的任务，我用 bilibili 远程执行工具到 `jswj-bigdata-ssm-01` 上跑只读的文件系统查询命令。先加载对应的 skill。

> [调用工具 `Skill`] `{"skill": "bilibili-remote-exec-tool"}`

## 用户

Base directory for this skill: /Users/lyp/.claude/skills/bilibili-remote-exec-tool

# Bilibili 远程执行工具

使用 `scripts/` 中的脚本在 bilibili 主机上运行一次性命令或脚本。
如果您不确定主机是否由 bilibili 管理，请首先尝试此服务。

## 快速开始

运行 `node scripts/immedTask.js <command> <host...> [options]` 或 `node scripts/immedTask.js --content-file=<path> <host...> [options]`。

## 认证行为

- Cookie 自动从 `web/your-cookie.txt` 读取（优先），无需手动传参。
- 省略 `--cookie` 时：优先读取 `web/your-cookie.txt`，其次使用 `~/.bilibili-cli/cookie` 缓存，或经 handoff 触发浏览器认证。
需要时使用 `--portal-url` 和 `--master-url` 覆盖 URL。

## 执行控制

使用 `--user=<user>`、`--timeout=<seconds>`、`--batch-num=<n>`、`--script-type=<n>` 和 `--set-type=<n>` 来调整执行。传递 `--no-ssh` 以禁用 SSH 模式。

## 输出和等待

使用 `--id-only` 打印任务 id，`--wait` 轮询完成状态，`--log` 在成功后获取任务 atom 日志。

## 处理大量结果

如果命令产生大量输出（例如几 MB 或更多），通过 `--log` 获取日志可能会很慢或被 API 截断。相反，请遵循以下工作流程：

1.  **远程执行**：将输出重定向到远程主机上的临时文件。
    ```bash
    node scripts/immedTask.js "my_long_command > /tmp/output.txt 2>&1" <host> --wait
    ```
2.  **下载文件**：使用 `bilibili-file-download` 技能获取结果。
    ```bash
    # 从工作区根目录
    node skills/bilibili-file-download/scripts/download.js <host> /tmp/output.txt --output ./local_result.txt
    ```
3.  **本地分析**：在本地分析下载的文件。

这种方法对于大型数据集更可靠，并避免了 API 开销或日志截断。

## Claude Code

我在 `jswj-bigdata-ssm-01` 上执行只读命令，查看它各个挂载点使用的本地文件系统格式。

> [调用工具 `Bash`] `{"command": "cd /Users/lyp/.claude/skills/bilibili-remote-exec-tool && node scripts/immedTask.js \"echo '===== lsblk -f ====='; lsblk -f 2>/dev/null; echo '===== df -Th ====='; df -Th; echo '===== mount (real fs) ====='; mount | grep -vE 'proc|sysfs|cgroup|tmpfs|devpts|mqueue|debugfs|securityfs|psto ...`

`jswj-bigdata-ssm-01` 上所有真实数据盘用的都是 **XFS**，没有 ext4。

查询结果显示它有三块盘、三个挂载点，全部格式化为 xfs：

| 设备 | 挂载点 | 文件系统 | 容量 | 已用 | 用途推测 |
|---|---|---|---|---|---|
| /dev/sda1 | / | xfs | 447G | 21% | 系统根分区 |
| /dev/nvme0n1 | /mnt/storage00 | xfs | 5.9T | 13% | NVMe SSD，主数据盘 |
| /dev/sdb | /mnt/storage01 | xfs | 894G | 1% | 普通盘，次数据盘 |

（其余 `tmpfs`、`devtmpfs` 都是内存文件系统，不是磁盘上的本地文件系统，可以忽略。）

几点值得说一下：

两个数据盘 `/mnt/storage00` 和 `/mnt/storage01` 的挂载参数是 `noatime,nodiratime,attr2,inode64,logbufs=8,logbsize=32k`,这是大数据/存储节点很典型的 XFS 调优:关闭访问时间更新(`noatime`/`nodiratime`)减少无谓的元数据写,`inode64` 允许 inode 分布到整个大容量设备上,加大日志缓冲(`logbufs=8,logbsize=32k`)提升高并发写入吞吐。根分区还在 fstab 里带了 `discard`(SSD TRIM)。

和前面聊的论文语境对照一下:**这台机器选的是 XFS 而不是 Pangu 1.0 用的 ext4,也不是 HDFS 默认常见的 ext4。** 这其实很合理——在大数据存储节点这种"大容量盘 + 大文件 + 高并发顺序写"的场景下,XFS 通常比 ext4 更合适:它对大文件和大目录的扩展性更好、并发写入时的日志性能更强、`inode64` 对多 TB 盘更友好。所以虽然论文里 Pangu 1.0 用 ext4,但到了实际的 bilibili 大数据集群,底层本地文件系统选择的是 XFS。

需要的话我可以进一步查这几个数据盘上具体跑的是什么服务(比如是不是 HDFS DataNode 的数据目录)。

## 用户

对比 xfs 和 ext4

## Claude Code

XFS 和 Ext4 是 Linux 上最主流的两个本地文件系统，设计目标不同，所以各有擅长的场景。结合你前面查的那台机器（数据盘全用 XFS）和论文里 Pangu 1.0 用 ext4，可以看出选型差异背后的逻辑。

## 核心设计差异

**Ext4** 是从 Ext2/Ext3 一路演进来的，骨子里是"块组 + inode + extent"的传统 Unix 文件系统设计，优点是成熟、稳定、生态完善，几乎所有发行版默认支持，修复工具（`e2fsck`）久经考验。它的 inode 数量在**格式化时就固定**了，之后不能增加。

**XFS** 由 SGI 在 1990 年代为高端 Unix（IRIX）设计，天生面向大容量、高并发、大文件。它用 **B+ 树**管理几乎所有元数据（空闲空间、inode、目录），inode **动态分配**（用多少建多少，不会提前耗尽也不会浪费），并引入**分配组（Allocation Group）**——把文件系统切成多个相对独立的区域，每个区域可以并行地分配空间和 inode，这是它高并发性能的关键。

## 关键维度对比

| 维度 | XFS | Ext4 |
|---|---|---|
| 设计定位 | 大容量、高并发、大文件 | 通用，稳健均衡 |
| 元数据结构 | 全 B+ 树 | inode 表 + extent 树 |
| inode 分配 | 动态 | 格式化时固定 |
| 并发写入 | 分配组并行，优势明显 | 相对弱 |
| 大文件/大目录 | 更强 | 够用 |
| 小文件/低延迟 | 稍弱 | 略好 |
| 缩小文件系统 | 不支持 | 支持 |
| 单文件系统上限 | 8 EB | 1 EB |
| 修复工具 | xfs_repair（需足够内存） | e2fsck（成熟） |
| 典型场景 | 大数据/数据库/存储节点 | 根分区/桌面/通用服务器 |

## 几个实际影响

**并发吞吐**是两者最明显的分水岭。XFS 的分配组允许多个线程同时往不同区域写而不互相争锁，所以在多磁盘、多线程、大文件顺序写的负载下（典型的大数据存储节点、HDFS DataNode、数据库数据目录），XFS 通常明显胜出。这正是你那台 `jswj-bigdata-ssm-01` 的数据盘选 XFS 的原因。

**不能缩小**是 XFS 一个要注意的限制：它可以在线扩容（`xfs_growfs`），但**无法缩小**。Ext4 则支持缩小（需卸载）。如果你需要频繁调整分区大小，Ext4 更灵活。

**小文件和删除大量小文件**的场景，Ext4 历史上表现更稳一些，延迟更可控；XFS 早期在海量小文件删除上偏慢（新版本已大幅改善）。

**可靠性**上两者都用日志（journaling），但 XFS 只记元数据日志，不像 ext4 可选 `data=journal` 全数据日志。断电后 XFS 保证元数据一致，但可能丢失尚未落盘的最新数据（延迟分配的通病，ext4 也有）。实践中两者都很可靠。

## 怎么选

- **大数据/存储/数据库节点、大容量盘、大文件高并发写**：选 XFS。这也是 RHEL/CentOS 7+ 把 XFS 作为默认文件系统的原因，以及你那台机器数据盘的选择。
- **根分区、桌面、通用场景、需要能缩小分区、或海量小文件**：Ext4 更稳妥、更灵活。

回到论文语境：Pangu 1.0 用 ext4，更多是 2009 年前后 ext4 作为 Linux 默认、生态最成熟的务实选择；而现代大数据集群（如 bilibili 的节点）在"大盘 + 高并发顺序写"这个明确场景下，更倾向 XFS。不过这都是**单机本地文件系统**层面的选择——到了 Pangu 2.0，为了榨取 SSD+RDMA 的极致低延迟，干脆绕开内核态的本地文件系统，改用用户态的 append-only 持久化层，这就是另一个层次的事了。

## 用户

(1)Pangu 1.0中使用的多种文件类型，尤其是支持随机访问的文件类型，在SSD上的性能较差，而SSD在顺序操作时可实现高吞吐量和高 IOPS ；(2)内核层软件栈难以跟上SSD和 RDMA 的高 IOPS 与低I/O延迟要求，这归因于数据复制及频繁中断；(3)从以服务器为中心的数据中心架构向资源分散型数据中心架构的转型，为实现低I/O延迟带来了额外挑战。

解释

## Claude Code

这三点是论文在解释"为什么 Pangu 1.0 的老设计撑不起 SSD + RDMA 新硬件"时列出的三个核心观察。我逐条拆开讲，并说明每一点为什么会成为问题。

## 第一点：老的文件类型（尤其随机访问文件）在 SSD 上性能差

Pangu 1.0 为了服务不同业务，设计了多种文件类型，其中包括**支持随机访问**的文件——也就是可以在文件中间任意位置读写、原地修改数据的那种。这套设计是为 HDD 时代做的。

问题在于 SSD 和 HDD 的"脾气"完全不同：

- **HDD** 时代随机访问虽然慢（要移动磁头寻道），但读写模式本身没有副作用。
- **SSD** 的物理特性决定了它**擅长顺序读写、怕随机原地改写**。SSD 不能像内存那样直接覆盖一个单元，必须"先擦除整块、再写入"，而擦除的单位（block）远大于写入的单位（page）。随机原地写会触发大量"读-改-写"和垃圾回收，导致**写放大**（实际写入量远大于你要写的量），既拖慢速度又损耗寿命。

所以结论是：SSD 在**顺序操作**下能发挥出高吞吐和高 IOPS，但 Pangu 1.0 那套随机访问的文件模型放到 SSD 上反而成了累赘。这正是 Pangu 2.0 后来把持久化层改成**统一的、只追加（append-only）**的根本原因——append-only 天然就是顺序写，完美契合 SSD 的特性。

## 第二点：内核态软件栈跟不上 SSD/RDMA 的高 IOPS 和低延迟

这点讲的是**软件开销**问题。SSD 和 RDMA 把硬件延迟从毫秒级压到了微秒级，但数据从应用到硬件之间要穿过一整条**内核态软件栈**（应用 → 系统调用 → VFS → 文件系统 → 页缓存 → 块层 → 内核 TCP 协议栈 → 网卡）。在 HDD 时代，这条路径上的软件开销相对硬件的毫秒延迟可以忽略不计；但当硬件只要几十微秒时，软件开销反而成了大头。

论文点名了两个具体元凶：

- **数据复制（data copying）**：数据在用户态缓冲区、内核缓冲区、页缓存、网卡缓冲区之间要来回拷贝多次。每一次内存拷贝都消耗 CPU 和时间，在微秒级目标下这些拷贝的占比被放大。
- **频繁中断（interrupts）**：传统 I/O 完成后靠硬件中断通知 CPU。SSD/RDMA 的 IOPS 极高（每秒几十万甚至上百万次操作），意味着中断风暴——CPU 被海量中断频繁打断，上下文切换的开销吃掉了大量算力，延迟也抖动得厉害。

这就是为什么 Pangu 2.0 要设计**用户态存储操作系统（USSOS）**：把存储和网络栈搬到用户态，绕开内核，用轮询（polling）代替中断、用零拷贝减少数据复制、用"运行到完成（run-to-completion）"的线程模型避免上下文切换。本质就是砍掉内核这条臃肿的老路。

## 第三点：从"以服务器为中心"转向"资源分散型"架构带来的新挑战

这点讲的是**数据中心架构的变化**（也就是前面提过的 disaggregation，资源分散/解耦）。

- **以服务器为中心（server-centric）**：传统做法是 CPU、内存、本地磁盘都装在同一台服务器里，计算和它要用的存储在物理上挨着，访问本地盘不走网络。
- **资源分散型（resource-disaggregated）**：新架构把计算资源池和存储资源池**拆开**，分别成池、独立扩展。好处是资源利用率高、弹性好（计算和存储可以各自按需扩缩，不用绑死在一起）——这其实正是前面讲的 PolarDB 存算分离、以及盘古作为独立存储池的大方向。

但代价是：计算节点要访问数据，**几乎每次都要跨网络**去远端存储池取。本地访问变成了远程访问，网络就被加进了关键 I/O 路径里。在毫秒时代这无所谓，但在微秒级低延迟目标下，网络这一跳的延迟和抖动变得非常关键，实现"端到端低延迟"因此更难了。

这也是为什么 RDMA 在 Pangu 2.0 里如此重要——RDMA 让一台机器能直接读写另一台机器的内存，绕过远端的 CPU 和内核，把跨网络访问的延迟压到接近本地访问的水平，才让"分散架构 + 低延迟"能够兼得。

## 串起来看

这三点其实是三个层次的瓶颈，共同推动了 Pangu 1.0 → 2.0 的升级，每一点都对应 2.0 的一项关键设计：

| 观察到的问题 | 根源 | Pangu 2.0 的应对 |
|---|---|---|
| 随机访问文件在 SSD 上差 | SSD 怕随机写、爱顺序写 | 统一 append-only 持久化层 |
| 内核栈跟不上 | 数据拷贝 + 频繁中断 | 用户态存储操作系统 USSOS |
| 分散架构难做低延迟 | 存储访问变成跨网络 | RDMA 网络 |

一句话概括：**新硬件（SSD/RDMA）和新架构（资源分散）把瓶颈从"硬件慢"转移到了"软件和数据路径慢"，而 Pangu 1.0 那套为 HDD + 本地盘设计的内核态方案正好在这三个点上全面不适配，所以必须重做。**

## 用户

在Pangu核心之上，Pangu服务层提供传统云存储服务（如 EBS 、OSS和NAS）以及通过面向云原生的文件系统（即Fisc [15]）提供的云原生存储服务。Pangu监控系统（如Perseus [16]）为Pangu核心与Pangu服务层提供实时监控及AI辅助根因分析服务。Pangu核心、Pangu服务层及Pangu监控系统之间的基础设施均通过高速网络相互连接[17,18]。
中的  Perseus  是否存在相关论文

## Claude Code

我先从论文的参考文献里找到 [16] 的确切条目，看它指向什么，再上网核实。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

有的，Perseus 确实有对应的学术论文。它就是论文参考文献 [16] 所指的那篇。我上网核实一下准确的英文标题和出处。

> [调用工具 `WebSearch`] `{"query": "Perseus fail-slow detection cloud storage FAST 2023 USENIX paper Alibaba"}`

有的，Perseus 有正式发表的学术论文，就是这篇 Pangu 论文参考文献 [16] 所指向的那篇。

**论文信息：**
- **标题**：Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems（面向云存储系统的慢故障检测框架）
- **发表会议**：FAST '23（USENIX Conference on File and Storage Technologies，存储领域顶会），这和参考文献 [16] 里写的"发表于 FAST'23, USENIX Association, 2023"完全吻合。
- **作者**：卢瑞明（Ruiming Lu）、徐尔奇（Erci Xu）、张一鸣（Yiming Zhang）等，由上海交通大学、厦门大学、阿里巴巴、浙江师范大学合作完成。参考文献 [16] 列的作者（卢瑞明、徐尔奇、张一鸣……）正是这篇。

**它解决什么问题：**
Perseus 专门检测存储设备的 **fail-slow（慢故障）**——也就是设备没有彻底宕机、还在正常工作，但性能悄悄劣化的情况。这种故障比直接崩溃更难抓，因为设备表面上"健康"，却在拖累尾延迟。Perseus 用一个轻量的回归模型，在**单块盘**的粒度上定位和分析慢故障。

**论文里报告的效果：**
- 在约 24.8 万块盘上监控了 10 个月
- 期间识别出 304 个慢故障案例
- 隔离这些问题盘后，节点级 99.99 分位尾延迟下降了约 48%

这正好对应 Pangu 论文里那句话——Perseus 作为盘古监控系统的一部分，为盘古核心和服务层提供"实时监控及 AI 辅助根因分析"。它的回归模型做的就是这种"从健康表象里挖出慢故障根因"的工作。

**延伸阅读：**
- 期刊扩展版："From Missteps to Milestones: A Journey to Practical Fail-Slow Detection"，发表于 [ACM TOS](https://dl.acm.org/doi/abs/10.1145/3617690)

Sources:
- [Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems (FAST '23)](https://www.usenix.org/conference/fast23/presentation/lu)
- [论文 PDF](https://www.usenix.org/system/files/fast23-lu.pdf)
- [USENIX ;login: 文章：Detecting Fail-Slow Failures in Large-Scale Cloud Storage Systems](https://www.usenix.org/publications/loginonline/detecting-fail-slow-failures-large-scale-cloud-storage-systems)
- [期刊扩展版 (ACM TOS)](https://dl.acm.org/doi/abs/10.1145/3617690)

## 用户

主节点管理 Pangu 中的所有元数据，并使用基于 Raft 的协议来维护元数据的一致性 [12]。为了提升水平扩展性和可扩展性（例如处理数百亿个文件），Pangu 的主节点将单体元数据服务拆分为两个独立的服务：命名空间服务和流元数据服务，其中“流”是对一组数据块的抽象。这两个服务首先通过目录树对元数据进行分区，以实现元数据的局部性；随后，它们进一步使用哈希算法对这些分组进行分区，以实现良好的负载均衡 [13]。命名空间服务提供文件相关信息（如目录树和命名空间），而流元数据服务则提供从文件到数据块的映射关系（即数据块的位置）。数据块服务器以数据块形式存储数据，并配备定制的用户空间存储文件系统（USSFS）。 USSFS 为不同硬件提供了高性能、仅追加型存储引擎（例如针对 HM- SMR 驱动器的 smrstore [14]）。在早期阶段（即 Pangu 2.0 的第一阶段），每个文件均在三个副本的数据块服务器中存储；随后，垃圾回收工作进程（GCWorker）执行垃圾回收操作，并使用擦除编码（EC）存储文件。在 Pangu 2.0 的第二阶段，我们在关键业务场景（如 EBS）中逐步用 EC 替代三副本机制，以减少 Pangu 中的流量放大问题（§4.1.2）。

基于文档解释，其元数据架构

[Request interrupted by user]

主节点管理 Pangu 中的所有元数据，并使用基于 Raft 的协议来维护元数据的一致性 [12]。为了提升水平扩展性和可扩展性（例如处理数百亿个文件），Pangu 的主节点将单体元数据服务拆分为两个独立的服务：命名空间服务和流元数据服务，其中“流”是对一组数据块的抽象。这两个服务首先通过目录树对元数据进行分区，以实现元数据的局部性；随后，它们进一步使用哈希算法对这些分组进行分区，以实现良好的负载均衡 [13]。命名空间服务提供文件相关信息（如目录树和命名空间），而流元数据服务则提供从文件到数据块的映射关系（即数据块的位置）。数据块服务器以数据块形式存储数据，并配备定制的用户空间存储文件系统（USSFS）。 USSFS 为不同硬件提供了高性能、仅追加型存储引擎（例如针对 HM- SMR 驱动器的 smrstore [14]）。在早期阶段（即 Pangu 2.0 的第一阶段），每个文件均在三个副本的数据块服务器中存储；随后，垃圾回收工作进程（GCWorker）执行垃圾回收操作，并使用擦除编码（EC）存储文件。在 Pangu 2.0 的第二阶段，我们在关键业务场景（如 EBS）中逐步用 EC 替代三副本机制，以减少 Pangu 中的流量放大问题（§4.1.2）。

基于文档解释，解释其元数据架构

## Claude Code

这段讲的是 Pangu 的元数据如何组织和存储。核心是一个思路：**把一个会成为瓶颈的"大一统元数据服务"拆成分工明确、可以各自水平扩展的多个部分**。我按层次拆开解释。

## 主节点（Master）与一致性

主节点负责管理 Pangu 里的**所有元数据**（也就是"文件在哪、长什么样、数据块放在哪台机器上"这类描述数据的数据）。因为元数据是整个系统的"地图"，一旦出错或不一致后果严重，所以主节点用**基于 Raft 的协议**来保证一致性。

Raft 是一种分布式共识算法：主节点不是单台机器，而是一组副本，它们通过选主 + 日志复制达成一致。这样即使某个副本宕机，元数据服务依然可用且数据不丢，解决了前面聊过的 HDFS 早期"单 NameNode 单点故障"的问题。

## 关键设计：把单体元数据服务拆成两个

为了能扛住"数百亿个文件"这种规模的水平扩展，Pangu 没有用一个服务管全部元数据，而是**按职责拆成两个独立服务**：

- **命名空间服务（Namespace Service）**：管"文件系统的样子"——目录树、文件名、命名空间这类信息。回答的是"有哪些文件、它们在目录结构里的什么位置"。
- **流元数据服务（Stream Metadata Service）**：管"文件的数据到底存在哪"——即从文件到数据块（chunk）的映射，也就是每个数据块的物理位置。这里的**"流（stream）"是对一组数据块的抽象**，一个文件的实际数据被切成若干 chunk，这些 chunk 组成一个 stream。

这样拆的好处是：查目录、改文件名这类操作只打到命名空间服务，读写数据定位 chunk 只打到流元数据服务，两类负载互不干扰，还能各自独立扩容。

## 两级分区：先按目录树，再按哈希

这两个服务内部为了把元数据分散到多台机器上，用了**两级分区**，顺序和目的都很有讲究：

1. **先按目录树分区**——目的是**局部性（locality）**。同一个目录下的文件元数据尽量放在一起，这样遍历目录、操作相邻文件时数据集中、效率高。
2. **再用哈希对分组做二次分区**——目的是**负载均衡**。只按目录树分会有问题：如果某个目录超级热（比如存了海量文件），它所在的那台机器就会过载。再叠一层哈希，把热点目录内部的元数据打散到多台机器，避免单点过热。

一句话：**目录树分区照顾"相关的数据放一起"，哈希分区照顾"别让某台机器被压垮"**，两者结合兼顾了效率和均衡。

## 数据块服务器（ChunkServer）与 USSFS

元数据之下是真正存数据的层。**数据块服务器（ChunkServer）以 chunk 为单位存储实际数据**，每台 ChunkServer 上配了一个定制的**用户态存储文件系统 USSFS（User-Space Storage File System）**。

这里呼应了前面聊的"内核态 → 用户态"演进：USSFS 不走内核 ext4/xfs 那条老路，而是一个跑在用户态的、**仅追加（append-only）**的存储引擎。append-only 完美契合 SSD 和叠瓦盘的特性（只顺序写、不原地改）。而且 USSFS 能针对不同硬件做专门优化——文档举的例子就是针对 **HM-SMR（叠瓦磁记录）硬盘**的 **smrstore** 引擎（对应参考文献 [14]，同样是 FAST'23 的论文）。

## 数据冗余：从三副本到纠删码（EC）

最后讲数据怎么保证不丢，这里有个随版本演进的变化：

- **Pangu 2.0 第一阶段**：每个文件存**三副本**——同一份数据在三台不同的 ChunkServer 上各存一份。简单可靠，但存储成本高（1 份数据占 3 份空间）。
- **之后**：垃圾回收进程 **GCWorker** 做垃圾回收时，顺带把数据改用**纠删码（EC, Erasure Coding）**存储。EC 类似 RAID 的思路，用"数据块 + 校验块"的方式，能在容忍同样故障数的前提下大幅降低冗余开销（比如从 3 倍降到 1.x 倍）。
- **Pangu 2.0 第二阶段**：在 EBS 等关键业务场景里**逐步用 EC 替代三副本**。文档特别点出目的是**减少流量放大（traffic amplification）**问题——三副本写入意味着一份数据要在网络上传三遍，EC 的写入流量更小，这对带宽是实打实的节省（这正是 §4.1.2 要展开的内容）。

## 整体串起来

把这几层叠起来看，Pangu 的元数据架构是这样一个分层、分治的结构：

| 层次 | 组件 | 职责 |
|---|---|---|
| 一致性 | Master + Raft | 保证元数据高可用、强一致 |
| 元数据（文件视图） | 命名空间服务 | 目录树、文件名、命名空间 |
| 元数据（数据定位） | 流元数据服务 | 文件 → chunk 映射（stream 抽象） |
| 分区策略 | 目录树 + 哈希 | 兼顾局部性与负载均衡 |
| 数据存储 | ChunkServer + USSFS | 用户态 append-only 引擎，按硬件定制 |
| 数据冗余 | 三副本 → EC（GCWorker 转换） | 从高成本高可靠转向低流量放大 |

一句话总结：**Pangu 把元数据按"文件视图"和"数据定位"拆成两个可独立扩展的服务，用"目录树 + 哈希"两级分区同时拿到局部性和负载均衡，用 Raft 保证一致性，底层再用用户态 append-only 的 USSFS 落盘、并从三副本逐步转向纠删码来省带宽——整套设计都是为了在数百亿文件的规模下既扩得动、又跑得快、还省成本。**

## 用户

Pangu监控系统（如Perseus [16]）为Pangu核心与Pangu服务层提供实时监控及AI辅助根因分析服务。  是否有对应的额论文

## Claude Code

有的，就是上一条我已经找到的那篇——参考文献 [16] 指向的 Perseus 论文。这句话里的"Pangu 监控系统（如 Perseus）"对应的正式论文是：

**Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems**，发表于 **FAST '23**（USENIX 存储顶会），作者为卢瑞明（Ruiming Lu）、徐尔奇（Erci Xu）、张一鸣（Yiming Zhang）等，由上海交通大学、厦门大学、阿里巴巴、浙江师范大学合作完成。

它和这句话的对应关系很直接。Pangu 论文说监控系统提供"实时监控及 AI 辅助根因分析"，而 Perseus 论文做的就是这件事的核心部分:用一个轻量的**回归模型**在单块盘粒度上**实时**捕捉 fail-slow(慢故障)——设备没宕机但性能悄悄劣化的情况——并定位到具体是哪块盘出问题,这就是所谓的"AI 辅助根因分析"。论文里报告在约 24.8 万块盘上监控 10 个月、识别出 304 个慢故障案例,隔离后节点级 99.99 分位尾延迟下降约 48%。

需要说明一点:这句话用的是"如 Perseus"(such as),意味着 Perseus 是盘古监控体系里的一个代表性组件,而非监控系统的全部。Perseus 专注在存储设备慢故障检测这个子问题上,有独立成文的论文;盘古整体的监控体系(指标采集、告警、更广义的根因分析)不一定每个部分都有单独发表的论文,文档这里只是举 Perseus 作为有据可查的例子。

论文链接:
- [Perseus: A Fail-Slow Detection Framework for Cloud Storage Systems (FAST '23)](https://www.usenix.org/conference/fast23/presentation/lu)
- [论文 PDF](https://www.usenix.org/system/files/fast23-lu.pdf)
- [期刊扩展版 "From Missteps to Milestones" (ACM TOS)](https://dl.acm.org/doi/abs/10.1145/3617690)

## 用户

盘古是阿里巴巴集团旗下的专有存储系统，为阿里巴巴的核心业务及阿里云提供存储基础设施支持。过去几年间，我们分享了在盘古系统多个方面的实践经验，例如 RDMA [17]的大规模部署、面向横向扩展云存储服务的键值引擎[24]、为 EBS 存储服务共同设计的网络与存储软件栈[18]，以及命名空间元数据服务的一些关键设计[13]。本文重点介绍我们在演进盘古系统过程中积累的实践经验，旨在提供统一的低延迟、高吞吐量的存储服务，以支持阿里巴巴所有业务及阿里云的发展，应对硬件技术的兴起以及盘古业务模式的转型。
中 命名空间元数据服务的一些关键设计 是否有对应的论文

## Claude Code

我先从论文参考文献里找到 [13] 的确切条目，再核实它是否为正式发表的论文。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

有的。这句话里"命名空间元数据服务的一些关键设计 [13]"对应的论文，就是参考文献 [13]：

**InfiniFS: An Efficient Metadata Service for Large-Scale Distributed Filesystems**（面向大规模分布式文件系统的高效元数据服务），发表于 **FAST '22**（USENIX 存储顶会），第 313–328 页，作者为吕文浩、卢悠悠、张一鸣、段佩乐、舒继武。

这篇论文正好对应前面那段元数据架构里讲的内容。它要解决的核心问题是:当文件数达到数百亿级别时,元数据服务怎么既扩得动、又保持高性能。它的几个关键设计思路和 Pangu 论文里描述的高度一致:

- **把元数据按访问特征拆分**——文件的目录结构信息(命名空间)和文件内容相关的属性分开管理,这对应 Pangu 把元数据拆成命名空间服务和流元数据服务的思路。
- **两级分区**——先利用目录树做分区保证局部性,再做哈希打散保证负载均衡,这正是前面那段文字里"先通过目录树分区、再用哈希分区"的来源。
- **预测式路径解析**——让客户端能并行、推测式地解析目录路径,避免一层层串行查询目录树带来的延迟,这是大规模文件系统元数据访问的一个关键优化。

所以可以这样理解:Pangu 论文在正文里只是简要提到"命名空间元数据服务有一些关键设计",而把完整的技术细节交给了 InfiniFS 这篇专门的论文去展开。这和前面 Perseus [16]、Fisc [15]、smrstore [14] 的情况一样——Pangu 这篇综述性论文大量引用了阿里在各个子系统上单独发表的论文,InfiniFS 就是其中负责"元数据服务"这一块的那篇。

需要的话,我可以上网帮你找 InfiniFS 的 PDF 原文链接和更详细的技术细节。

## 用户

InfiniFS 是否是Pangu 的元数据架构？

## Claude Code

不完全是。更准确地说：**InfiniFS 不等于"盘古的元数据架构"，它是描述盘古元数据架构中"命名空间服务"这一部分关键设计的论文。** 两者是"部分"与"整体"的关系，不能划等号。

从你引用的那句话看，Pangu 论文的措辞是"命名空间元数据服务的一些关键设计 [13]"，而 [13] 就是 InfiniFS。注意这里限定得很精确——是"命名空间元数据服务"的"一些关键设计"，不是"盘古的元数据架构"整体。

把前面聊过的元数据架构对照一下就清楚了。盘古完整的元数据架构包含好几层：

- Master + Raft 保证一致性
- 拆成**两个**服务：命名空间服务 **和** 流元数据服务
- 两级分区（目录树 + 哈希）
- 底层 ChunkServer + USSFS

InfiniFS 对应的只是其中**命名空间服务**那一块。InfiniFS 这篇 FAST'22 论文的核心贡献——把目录的"访问元数据"和"内容元数据"解耦、推测式路径解析、乐观的元数据缓存等——正是用来支撑"数百亿文件下命名空间服务怎么扩展得动、查得快"。而**流元数据服务**（文件到数据块的映射、stream 抽象）这块不在 InfiniFS 的范围内，是盘古元数据架构的另一半。

还有一点值得说明，而且我需要坦白这是我无法从文档完全确认的：InfiniFS 作为一篇独立发表的学术论文，和它在盘古生产系统里的实际落地形态，不一定一字不差地一致。论文往往描述的是经过提炼、理想化的设计，生产系统会有工程取舍。Pangu 论文用的词是这些设计被"引用/应用"，比较稳妥的理解是——**InfiniFS 的设计思想构成了盘古命名空间元数据服务的技术基础**，而不是说"盘古的元数据服务就是把 InfiniFS 原封不动搬上去"。

所以结论：InfiniFS 是盘古元数据架构里命名空间服务那一部分的关键设计来源和对应论文，但盘古的元数据架构比 InfiniFS 覆盖的范围更大。如果你想完整理解盘古元数据，InfiniFS（命名空间侧）要和流元数据服务、Raft、两级分区这些一起看才是全貌。

## 用户

InfiniFS 发表是否属于 阿里巴巴

## Claude Code

我核实一下 InfiniFS 这篇 FAST'22 论文的作者单位，确认是否属于阿里巴巴。

> [调用工具 `WebSearch`] `{"query": "InfiniFS Efficient Metadata Service Large-Scale Distributed Filesystems FAST 2022 authors affiliation Alibaba"}`

让我从 USENIX 官方页面确认完整的作者单位，给你准确答案。

> [调用工具 `WebFetch`] `{"prompt": "List the full author names and each author's institutional affiliation for the InfiniFS paper. Does any author have an Alibaba affiliation?", "url": "https://www.usenix.org/conference/fast22/presentation/lv"}`

## 用户

> [工具报错] Unable to verify if domain www.usenix.org is safe to fetch. This may be due to network restrictions or enterprise security policies blocking claude.ai.

## Claude Code

USENIX 页面被网络策略拦住了，我换一个来源核实作者单位。

> [调用工具 `WebSearch`] `{"query": "InfiniFS FAST 2022 Wenhao Lv Youyou Lu Yiming Zhang Peiquan Duan Jiwu Shu Tsinghua Alibaba affiliation"}`

InfiniFS 不是单纯的阿里巴巴论文，而是**以清华大学为主导、阿里巴巴参与合作**的论文。阿里巴巴只贡献了作者之一，不是主导方。

根据 USENIX 官方 PDF 确认的完整作者单位：

| 作者 | 单位 |
|---|---|
| 吕文浩（Wenhao Lv） | 清华大学计算机系（第一作者） |
| 卢悠悠（Youyou Lu） | 清华大学 |
| 张一鸣（Yiming Zhang） | 厦门大学信息学院 |
| 段佩乐（Peile Duan） | **阿里巴巴集团** |
| 舒继武（Jiwu Shu） | 清华大学 / 厦门大学 |

所以这是一篇**清华大学牵头、联合厦门大学和阿里巴巴**完成的论文。阿里巴巴的参与体现在作者段佩乐身上——他来自阿里巴巴集团，论文带有产业界背景，研究目标（支撑数百亿文件规模的元数据服务）也直接对应阿里的真实需求，这解释了为什么它的设计能被盘古采用。

顺带纠正一下之前回答里的两个小误差，以官方 PDF 为准：阿里的那位作者是**段佩乐（Peile Duan）**，不是"段佩乐/Peiquan Duan"的拼法；张一鸣属于**厦门大学**，不是清华或阿里。

和前面那个 Perseus [16] 的情况对比一下很有意思：两篇都是 FAST 会议论文、都有阿里参与、都被盘古引用，但主导单位不同——Perseus 的作者构成里阿里的分量更重（卢瑞明、徐尔奇等多人来自阿里工程团队），而 InfiniFS 更偏学术主导（清华牵头，阿里只占一位作者）。这也符合它们的性质：Perseus 是直接部署在生产系统里的工程框架，InfiniFS 更像是提供设计思想基础的学术成果。

来源：
- [InfiniFS: An Efficient Metadata Service for Large-Scale Distributed Filesystems (FAST '22)](https://www.usenix.org/conference/fast22/presentation/lv)
- [官方 PDF](https://www.usenix.org/system/files/fast22-lv.pdf)
- [第一作者吕文浩个人主页（清华）](https://storage.cs.tsinghua.edu.cn/~lwh/)

## 用户

许多分布式存储系统已被设计并部署[10,19–21]。其中一些是开源系统（例如 HDFS [20]和Ceph[22]），另一些则是由不同行业组织使用的专有系统（例如 GFS [19]、Tectonic[10]和AWS[23]）。
盘古是阿里巴巴集团旗下的专有存储系统，为阿里巴巴的核心业务及阿里云提供存储基础设施支持。过去几年间，我们分享了在盘古系统多个方面的实践经验，例如 RDMA [17]的大规模部署、面向横向扩展云存储服务的键值引擎[24]、为 EBS 存储服务共同设计的网络与存储软件栈[18]，以及命名空间元数据服务的一些关键设计[13]。本文重点介绍我们在演进盘古系统过程中积累的实践经验，旨在提供统一的低延迟、高吞吐量的存储服务，以支持阿里巴巴所有业务及阿里云的发展，应对硬件技术的兴起以及盘古业务模式的转型。

从这段表述中，是否可以推理出 命名空间元数据服务的一些关键设计 来自盘古

## Claude Code

可以推理出来，而且这段话的句式结构相当明确地支持这个推论。关键在于主句：

"我们分享了在**盘古系统**多个方面的实践经验，例如 ……**以及命名空间元数据服务的一些关键设计** [13]。"

拆解一下逻辑：

1. 主语是"我们"——即盘古/阿里巴巴团队。
2. 宾语核心是"**盘古系统**多个方面的实践经验"，"多个方面"被限定为"盘古系统"的方面。
3. "例如"后面列的 RDMA 部署、键值引擎、EBS 网络存储栈、以及命名空间元数据服务的关键设计 [13]，都是对"盘古系统多个方面"的举例。

所以在语法上，"命名空间元数据服务的一些关键设计 [13]"和前面那几项并列，共同作为"盘古系统的一个方面"被列出，并且是"我们（盘古团队）分享过实践经验"的内容。按这个结构，**完全可以推出：命名空间元数据服务的这些关键设计是盘古系统的组成部分、是在盘古里实践/落地的。**

不过有一个重要的边界需要分清楚，否则容易把推论推得过头：

这段话支持的是"**这些设计属于盘古、部署在盘古里**"，而**不能**由此推出"这些设计完全由阿里巴巴独自发明"。这是两个不同维度的问题。"我们分享了……的实践经验"说的是归属和应用——这些设计是盘古团队当作自己系统的一部分拿出来分享的；但它没有、也无法从这段文字里告诉你学术成果的作者归属。

而这恰好和前面查到的事实能对上、并不矛盾：参考文献 [13] 的 InfiniFS 论文是**清华大学牵头、厦门大学和阿里巴巴合作**的（阿里的段佩乐是作者之一）。把两件事合起来理解就是——InfiniFS 是一篇偏学术主导的论文，提供了设计思想；而这些设计被应用进了盘古的命名空间元数据服务，所以盘古团队可以把它作为"盘古系统的一个方面"来分享。

所以结论是：**从这段表述可以推理出"命名空间元数据服务的关键设计是盘古的一部分、源于盘古的实践"，这是文本本身支持的；但"源于盘古"要理解为"属于/落地于盘古"，而非"由阿里独家原创"——后者需要看论文作者归属，不在这段文字的射程之内。**

## 用户

面向横向扩展云存储服务的键值引擎[24] 指的是什么

## Claude Code

我从论文参考文献里查出 [24] 的确切条目再核实。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

参考文献 [24] 指的是 **ArkDB** 这篇论文——盘古面向横向扩展云存储服务的键值引擎。

**论文信息：**
- **标题**：ArkDB: A Key-Value Engine for Scalable Cloud Storage Services（一种适用于可扩展云存储服务的键值引擎）
- **发表会议**：SIGMOD '21（数据库领域顶会），第 2570–2583 页，ACM，2021
- **作者**：朱攀、卢清达、陈硕、王瑞、徐一康、吴继胜（阿里团队）

**它是什么、解决什么问题：**

ArkDB 是一个**键值存储引擎（KV engine）**。在盘古的体系里，很多上层云存储服务（比如对象存储、表格存储这类）本质上需要一个能存"键 → 值"映射的底层引擎来管理数据和元数据。ArkDB 就扮演这个角色——它构建在盘古的**append-only（仅追加）分布式存储**之上，为这些需要横向扩展（scale-out）的云存储服务提供 KV 能力。

它的几个关键点，正好和前面聊过的盘古设计一脉相承：

- **面向横向扩展**：传统单机 KV 引擎（如 LSM-tree 的 RocksDB）扩展能力有限，ArkDB 的设计目标是能随云规模水平扩展，支撑海量数据和高并发。
- **存算分离**：它把计算（KV 引擎逻辑）和存储（盘古）解耦，数据落在盘古的共享存储上，而不是绑死在本地盘。这和 PolarDB、盘古整体的存算分离思路一致，好处是能独立弹性扩缩、快速故障恢复。
- **适配 append-only**：盘古底层是只追加的，ArkDB 的存储结构（通常是 LSM-tree 变体）天然契合这种"顺序写、后台合并"的模式，前面讲 SSD 为什么偏爱顺序写时提到的道理在这里同样适用。

**在这段话里的作用：**

Pangu 论文把 ArkDB [24] 和 RDMA 部署 [17]、EBS 网络存储栈 [18]、命名空间元数据服务 [13] 并列，都是作为"盘古团队过去分享过的实践经验"的例子。它和 InfiniFS 的关系类似——InfiniFS 负责"文件系统元数据服务"那块，ArkDB 负责"KV 引擎"那块，各自是盘古生态里一个专门子系统的对应论文。

不过有一点和前面几篇不同值得提一下：ArkDB 发表在 **SIGMOD**（数据库会议），而 InfiniFS、Perseus、smrstore、Fisc 都发在 **FAST**（存储会议）。这反映了 ArkDB 的定位——它更偏"数据库/KV 引擎"一侧，是连接盘古底层存储和上层数据服务之间的那一层。

需要的话，我可以上网帮你核实 ArkDB 的作者单位（确认是否纯阿里）或拉取更详细的技术设计。

## 用户

ArkDB 在盘古体系处于哪个位置

## Claude Code

ArkDB 处在**盘古核心存储之上、上层云存储服务之下的那一层**——它是一个承上启下的键值引擎，而不是盘古核心本身的一部分。

用前面聊过的盘古三层结构来定位（盘古核心 → 盘古服务层 → 监控系统），ArkDB 的位置是这样的：

- **向下**，它构建在**盘古核心**提供的 append-only 分布式存储之上。也就是说 ArkDB 自己不管理裸盘，它把数据持久化这件事交给盘古核心（Master 管元数据、ChunkServer + USSFS 落盘），自己专注在"键值怎么组织、怎么索引、怎么合并"这一层逻辑。这正是存算分离——ArkDB 是"计算/引擎"，盘古核心是"存储"。

- **向上**，它为需要横向扩展的云存储服务提供 KV 能力。很多上层服务（典型的是表格存储 Tablestore 这类结构化/半结构化存储，以及对象存储的元数据管理）本质上要的就是一个"键 → 值"的高性能映射，ArkDB 就是喂给它们的那个引擎。

所以它和你前面问过的那几个子系统不在同一个位置上，对照一下更清楚：

| 组件 | 在盘古体系中的位置 |
|---|---|
| 盘古核心（Master + ChunkServer/USSFS） | 最底层，管元数据和实际落盘 |
| **ArkDB** | **中间引擎层**，建在核心之上，为上层服务提供 KV 能力 |
| InfiniFS（命名空间元数据服务设计） | 盘古核心内部，文件系统元数据那一块 |
| 服务层（EBS、OSS、NAS、Fisc） | 面向用户的云存储服务 |
| Perseus | 旁路的监控/慢故障检测 |

要特别区分一点：ArkDB 和 InfiniFS 虽然名字里都带"元数据/存储"，但层次不同。InfiniFS 讲的是**盘古核心自己的文件系统元数据服务**（目录树、文件到块的映射），是核心内部的构件；而 ArkDB 是**架在盘古核心外面的一个独立 KV 引擎**，服务于上层应用，自己又反过来把数据存回盘古。一个在核心里面，一个在核心上面。

这也呼应了它为什么发表在 SIGMOD（数据库会议）而不是 FAST（存储会议）——ArkDB 的角色更接近"跑在分布式存储之上的数据库/KV 引擎"，是连接盘古底层存储和上层数据服务之间的桥梁那一层。

## 用户

盘古中的元数据是否持久化

## Claude Code

我查一下文档里关于元数据存储、持久化的具体表述，确保回答有依据。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

是的，盘古中的元数据是持久化的，而且在**多个层次**上都有持久化机制。文档里能看到至少三处佐证，分别对应元数据的不同类型。

**1. 主节点的元数据（命名空间、文件到块的映射）——靠 Raft 持久化。** 文档说"主节点管理 Pangu 中的所有元数据，并使用基于 Raft 的协议来维护元数据的一致性"。Raft 本身是一个带持久化日志的共识协议：元数据的每次变更会以日志形式复制到多个副本并落盘，所以主节点的元数据不只是放在内存里，而是持久化且多副本冗余的。这保证了主节点宕机重启后元数据不丢、还能恢复到一致状态。

**2. 数据块自带的元数据——随数据一起落盘（自包含布局）。** 这是盘古一个很有特色的设计。文档讲到它用"自包含的分块布局"，每个 chunk 的 footer（脚注区）里直接存着这个块的元数据——chunk ID、chunk 长度、CRC 校验和。也就是说块的元数据和块数据写在同一次操作里、一起持久化到存储介质上。这么做的动机文档也写了：传统 ext4 要把文件和元数据分两次写入 SSD，既增加延迟又损耗寿命；盘古把两者合成一次写，既快又省盘。

**3. ChunkServer 内存中的元数据副本——靠检查点（checkpoint）持久化。** 文档描述：ChunkServer 会把块元数据的副本暂存在内存里以便快速访问，但同时"定期将该信息的检查点复制到存储介质上"。一旦发生故障、有写入没完成，ChunkServer 就从检查点加载元数据，再和块里自包含的元数据（footer）比对，必要时用 CRC 校验把状态恢复到最新。所以内存里的那份是加速用的缓存，真正的持久化副本在介质上的检查点 + 块自包含元数据里。

**4. USSFS 的元数据——靠日志回放重建。** 底层的用户态文件系统 USSFS 不像 ext4 那样维护目录层级结构，而是"所有文件操作均记录到日志文件中，挂载文件系统时通过回放日志重建元数据"。这是典型的日志式持久化——元数据的权威来源是持久化的操作日志，内存结构在启动时重放日志恢复出来。

把这几点串起来看，盘古对元数据持久化的整体思路很清晰：**内存里放的是为了低延迟访问的缓存副本，而持久化的权威来源分布在 Raft 日志、块自包含的 footer、检查点和 USSFS 操作日志里**。这种"内存加速 + 多重持久化 + CRC 校验兜底"的组合，既满足了 SSD/RDMA 时代对低延迟的要求，又保证了故障后元数据能完整恢复、不丢不乱。

需要补充一点边界：文档没有逐字说"元数据是持久化的"这句结论，上面是我综合 Raft、自包含布局、检查点、日志回放这几处机制推出来的——但这几处机制本身都是文档明确描述的，指向的结论一致，所以可以有把握地说盘古的元数据是持久化的。

## 用户

此外，Pangu 还部署了新型机制，在动态环境中提供此类服务等级保障，例如应对滞后节点及瞬态/永久性故障（§3.3） 指的是什么

## Claude Code

我查一下文档 §3.3 这部分的具体内容，再给你解释这些机制指的是什么。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

这段话是 §3.3 的"预告"——它承诺后面会讲盘古在动态生产环境里保障 SLA（服务等级）的机制。我把 §3.3 的实际内容抽出来确认，再给你准确解释，因为上一次抓取没完整覆盖到它。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

这句话是全文第 3 章的"预告句"——它说盘古除了靠文件系统重构（§3.1）和用户态操作系统（§3.2）把 I/O 延迟压到 100 微秒级之外，还专门设计了一组机制，用来保证在真实、动态的生产环境里**即使出故障也能守住性能承诺（SLA）**。它点名的两类麻烦——"滞后节点（laggard）"和"瞬态/永久性故障"——以及对应的解决办法，完整内容在 §3.3「高性能 SLA 保障」里。我把这节读完了，下面逐一解释。

先澄清两个关键词：

- **滞后节点（laggard）**：就是前面聊 Perseus 时说的 fail-slow——节点没宕机、还在干活，但变慢了（比如 SSD 老化、网络抖动）。它危险在于"看起来健康却拖慢尾延迟"。
- **瞬态/永久性故障**：瞬态故障是一过性的（网络丢包、临时抖动，过一会儿自己好），永久性故障是真坏了（SSD 损坏、服务器宕机，不会自愈）。两者要用不同策略应对。

盘古为此部署了五个机制，核心目标是把 P999（99.9 分位）尾延迟稳定在毫秒级：

**1. 应对抖动的"追赶（catch-up）"机制——对付写入抖动。** 这是最有特色的一个。写数据要写多个副本（比如 MaxCopy=3），正常要等 3 个都写成功才算完。但只要 3 个副本里有 MinCopy（比如 2）个先写成功，客户端就立刻给应用返回"成功"，不傻等那个慢的第三个。那个还没写完的副本被暂存在客户端内存里，再等一个毫秒级的小间隔 t：若它在 t 内也写成功就释放；若没写完但差得不多就重试；差太多就把它"封存"、通知主节点从其它副本补一份。这样慢节点不会拖累整体写延迟。论文强调它经过仔细选参数后不会增加丢数据风险——因为那第三个副本其实还在客户端内存里，相当于仍有 3 份，而且这机制已用了十多年没出过事。

**2. 持续写入（continuous write）机制——对付写入时的块故障（永久性）。** 如果写到一半某个 chunk 坏了，不停下来干等，而是把这个坏块"封存"、把已写成功的长度上报主节点，然后换一个**新块**接着写剩下的数据。坏块里的数据后台再用其它副本慢慢补齐。目的是别让单个块故障卡住整条写入路径。

**3. 备份读取（backup read）机制——对付读取抖动（瞬态）。** 读数据时，如果先发出的读请求迟迟不返回，客户端不干等，而是**再向别的 ChunkServer 发一个备份读请求**，谁先回用谁的。盘古会根据不同盘型、不同 I/O 大小实测延迟，动态决定"等多久才发备份读"以及"最多发几个"，既降延迟又不至于把系统压垮。（前面 §3.1.2 讲重型客户端时提到的"备用读取"就是指这个。）

**4. 黑名单（blacklist）机制——隔离慢节点和坏节点。** 这是直接针对 laggard 和故障节点的。分两种：**确定性黑名单**装"确定坏了"的（如 SSD 损坏）；**非确定性黑名单**装"还能用但变慢了"的——延迟越高、被拉黑的概率越大，超过全体中位延迟数倍就以概率 1 拉黑。被拉黑后客户端定期发探测请求（约每秒一次）试探它是否恢复，好了再放出来。还有两个工程细节：限制黑名单总数以免可用节点太少、给每个节点设过渡期防止反复横跳，而且 TCP 链路和 RDMA 链路各维护一份独立黑名单。

**5. 快速自愈。** 集群出异常时能在短时间内自动恢复到正常状态（配合前面讲过的自包含块布局 + 检查点 + CRC 的恢复能力）。

把这五个串起来看，它们覆盖了"读、写、节点"三个维度，而且对瞬态和永久故障分别处理：

| 机制 | 针对的问题 | 做法一句话 |
|---|---|---|
| 追赶 | 写入抖动（慢副本） | 多数副本写成功就返回，慢的后台追 |
| 持续写入 | 写入时块永久故障 | 封存坏块、换新块继续写 |
| 备份读取 | 读取抖动 | 读慢了就另发一个读，谁快用谁 |
| 黑名单 | 慢节点 / 坏节点 | 按延迟概率拉黑并隔离，探测后放回 |
| 快速自愈 | 集群级异常 | 短时间自动恢复到正常状态 |

效果上，§3.4 的评估给了实证：2018 年双 11 峰值每秒 55 万笔交易下，数据库访问延迟仍低于 280 微秒；在线 EBS 一个月的写尾延迟稳定低于 1 毫秒，在线搜索的读尾延迟低于 5 毫秒。这些数字就是这套 SLA 保障机制在真实动态环境里"扛住了"的证明。

一句话总结：这句话预告的，是盘古在"把延迟做低"之后更难的一步——**保证这个低延迟在有慢节点、有故障的真实环境里也不塌**，靠的就是 §3.3 里追赶、持续写入、备份读取、黑名单这套以"不等慢的、绕开坏的"为核心思想的容错机制。

## 用户

3.1.1 统一且仅支持追加操作的持久化层
Pangu 的持久化层为所有 Pangu 存储服务（如 EBS 、OSS 和 NAS）提供接口。在 Pangu 的早期开发阶段，持久化层为不同的存储服务提供不同的接口。例如，它为低延迟 NAS 服务提供 LogFile 接口，而为高吞吐量 Maxcompute 数据分析服务提供 TempFile 接口。然而，这种设计带来了显著的开发和管理复杂性。具体而言，对于每个存储服务，Pangu 的开发人员都必须设计并实现一个新的接口。这是一个复杂、耗时且易出错的流程。
为简化 Pangu 的开发与管理流程，并确保所有存储服务均能在 SSD 上实现高性能、低延迟的 I/O 性能——基于计算机网络的分层架构考量——Pangu 引入了一种名为 FlatLogFile 的统一文件类型（图 2）。具体而言，FlatLogFile 具有仅追加语义特性；上层服务（如 OSS）可配备类键值映射机制以更新其数据，以及垃圾回收机制以压缩历史数据。FlatLogFile 为存储服务提供了简洁、统一的接口以执行数据操作。此外，Pangu 开发者需确保通过 FlatLogFile 执行的数据操作——尤其是写入操作——能在存储介质上高效且可靠地执行。如此一来，存储服务的所有升级与变更对 Pangu 开发者而言均呈透明化，从而极大简化了 Pangu 的开发与管理工作。

有没有更像详细介绍 FlatLogFile 资料，或者类似思路的开源实现

## Claude Code

这个问题分两部分:FlatLogFile 本身的详细资料,以及"统一 append-only 持久层"这类思路的开源实现。我先搜一下。

> [调用工具 `WebSearch`] `{"query": "Pangu FlatLogFile append-only unified persistence layer storage"}`

> [调用工具 `WebSearch`] `{"query": "append-only shared log distributed storage open source LogDevice BookKeeper Delos CORFU"}`

关于 FlatLogFile 本身的"详细资料"几乎没有——它是盘古 2.0 的内部文件类型，公开资料里除了这篇 FAST'23 论文本身对它的描述，网上没有专门文档（我搜了"FlatLogFile"这个确切名字，没有任何独立介绍）。所以最权威的 FlatLogFile 资料就是你手上这篇论文（[FAST'23 PDF](https://www.usenix.org/system/files/fast23-li-qiang_more.pdf)）的 §3.1.1 和 §3.2.3。不过它背后的**设计思路**是业界成熟的"共享日志 / append-only 持久层"范式，有好几个经典论文和开源实现可以对照着读。

先说清楚 FlatLogFile 是什么思路。它的核心就三条，和这类系统完全一致：

- **只追加语义（append-only）**：数据只往文件尾部追加，不原地改。这契合 SSD 顺序写友好、怕随机写的特性（前面聊过的道理）。
- **统一接口**：用一种文件类型取代早期按服务定制的 LogFile / TempFile 等多种接口，让上层服务（OSS、EBS、NAS）共用一套持久化原语。
- **把"可变语义"推给上层**：FlatLogFile 自己只管"可靠高效地追加"，而"更新数据"靠上层加一层**键值映射**（新值追加、旧值标记失效）、"回收空间"靠上层加**垃圾回收/compaction**。这正是 LSM-tree 和日志结构存储的通用套路。

## 最接近的学术源头

**CORFU**（NSDI'12，["CORFU: A Shared Log Design for Flash Clusters"](http://www.cs.cornell.edu/courses/cs5414/2017fa/papers/Corfu.pdf)）是这个范式的理论奠基。它把一整个闪存集群抽象成**一条全局共享日志**，客户端只管往日志尾部 append、从日志体里随机读。它论证了"用一条 append-only 日志作为底座，就能在上面构建强一致的数据库、KV 存储、复制状态机、元数据服务"——这和盘古用 FlatLogFile 托起 OSS/EBS/NAS 的思路是同一个。想理解 FlatLogFile 为什么这么设计，CORFU 是最值得读的一篇。

**Delos**（OSDI'20，"Virtual Consensus in Delos"）是 Meta 把 CORFU 思想产品化的后续，用"虚拟共享日志"支撑控制面元数据存储。它不是独立开源项目，但论文很有参考价值，展示了共享日志之上如何做可插拔后端。

## 可以直接看代码的开源实现

**Apache BookKeeper**（[github.com/apache/bookkeeper](https://github.com/apache/bookkeeper/)）是最值得研究的一个——一个专为 **append-only 负载**优化的、可扩展、容错、低延迟的日志存储服务。它是 Apache Pulsar 的底层存储引擎，活跃维护中。它的核心概念 "ledger"（只追加、写完即封存 seal、之后只读）和盘古的 chunk 生命周期（打开 → 追加 → 封存 → 只读）几乎一一对应，连前面聊过的"封存（seal）"操作都是同名同义。如果你想看一个生产级的、思路最接近盘古 chunk 层的开源代码，BookKeeper 是首选。

**LogDevice**（[github.com/facebookarchive/LogDevice](https://github.com/facebookarchive/LogDevice)，Meta）把数据组织成"日志"而非"文件"——面向记录、只追加、可裁剪（trim）。思路很贴切，但要注意**这个仓库已归档（2022 年初停止维护）**，适合读设计不适合用。

## 其他角度的参照

如果你想理解盘古"统一持久层"这个更大的架构命题（而不只是单个文件类型），有一篇 **Pangea**（["Pangea: Monolithic Distributed Storage for Data Analytics"](https://arxiv.org/html/1808.06094v2)，Rice/IBM，注意是 Pangea 不是 Pangu）值得一读——它主张不要用 HDFS+Alluxio+Spark 层层叠加，而是用一个系统统管中间数据、缓存、放置和恢复，和盘古"一个统一底座托起所有上层服务"的理念相通。

另外盘古团队自己还有一篇相关论文（SOCC'19，["Analysis of and Optimization for Write-dominated Hybrid Storage Nodes in Cloud"](http://acmsocc.org/2019/slides/socc19-slides-s9-liu.pdf)），讲写密集混合存储节点的优化，和 FlatLogFile 的落盘层关系更近，可以作为同系列阅读。

## 怎么安排阅读

如果目标是**理解 FlatLogFile 的设计动机和理论基础**，读 CORFU；如果目标是**看一套能对照盘古 chunk 层的生产级代码**，读 Apache BookKeeper 的 ledger/bookie 实现；如果想了解**这套思想在超大规模下的演进**，读 Delos。盘古 FlatLogFile 本身的权威描述只有这篇 FAST'23 论文，没有更详细的公开资料。

一个诚实的边界：以上开源系统和 FlatLogFile 是"同一设计范式"，不是"同一实现"。BookKeeper 更偏消息/日志流场景，CORFU 是研究原型，它们都不会和盘古的 chunk 自包含布局、USSFS 用户态引擎这些细节完全对应——盘古那些是它结合 SSD+RDMA+自研硬件做的专门工程，公开实现里没有等价物。

## 用户

分析 Apache BookKeeper 的读写架构

## Claude Code

Apache BookKeeper 的读写架构核心是一句话:**用"单写者 + 仅追加的 ledger"把一致性简化掉,再在每台存储节点(bookie)内部把写 I/O 和读 I/O 物理隔离开,从而同时拿到低写延迟和稳定读性能。** 这正是它适合做 append-only 负载(以及被 Pulsar 当底座)的原因。下面分层拆解。

## 几个基础抽象

- **Entry(记录)**:最小的读写单位,一条带 ID 的数据。
- **Ledger(账本)**:一段**仅追加**的 entry 序列,是存储的基本单元。它有严格的生命周期:**打开 → 持续追加 → 封存(close/seal)→ 之后永久只读、不可变**。这和前面聊过的盘古 chunk "打开→追加→封存→只读"几乎一模一样。
- **Bookie**:一台 BookKeeper 存储服务器。
- **Ensemble(集合)**:存某个 ledger 的那组 bookie。
- **三个 quorum 参数**:Ensemble size `E`(这个 ledger 的数据分散在几台 bookie 上)、Write Quorum `Qw`(每条 entry 写几个副本)、Ack Quorum `Qa`(写者收到几个 ack 就算成功)。约束是 `E ≥ Qw ≥ Qa`。

**条带化(striping)**:当 `E > Qw` 时,entry 按轮转(round-robin)分散到 ensemble 的不同 bookie 上——第 i 条 entry 写到从 `i % E` 开始的连续 Qw 个 bookie。这样一个 ledger 的写入压力摊到更多机器上,吞吐更高。

元数据(每个 ledger 的 ensemble 构成、Qw/Qa、状态、封存时的 lastEntryId)存在 **ZooKeeper 或 etcd** 里,不放在 bookie 上。

## 写路径

写分客户端和 bookie 内部两段。

**客户端侧**:每个 ledger **只有一个写者**(single-writer),这是整个一致性模型的基石——写者自己就是定序器,给 entry 分配单调递增的 ID,不需要为每条写做分布式共识。对每条 entry,客户端按条带规则并发发给 Qw 个 bookie,**只要收到 Qa 个 ack 就向应用返回成功**,不等最慢的那几个。这个"Qa < Qw 提前确认"的设计,和盘古 §3.3 的追赶机制(MinCopy 个副本成功就返回,慢的后台追)是同一个思想。

写者维护一个关键水位 **LAC(Last Add Confirmed)**:已被 Qa 个 bookie 确认的最后一条 entry 的 ID。LAC 会被捎带(piggyback)在后续 entry 里传播出去,它决定了读者能读到哪儿(见下)。

**Bookie 内部**(这是架构最精彩的部分,刻意把写路径和读路径拆成两套存储结构):

1. **Journal(写前日志)**:entry 一到 bookie,**首先顺序追加到 journal 并 fsync**——durability 就靠这一步保证。journal 是纯顺序写,通常放在一块专用的快盘(NVMe/SSD)上。bookie 对 journal 返回 ack 后,客户端那条写就算持久化了。
2. **Write cache / memtable**:entry 同时进内存写缓存。
3. **Entry log(账本存储)**:后台把写缓存里**来自多个 ledger 的 entry 聚合**,批量刷到 entry log 文件里。注意这里是多 ledger 混写、顺序落盘,不是每个 ledger 一个文件。
4. **Index(索引)**:记录 `(ledgerId, entryId) → entry log 里的物理位置`。默认的 `DbLedgerStorage` 用 **RocksDB** 存这个索引。

所以 bookie 的写是"journal 先扛 durability(顺序写+fsync),entry log 和 index 异步做长期存储"的两段式。journal 决定延迟,entry log 决定容量和读。

## 读路径

读时,bookie 通过 index 查到 entry 在 entry log 里的位置,再去 entry log 读,配一层读缓存服务热点。

**关键设计是读写 I/O 隔离**:journal 盘只承担写(顺序 append),entry log + index 盘承担读。理想部署是 journal 和 entry log 分别放不同物理设备。这样**追尾读(tailing read)和补读(catch-up read)不会去抢写入的 I/O**,写延迟因此保持稳定——这是 BookKeeper 相比"读写混在同一套文件上"的系统最大的工程优势。

**LAC 决定可读边界**:读者(尤其是 Pulsar 里的追尾消费者)只能读到 LAC 为止。因为 LAC 代表"已被 Qa 个副本确认"的位置,读者永远不会读到还没达到 ack 要求、可能在故障中丢失的数据,一致性由此保证。追尾读者还会用 **long-poll LAC** 的方式等新数据到来。

## 一致性与故障恢复

这套架构在故障时怎么守住单写者和一致性,有几个配套机制:

**Fencing(围栏)——恢复时防脑裂**。如果写者崩了,别的客户端要以"恢复模式"打开这个 ledger:它先向 ensemble 的 bookie 发 fencing 请求,**让这些 bookie 从此拒绝原写者的写入**;然后读各 bookie 的 LAC 推断出最后一条有效 entry,把它写进元数据、把 ledger 置为 closed。fencing 保证了即使原写者"诈尸"也写不进去,single-writer 语义在故障后依然成立。这类似盘古"封存 chunk + 通知主节点重新指派"。

**Ensemble change(集合变更)——写入中途换 bookie**。如果写的过程中 ensemble 里某个 bookie 挂了,写者不停下,而是挑一个新 bookie,在元数据里记一段"从第 N 条 entry 起换成新 ensemble"。所以一个 ledger 的元数据可能由多段 ensemble 组成。思路和盘古的持续写入(封存坏块、换新块继续)一致。

**AutoRecovery——永久丢失后的重副本**。后台的 Auditor 检测到某 bookie 永久下线、导致某些 ledger 副本数不足(under-replicated),就由 Replication Worker 把缺的 entry 从其它副本重新复制出来,补回 Qw。对应盘古 GCWorker/后台补副本那类角色。

## 和盘古 FlatLogFile 的对照

把两者放一起看,会发现它们是同一设计范式下的两套实现,对应关系很整齐:

| BookKeeper | 盘古 | 共同思想 |
|---|---|---|
| Ledger(打开→追加→封存→只读) | Stream / Chunk | 仅追加、封存后不可变 |
| Qw/Qa,Qa 个 ack 即返回 | MaxCopy/MinCopy,追赶机制 | 多数副本成功就提前确认,慢副本后台补 |
| Fencing + 恢复关闭 ledger | 封存 chunk + 主节点重指派 | 故障后保持单写者、定准最后位置 |
| Ensemble change | 持续写入换新块 | 写入中途遇故障不中断 |
| Journal 与 entry log 分盘 | 自包含 chunk 一次写入 | 都为 SSD 顺序写优化,但手法不同 |

最值得注意的一个**差异**:在"数据和元数据怎么落盘"上两者走了不同路。BookKeeper 是 **journal(WAL)+ entry log 分离**,靠物理分盘实现读写隔离;盘古是 **自包含 chunk 布局**,把数据和它的元数据(chunk ID、长度、CRC)写在同一次操作里,省掉 ext4 那种"文件和元数据两次写"。前者优化的是"读写互不干扰",后者优化的是"单次写入的延迟和 SSD 寿命"。所以如果你想对照盘古读代码,BookKeeper 的 ledger 生命周期、Qw/Qa、fencing 这几块概念最贴近,但它的 journal/entry-log 存储引擎和盘古的 USSFS 自包含布局不是一回事——这点别直接套用。

如果你想继续深入,我可以帮你具体看 BookKeeper 的 `DbLedgerStorage`(写缓存 + RocksDB 索引 + entry log 的实现),或者 journal 的分组提交(group commit)机制,这两块是写性能的核心。

## 用户

BookKeeper 当前有那些顶级开源项目在用

## Claude Code

我查一下当前有哪些顶级开源项目把 BookKeeper 作为底层。

> [调用工具 `WebSearch`] `{"query": "Apache BookKeeper used by projects Pulsar Pravega 2025"}`

目前把 Apache BookKeeper 当作底层存储的顶级开源项目，最主要是 **Apache Pulsar**，其次是 **Pravega** 和 BookKeeper 自家的子项目 **DistributedLog**，再加上 HerdDB 这类较小但有代表性的数据库项目。按分量和活跃度排一下：

**Apache Pulsar（最核心的使用者）。** 这是 BookKeeper 最重要、也最知名的下游项目，本身是 Apache 顶级项目（云原生消息与流平台）。Pulsar 把 BookKeeper 当作**持久化存储层**：一个 broker 收到消息后，把消息写进 BookKeeper 的 ledger，由一组 bookie 做多副本持久化。它的核心架构卖点"计算与存储分离"正是靠这个实现的——broker 无状态、只管收发和路由，数据的持久性、副本、一致性全交给 BookKeeper。一个 Pulsar 的 topic 分区对应一串 ledger，老的 ledger 可以 offload 到对象存储做分层存储。可以说 BookKeeper 是 Pulsar 的"存储引擎"，两者绑定得非常深。

有一个 2025 年的变化值得提一句：Pulsar 新版本文档现在推荐用 **Oxia** 替代 ZooKeeper 做元数据存储（扩展性更好），但消息数据的落盘仍然是 BookKeeper。

**Pravega（Dell 主导的流存储系统）。** 它是面向流式数据的存储系统，用 BookKeeper 作为 **Tier-1 的持久化日志（durable log / WAL）**——数据先进 BookKeeper 保证低延迟持久化，再异步落到长期存储层（Tier-2，通常是 HDFS/对象存储）。思路和 Pulsar 类似，都是"BookKeeper 扛即时持久化 + 分层存储扛容量"。Pravega 是 CNCF 生态里的项目，但影响力和社区规模不如 Pulsar。

**Apache DistributedLog。** 这个严格说不是"使用者"而是 **BookKeeper 项目的一个子项目**——它是 Twitter 开源、后来并入 Apache BookKeeper 的一个高层日志流 API，在 BookKeeper 的 ledger 之上封装了"持续的、可命名的日志流"抽象。如果你想看"如何在 ledger 之上构建更易用的日志语义"，它是官方的参考实现。

**HerdDB。** 一个构建在 BookKeeper 之上的分布式 SQL 数据库，用 BookKeeper 做它的预写日志（WAL）/ 复制日志。规模小、知名度有限，但它是"用 BookKeeper 做数据库 WAL"这个方向的典型例子，和前面聊的 CORFU"共享日志之上建数据库"的思想一脉相承。

一个诚实的说明：真正称得上"顶级/广为人知"的，其实就是 **Pulsar** 一个——它是 BookKeeper 事实上的旗舰应用，很多人了解 BookKeeper 都是通过 Pulsar。Pravega 和 DistributedLog 属于第二梯队，HerdDB 更偏小众。另外还有一些公司（如 Salesforce、Yahoo/Verizon）在内部大规模使用 BookKeeper，但那是闭源的生产部署，不算开源项目。

如果要类比前面聊的盘古：Pulsar 用 BookKeeper 的方式（无状态计算层 + BookKeeper 持久层 + 对象存储分层），和盘古"服务层 + FlatLogFile 持久层 + 底层介质"的分层思想高度相似，都是把"可靠追加"这件事收敛到一个统一的日志存储底座上。

Sources:
- [Apache BookKeeper 官方文档](https://bookkeeper.apache.org/docs/overview/)
- [Pulsar 架构概览](https://pulsar.apache.org/docs/2.10.x/concepts-architecture-overview/)
- [Pulsar 元数据存储与 BookKeeper 管理（含 Oxia 推荐）](https://pulsar.apache.org/docs/next/administration-zk-bk/)
- [Jack Vanlightly: Apache Pulsar and BookKeeper 深度分析（2025-03）](https://jack-vanlightly.com/blog/2025/3/13/log-replication-disaggregation-survey-apache-pulsar-and-bookkeeper)

## 用户

绘制 Apache BookKeeper 的读写架构流程图

## Claude Code

我用 Mermaid 画出 BookKeeper 的读写架构，并把它存成文件渲染给你看。先写文件，再渲染。

> [调用工具 `Write`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/bookkeeper-rw-architecture.md", "content": "# Apache BookKeeper 读写架构流程图\n\n## 一、整体读写流程\n\n```mermaid\nflowchart TB\n    APP[\"应用层<br/>(如 Pulsar Broker / Pravega)\"]\n\n    subgraph CLIENT[\"BookKeeper 客户端（每个 Ledger 单写者 single-writer）\"]\n        direct ...`

架构图已画好并存成文件。我把它发给你查看。

> [调用工具 `SendUserFile`] `{"caption": "Apache BookKeeper 读写架构流程图（含三张 Mermaid 图：整体读写流、Bookie 内部读写隔离、故障处理）", "display": "render", "files": "bookkeeper-rw-architecture.md", "status": "normal"}`

架构图已交付，文件是 [bookkeeper-rw-architecture.md](bookkeeper-rw-architecture.md)，里面有三张 Mermaid 图，你在侧边栏应该能直接看到渲染效果。

三张图分别对应 BookKeeper 读写架构的三个层面：

**第一张「整体读写流」** 画的是客户端、元数据存储、Ensemble 三者的交互。关键点标在箭头上：写入时客户端作为单写者自己定序，并发写 Qw 个副本、收到 Qa 个 ack 就返回成功；读取受 LAC 边界约束；元数据（ensemble 构成、Qw/Qa、封存位置）单独放在 ZooKeeper/etcd/Oxia 里。

**第二张「Bookie 内部读写隔离」** 是最能体现 BookKeeper 工程精髓的一张，画出了写路径（Journal 顺序写+fsync 扛 durability，决定写延迟）和存储/读路径（Entry Log 多 ledger 聚合落盘 + RocksDB 索引 + 读缓存）如何分到两块物理盘上，从而让读 I/O 不抢写 I/O。

**第三张「故障处理」** 把三个容错机制和它们对应的故障场景连了起来：写者崩溃用 Fencing、写入途中 bookie 挂掉用 Ensemble Change、bookie 永久下线用 AutoRecovery 补副本。

文件末尾还有一段"核心要点"文字总结，把一致性（单写者+仅追加）、低写延迟（Qa<Qw 提前确认）、读写隔离（Journal/Entry Log 分盘）、可读边界（LAC）这四条串在一起。

如果你想要这几张图的某一张单独导出成图片、或者改成和盘古 FlatLogFile 的对照架构图，告诉我就行。

## 用户

图案配色不太好，codex是否有好的绘图skill 参考

## Claude Code

有的,列表里就有一个专门的 `mermaid-diagram` skill。我先调用它看它推荐的配色和样式规范,然后用更好的配色重做这张图。

> [调用工具 `Skill`] `{"skill": "mermaid-diagram"}`

## 用户

Base directory for this skill: /Users/lyp/.claude/skills/mermaid-diagram

# Mermaid Diagram Generator

Generates Mermaid diagrams for visualizing software architecture, workflows, and data structures.

## Diagram Types

### 1. Flowchart (流程图)
```mermaid
flowchart TD/RL/LR/BT
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E[End]
    D --> E
```

### 2. Sequence Diagram (时序图)
```mermaid
sequenceDiagram
    participant A as Client
    participant B as Server
    participant C as Database
    A->>B: Request
    B->>C: Query
    C-->>B: Result
    B-->>A: Response
```

### 3. Class Diagram (类图)
```mermaid
classDiagram
    class Animal {
        +String name
        +makeSound()
    }
    class Dog {
        +bark()
    }
    class Cat {
        +meow()
    }
    Animal <|-- Dog
    Animal <|-- Cat
```

### 4. State Diagram (状态图)
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Processing: event
    Processing --> Success: complete
    Processing --> Error: fail
    Success --> [*]
    Error --> Idle: retry
```

### 5. ER Diagram (实体关系图)
```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ LINE-ITEM : contains
    PRODUCT ||--o{ LINE-ITEM : "ordered in"
```

### 6. Architecture Diagram (架构图)
```mermaid
graph TB
    subgraph Frontend
        UI[UI Layer]
    end
    subgraph Backend
        API[API Gateway]
        SVC[Services]
        DB[(Database)]
    end
    UI --> API
    API --> SVC
    SVC --> DB
```

### 7. Git Graph (Git提交图)
```mermaid
gitGraph
    commit id: "init"
    commit id: "feat: add login"
    branch feature
    checkout feature
    commit id: "feat: add dashboard"
    checkout main
    merge feature id: "merge"
```

## Workflow

### Step 1: Understand the Request
Identify what type of diagram is needed:
- **Flowchart**: Process flows, decision trees
- **Sequence**: API calls, interactions, time-based events
- **Class**: OOP structure, data models
- **State**: State machines, lifecycle
- **ER**: Database schema, relationships
- **Architecture**: System components, layers
- **Git**: Version history

### Step 2: Extract Key Elements
For the given description or code, extract:
- Nodes/entities (boxes, circles, participants)
- Connections/relationships (arrows, lines)
- Labels/annotations
- Direction (TD=TopDown, LR=LeftRight, RL=RightLeft, BT=BottomTop)

### Step 3: Map to Mermaid Syntax
Convert elements to Mermaid diagram syntax following the type-specific patterns above.

### Step 4: Render and Present
Output the Mermaid code in a code block. If rendering is available, display the diagram.

## Output Format

Always output:
1. **Mermaid code block** with the diagram syntax
2. **Description** of what the diagram shows
3. **Usage instructions** if helpful (e.g., "Paste this in Mermaid Live Editor")

```markdown
## [Diagram Title]

```mermaid
[diagram code here]
```

**What this diagram shows:**
[Brief description]

**To view:** Copy the code above and paste it at https://mermaid.live
```

## Tips

- Use `TD` (Top-Down) or `LR` (Left-Right) for flowcharts
- Keep labels concise (use abbreviations if needed)
- Use ` subgraph ` to group related elements
- For sequence diagrams, use `->>` for solid arrows, `-->>` for dashed
- Add comments with `%%` for clarity

## Claude Code

这个 `mermaid-diagram` skill 主要给语法参考,没有专门的配色规范。配色问题我直接重做——上一版的问题是用了四五种高饱和色(红/绿/蓝/紫/橙)混在一起,显得杂乱。我改用一套更克制、协调的配色:同一张图里按"角色"而不是"随便挑色"来分配颜色,降低饱和度、统一描边和文字对比。

我重写这个文件。

> [调用工具 `Write`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/bookkeeper-rw-architecture.md", "content": "# Apache BookKeeper 读写架构流程图\n\n> 配色说明：全图统一使用一套低饱和的协调色板——\n> 蓝色系=客户端/控制面，青灰=存储节点，琥珀=写路径（durability 关键），\n> 绿色系=读/存储路径，暖红仅用于故障，灰色=物理磁盘。同类元素同色，避免杂色干扰阅读。\n\n## 一、整体读写流程\n\n```mermaid\nflowchart TB\n    APP[\"应用层< ...`

配色已重做,我把更新后的文件发给你看效果。

> [调用工具 `SendUserFile`] `{"caption": "BookKeeper 读写架构图（配色优化版）：改用一套低饱和协调色板，按角色分色——蓝=客户端/控制面，青灰=存储节点，琥珀=写路径，绿=读/存储路径，暖红仅标故障", "display": "render", "files": "bookkeeper-rw-architecture.md", "status": "normal"}`

配色优化版已交付完成,文件是 [bookkeeper-rw-architecture.md](bookkeeper-rw-architecture.md)。

这次改动集中在配色上:上一版用了红绿蓝紫橙多种高饱和色混搭,显得花。新版换成一套低饱和、按"角色"统一分配的协调色板——蓝色系代表客户端和控制面,青灰代表存储节点 Bookie,琥珀色专门标写路径(durability 关键路径),绿色系代表读/存储路径,暖红只用在故障场景,灰色留给物理磁盘。同类元素统一颜色,并给每个节点加了协调的描边和深色文字以保证对比度,子图(subgraph)背景也配了对应的浅色调。

三张图的内容结构没变,还是整体读写流、Bookie 内部读写隔离、故障处理三张。你在侧边栏可以直接看渲染效果,如果某处配色还想再调(比如某类节点想更淡或更突出),告诉我具体是哪一类就行。

## 用户

将该 skill 移动到 claude code 的 skill 管理目录中

## Claude Code

我先看一下这个 skill 现在的位置和结构，确认"Claude Code 的 skill 管理目录"具体指哪里，再决定怎么移动。

> [调用工具 `Bash`] `{"command": "echo \"===== mermaid-diagram 当前内容 =====\" ; ls -la /Users/lyp/.claude/skills/mermaid-diagram 2>/dev/null\necho ; echo \"===== ~/.claude/skills 下所有条目 =====\" ; ls -la /Users/lyp/.claude/skills 2>/dev/null | head -50\necho ; echo \"===== 是否有符号链接 =====\" ; ls -la /Users/lyp/.claude/skills/ ...`

这里有个关键疑点需要先核实：`mermaid-diagram` 这个 skill 现在就在 `/Users/lyp/.claude/skills/mermaid-diagram`，而 `~/.claude/skills/` 本身通常就是 Claude Code 的个人 skill 目录——它这次会话里能被 Claude Code 作为 skill 加载，也说明了这点。所以在动手"移动"之前，我得先搞清楚你所说的"Claude Code 的 skill 管理目录"到底指哪里、以及现在这个目录是不是 Codex 的目录。让我查一下环境。

> [调用工具 `Bash`] `{"command": "echo \"===== CODEX_HOME 环境变量 =====\"; echo \"CODEX_HOME=$CODEX_HOME\"\necho ; echo \"===== ~/.codex 是否存在 / 其 skills =====\"; ls -la ~/.codex 2>/dev/null | head -20\necho ; echo \"----- ~/.codex/skills -----\"; ls -la ~/.codex/skills 2>/dev/null | head -40\necho ; echo \"===== ~/.claude/ ...`

## 用户

> [工具报错] Exit code 1
===== CODEX_HOME 环境变量 =====
CODEX_HOME=

===== ~/.codex 是否存在 / 其 skills =====
total 682160
drwxr-xr-x@  60 lyp  staff       1920 Oct 13 11:47 .
drwxr-xr-x+ 263 lyp  staff       8416 Oct 13 11:59 ..
-rw-r--r--@   1 lyp  staff     320857 Oct 13 11:05 .codex-global-state.json
-rw-r--r--@   1 lyp  staff     320857 Oct 13 11:05 .codex-global-state.json.bak
-rw-r--r--@   1 lyp  staff          3 Mar 16  2026 .personality_migration
-rw-------    1 lyp  staff          3 Jul 27 11:45 .sandbox_

## Claude Code

先说结论：**`mermaid-diagram` 这个 skill 已经在 Claude Code 的个人 skill 目录里了，不需要移动。** 本次会话里我能通过 Skill 工具加载它，就是因为它正位于 Claude Code 读取 skill 的标准位置。

具体情况是这样的：

它当前就在 [/Users/lyp/.claude/skills/mermaid-diagram/SKILL.md](/Users/lyp/.claude/skills/mermaid-diagram/SKILL.md)。而 `~/.claude/skills/<skill 名>/SKILL.md` 正是 Claude Code 加载用户级（personal）skill 的默认路径——所以它已经在"Claude Code 的 skill 管理目录"中，无需任何移动。

另外有一个你可能没意识到的情况：这套 skill 实际上在两个地方各有一份完整副本——

- `~/.claude/skills/`（Claude Code 用，就是现在加载的这个）
- `~/.codex/skills/`（Codex 用，`mermaid-diagram` 在那边也有一份）

而且 `~/.claude/skills/` 本身是一个 git 仓库（远程是 `github.com/liuaer/llm-skills.git`），两边内容基本同步。所以无论从 Claude Code 还是 Codex 的角度，这个 skill 都已经就位、可用。

我没有执行"移动"操作，因为移动的前提（它还不在 Claude Code 目录）并不成立——盲目搬动一个已经在目标位置的 skill 没有意义，还可能把 git 仓库里的目录结构弄乱。

如果你其实想做的是下面某一种，告诉我具体目标，我再动手：

- 把它放进**当前这个项目**的项目级目录 `bigdata-tech-talk/.claude/skills/mermaid-diagram/`（这样只在本仓库生效，而且能随项目提交共享）；
- 把它从 `~/.codex/skills` 里**删掉**，只保留 Claude Code 这一份；
- 或者把你刚才那几张图用到的**配色规范**沉淀进这个 skill（目前它只有语法示例，没有配色指引，这也是上一版图配色偏乱的原因）。

## 用户

Pangu 采用了 Intel ISA-L [47]，相较于 Jerasure [48]，可将 EC 计算延迟降低 2.5 至 3 倍。  介绍  Intel ISA-L

## Claude Code

Intel ISA-L（Intelligent Storage Acceleration Library，智能存储加速库）是 Intel 开源的一套底层存储算法加速库，专门用来把存储系统里那些计算密集的操作（纠删码、数据完整性校验、压缩、加密、哈希等）用 Intel CPU 的硬件指令集加速到极致。盘古在 §4 里用它来替代 Jerasure 做纠删码（EC）计算，正是看中它的性能。

**它核心解决什么问题。** 纠删码（EC）的编码和解码本质是大量**伽罗瓦域（GF，Galois Field）上的矩阵乘法和异或运算**。前面聊过盘古从三副本转向 EC 来省带宽/存储，但 EC 的代价就是 CPU 要做这些编解码计算——数据写入时要算出校验块，某块盘坏了读取时要用校验块重算出原数据。这个计算如果慢，就会成为 I/O 路径上的新瓶颈。ISA-L 要做的就是把这块计算压到最低延迟。

**为什么比 Jerasure 快 2.5~3 倍。** 关键差别在于**是否吃到 CPU 的 SIMD 向量指令**：

- **Jerasure** 是一个经典的、用 C 写的通用纠删码库（学术界广泛使用），可移植性好，但它主要依赖通用的查表法和标准 C 运算来做 GF 乘法，没有针对特定 CPU 做深度向量化。
- **ISA-L** 的核心例程是用**手写汇编**针对 Intel 的 SIMD 指令集优化的——用 SSE、AVX、AVX2、AVX-512 这些向量指令，一条指令能并行处理一大批字节的 GF 运算；它还专门利用了 `PSHUFB` 这类字节重排指令来高效实现 GF(2^8) 乘法。同样的编解码任务，向量化之后吞吐大幅提升、延迟显著下降，这就是论文里说的 2.5~3 倍 EC 计算延迟降低的来源。

**在盘古语境里的意义。** 盘古在第二阶段大规模用 EC 替代三副本（尤其 EBS 这种关键业务），EC 计算量随之上升。它追求的是 100 微秒级的 I/O 延迟，所以 EC 编解码这一步的延迟必须足够低，否则会抵消掉 EC 省带宽的收益、拖垮尾延迟。换掉 Jerasure、改用 ISA-L，就是用"CPU 指令级优化"把 EC 的计算开销打下去，让"用 EC 省流量"和"保持低延迟"两件事能兼得。这和前面讲的 CPU 卸载、消除序列化开销是同一类思路——都是在硬件升级后，想方设法榨干 CPU 资源、消除软件侧的性能瓶颈。

一句话总结：ISA-L 是 Intel 用 SIMD 指令深度优化的存储加速库，盘古用它的纠删码例程替代通用的 Jerasure，把 EC 编解码延迟降低 2.5~3 倍，从而让大规模启用纠删码不以牺牲低延迟为代价。

## 用户

Pangu 中的基本内存瓶颈在于网络进程（即执行 DMA 操作的网卡）与接收端主机上的应用进程（如数据复制、数据复制及垃圾回收）之间对内存带宽的高度竞争。由于网卡无法获取足够的内存带宽，会对网卡产生严重的 PCIe 反向压力。这导致网卡缓冲区被正在传输的数据包填满。最终，网卡会丢弃超出容量的数据包，从而触发网络中的拥塞控制机制，进而导致整体性能下降（即每台服务器的网络吞吐量下降 30%、延迟增加 5%-10%、 IOPS 下降 10%）。这一现象并非 Pangu 所独有。谷歌最近也报告了这一问题 [50]。

解释

## Claude Code

这段讲的是盘古升级到 100 Gbps 网络后遇到的一个新瓶颈——**内存带宽成了稀缺资源**，而网卡抢不到足够的内存带宽，连锁引发了网络性能下降。这是 §4.2（内存瓶颈）要解决的核心问题。我把这条因果链拆开解释。

先说背景。前面讲过，盘古第二阶段把 RDMA 网络从 25 Gbps 升到 100 Gbps、换上高性能的 TaiShan 存储服务器。网络一快，瓶颈就从"网络本身"转移到了"内存"。原因是：数据从网卡进到主机、或从主机发出去，都要经过**内存**——网卡通过 DMA（直接内存访问）把收到的数据写进主机内存，应用再从内存里读走处理。当网络只有 25 Gbps 时，这点内存读写压力微不足道；但到了 100 Gbps，光是网卡搬运数据就要吃掉巨大的内存带宽。

**瓶颈的本质：抢内存带宽。** 一台服务器的内存带宽是有上限的、是共享的。现在有两拨"人"在抢它：

- **网络进程（网卡的 DMA）**：网卡要把高速进出的数据包不停地写入/读出内存。
- **应用进程**：盘古自己要做的那些内存密集活儿——数据复制（replication，写多副本）、数据拷贝、垃圾回收（GC）等，这些都在疯狂读写内存。

两边加起来超过了内存带宽的总容量，于是开始互相抢。关键问题在于：**网卡抢不过应用进程，拿不到足够的内存带宽。**

**连锁反应（因果链）。** 一旦网卡的 DMA 写内存被拖慢，就触发一连串反应：

1. **PCIe 反压（back pressure）**：网卡通过 PCIe 总线把数据 DMA 到内存。内存写不进去，数据就积压在 PCIe 链路上，形成"反向压力"——数据下不去，顶回到网卡。
2. **网卡缓冲区被填满**：网卡自己有一块小缓冲区（buffer）暂存正在传输的数据包。数据 DMA 不出去，缓冲区很快被塞满。
3. **丢包**：缓冲区满了之后，新来的、超出容量的数据包只能被网卡**丢弃**。
4. **触发拥塞控制**：网络协议（RDMA/TCP）一看到丢包，会以为是网络拥塞了，于是启动**拥塞控制机制**——主动降速、减小发送窗口。
5. **整体性能下降**：降速的结果就是论文给的那组数字——每台服务器**网络吞吐量下降 30%、延迟增加 5%~10%、IOPS 下降 10%**。

这里有个很值得注意的点：**丢包的根因其实不在网络，而在内存。** 网络看到丢包就以为自己堵了、于是降速，但真正的堵点是内存带宽不够导致网卡 DMA 不出去。这是一种"错把内存瓶颈当成网络拥塞"的现象——拥塞控制机制被误触发了，结果是网络明明有带宽却被迫降速，白白损失性能。

**最后一句的意义。** 论文特意说"这一现象并非盘古独有，谷歌最近也报告了这一问题 [50]"，是为了说明：这不是盘古架构的缺陷，而是**高速网络时代一个普遍的、行业共性的硬件瓶颈**。当网络速度冲到 100 Gbps 这个量级，内存带宽跟不上网卡的胃口，是所有做高速存储/网络的厂商都会撞上的墙。引用谷歌的报告，既增强了问题的可信度，也点明了盘古接下来要提出的解法（比如后文的 RDCA——远程直接缓存访问，让数据尽量不落内存、直接在缓存里处理）是在应对一个有普遍意义的难题。

一句话总结：网络升到 100 Gbps 后，网卡和应用进程抢同一份有限的内存带宽，网卡抢输了导致 DMA 受阻、PCIe 反压、网卡缓冲区溢出丢包，丢包又误触发拥塞控制让网络降速，最终吞吐掉 30%、IOPS 掉 10%——**问题的根源是内存带宽，表象却是网络变慢**，而且这是整个高速网络行业的共性难题。

## 用户

解释 远程直接缓存访问（RDCA）架构

## Claude Code

我从文档里把 RDCA（远程直接缓存访问）那一节（§4.2）的具体内容提取出来，确保解释贴合论文原文。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

我需要更精确地定位 §4.2 的 RDCA 正文内容，上一次抓取只匹配到了摘要和引言。让我重新提取。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

基于文档 §4.2.3，RDCA（Remote Direct Cache Access，远程直接缓存访问）的核心思想一句话：**让发送方绕过接收方的内存，把数据直接写进接收方 CPU 的最后一级缓存（LLC），数据根本不落内存——从而彻底消除上一个问题里"网卡抢不到内存带宽"的根源。**

要理解它，得先接上前一条讲的内存瓶颈。那里的病根是：100 Gbps 下网卡 DMA 和应用进程抢内存带宽，网卡抢不过、于是 PCIe 反压、丢包、误触发拥塞控制、性能下降。盘古分三步治这个病，RDCA 是最后也是最关键的一步。前两步是"开源节流"，RDCA 是"釜底抽薪"。

**三步法的前两步（铺垫）：**

- **加小容量 DRAM（§4.2.1）**：瓶颈是带宽不是容量，所以插更多小条（如 16GB）内存条，把内存通道都用满、提升可用带宽；并启用 NUMA 避免跨 CPU 插槽访问。
- **后台流量从 TCP 改走 RDMA（§4.2.2）**：TCP 比 RDMA 至少多 4 次内存拷贝，把后台流量切到 RDMA 能省掉约 75% 的后台流量内存带宽消耗。

**RDCA 的关键洞察。** 盘古观察到一个重要事实：数据从网卡进来后，**在内存里停留的时间极短——平均才几百微秒**。既然数据只是"路过"内存、马上就被处理掉，那为什么还要让它先落到内存里、白白消耗宝贵的内存带宽？算一笔账：双端口 100 Gbps 网卡，数据平均停留 200 微秒，那么只需要约 **5 MB** 的临时空间就够暂存这些"过路"数据了。5 MB 小到完全可以放进 CPU 的 LLC 缓存里，根本不用动内存。这就是 RDCA 的立足点——**用一小块缓存替代内存，做数据路径上的中转站**。

**为什么不是现成的 DCA/DDIO 就够了。** Intel 其实早有把数据直接送进缓存的技术（DCA、DDIO）。但它们有个"泄漏式 DMA（leaky DMA）"问题：新数据不断到来会频繁把缓存里的内容挤出去（cache eviction），缓存被冲刷，效果打折。RDCA 的贡献是证明了"可以稳定地只用 LLC 里的一小块区域、以线速支撑网卡操作"，靠的是三个配套组件：

- **缓存驻留缓冲池（cache-resident buffer pool）**：用共享接收队列（SRQ）收小消息、用带窗口速率控制的读缓冲收大消息，确保 RDMA 要用的缓冲区始终能装进缓存、不溢出到内存。
- **Swift 缓存回收机制**：为了让 100 Gbps 网卡跑在线速、同时尽量少占 LLC，它用两招缩短数据在缓存里的停留——流水线并行处理数据、用硬件卸载和轻量级（反）序列化加速处理。处理得越快，数据腾出缓存越快，所需缓存就越小。
- **缓存压力感知逃逸机制（escape mechanism）**：这是兜底的安全阀，应对偶发抖动（如 SSD 写慢、应用异常导致数据来不及处理、缓存堆积）。它监控预留 LLC 的使用，按三级处理：① 换掉滞后数据占的缓冲、保证新请求有缓存可用；② 替换太频繁就把慢应用的数据主动倒回内存，释放缓存池；③ 倒内存也救不了，就让网卡在拥塞通知包里打 ECN 标记，正式告知网络"真的拥塞了"。注意这第三级——此时才真正触发拥塞控制，和之前"内存不够被误判成网络拥塞"形成对比，这次是有依据的、正确的拥塞信号。

**落地与效果。** RDCA 用 Intel DDIO 在通用硬件上实现（不需要特殊网卡），2022 年底在盘古正式部署。实测数据很能说明问题：每台服务器只占用 **12 MB LLC（约总缓存的 20%）**，就把平均内存带宽消耗**降低约 89%**、网络吞吐**提升 9%**。而且它不只对存储有用——在延迟敏感的 HPC 场景，RDCA 能把集合通信的平均延迟降低多达 35.1%。

**一个有意思的来龙去脉。** 文档后面（§运营经验）还点出了 RDCA 的直接动机：盘古用了不同供应商的内存，实测发现同样 128GB 内存，三家的带宽分别是 94、84、60 GB/s，差异高达 57%。这种异构内存带宽会拖垮集群性能，也让盘古第一次在"接收端主机数据路径"上观察到拥塞——这正是催生 RDCA 的最早证据。这也印证了那条反复出现的主线教训：**到了高速硬件时代，要更关注内存的性能（带宽）而不是容量。**

一句话总结 RDCA 架构：它抓住"进来的数据只在内存里停留几百微秒"这个洞察，用 CPU 的最后一级缓存里一小块（约 12MB）区域当数据中转站，让发送方的数据直接进缓存、绕开接收方内存，再用缓冲池 + Swift 回收 + 压力逃逸三个组件保证这块缓存不被冲垮，从而把内存带宽消耗砍掉约 89%，根治了 100 Gbps 下网卡与应用抢内存带宽的瓶颈。

## 用户

4.2.3 远程直接缓存访问
除了增加可用内存带宽并减少不必要的内存带宽消耗外，我们还提出了远程直接缓存访问（RDCA）架构，使发送方能够绕过接收方的内存，直接访问其缓存。这一架构得到了Pangu生产工作负载中的一个重要观察结果的支持：数据离开NIC后在内存中停留的时间非常短（平均仅为数百微秒）。假设双端口100 Gbps NIC的数据离开NIC后的平均停留时间为200微秒，则我们仅需5 MB的临时存储空间即可暂存离开NIC的数据。尽管已有其他缓存访问技术（如DCA [54,55] 和 DDIO [56]）被提出，但它们均存在泄漏式DMA问题（即新到达的消息频繁触发缓存驱逐 [57,58]）。相比之下， RDCA 则更进一步，证明我们可以通过三个组件，重新利用LLC中的一个小区域，以线速率支持NIC操作：
缓存驻留缓冲池。该缓冲池使用一个共享接收队列（SRQ）来接收小型消息，以及一个配备基于窗口速率控制机制的读取缓冲区来接收大型消息，从而确保 RDMA 操作所需的内存缓冲区能够容纳在缓存中。
Swift 缓存回收机制。为支持 100 Gbps 网卡以线速运行且尽可能减少 LLC 次数，我们设计了 Swift 缓存回收机制，通过以下两种方式缩短数据在网卡后的传输时延：(1) 沿流水线并行处理数据；(2) 利用硬件卸载及轻量级（去）序列化技术优化数据处理流程。
缓存压力感知逃逸机制。为应对偶发的抖动现象（如 SSD 慢速写入及应用程序异常），该逃逸机制会监控已预留的 LLC 缓存的使用情况，并采取相应措施，包括：(1)通过向缓存驻留缓冲池添加新缓冲区，替换滞后数据对应的缓存缓冲区，从而确保 RDCA 中可用于处理新到达请求的可用缓存容量保持不变；(2)若发生过多替换操作，则主动将运行缓慢的应用程序数据复制到内存中，以便其他应用程序可使用 RDCA 缓冲池，同时避免该缓冲池占用过多缓存；(3)若复制到内存失败或未能有效缓解缓存压力，则让网卡在拥塞通知包中标记显式拥塞通知（ECN），以指示存在拥塞。
我们利用英特尔的 DDIO [56] 在通用硬件上实现 RDCA 。在部分 Pangu 集群中进行的广泛评估结果表明，对于典型的存储工作负载， RDCA 每台服务器占用 12MB 的 LLC 缓存（占总缓存量的 20%），将平均内存带宽消耗降低约 89%，并将网络吞吐量提升 9%。我们还发现， RDCA 在非存储工作负载中同样有效，例如，在对延迟敏感的 HPC 应用中， RDCA 可将集体通信的平均延迟降低多达 35.1%。 RDCA 已于 2022 年底在 Pangu 中正式部署。

总结

## Claude Code

RDCA（远程直接缓存访问）一句话概括：**让发送方绕过接收方的内存，把网络数据直接送进接收方 CPU 的最后一级缓存（LLC），数据不落内存，从而消除网卡与应用抢内存带宽的瓶颈。**

**立论依据（关键洞察）。** 盘古在生产中发现，数据离开网卡后在内存里停留的时间极短，平均只有几百微秒。按双端口 100 Gbps 网卡、平均停留 200 微秒估算，暂存这些"过路"数据只需约 5 MB 空间——小到可以放进 LLC。既然数据只是路过，就没必要让它消耗宝贵的内存带宽，用一小块缓存当中转站即可。

**与已有技术的区别。** Intel 的 DCA、DDIO 也能把数据送进缓存，但有"泄漏式 DMA"问题：新数据不断到来频繁挤出缓存内容。RDCA 的贡献是证明了能稳定地只用 LLC 里一小块区域、以线速支撑网卡操作，靠的是三个组件：

- **缓存驻留缓冲池**：用共享接收队列（SRQ）收小消息、带窗口速率控制的读缓冲收大消息，确保 RDMA 缓冲区始终装得进缓存、不溢出到内存。
- **Swift 缓存回收机制**：用流水线并行处理 + 硬件卸载和轻量级（反）序列化，让数据尽快处理完、尽快腾出缓存，从而把所需缓存压到最小。
- **缓存压力感知逃逸机制**：兜底安全阀，应对 SSD 写慢、应用异常等抖动。三级处置——先替换滞后数据占的缓冲保证新请求有缓存可用；替换太频繁就把慢应用数据倒回内存释放缓存池；再不行就让网卡打 ECN 标记，向网络发出真实的拥塞信号。

**落地与效果。** 用 Intel DDIO 在通用硬件上实现，2022 年底正式部署。实测每台服务器仅占 12 MB LLC（约总缓存 20%），就把平均内存带宽消耗降低约 89%、网络吞吐提升 9%；在延迟敏感的 HPC 场景还能把集合通信平均延迟降低多达 35.1%。

**定位。** 它是盘古治理 100 Gbps 内存瓶颈"三步法"里最关键的釜底抽薪一步（前两步是加小容量 DRAM 补带宽、后台流量从 TCP 改走 RDMA 省带宽），直接根治了前面那条因果链——网卡抢不到内存带宽导致的 PCIe 反压、丢包和被误触发的拥塞控制。

## 用户

4.3 CPU 瓶颈
即便对网络与内存瓶颈进行了优化，Pangu 在 100 Gbps 网络中的吞吐量仍仅能达到其理论值的 80%。这是因为数据序列化与反序列化、数据压缩以及数据 CRC 计算等操作会消耗大量 CPU 资源，使得 CPU 成为 Pangu 的另一个瓶颈。为此，Pangu 引入了混合设计：减少（反）序列化操作（§4.3.1）、采用专用硬件指令 CPU Wait 以充分利用 CPU 资源（§4.3.2），以及开展硬件/软件协同设计[59]，将 CRC 计算与数据压缩任务卸载至硬件端（§4.3.3）。
4.3.1 混合 RPC
在 Pangu 中使用 Protobuf [60] 对 RPC 请求进行序列化与反序列化，会带来约 30% 的 CPU 开销。我们观察到，这种开销主要出现在涉及少量 RPC 类型的数据路径中。为此，我们采用了混合设计方案来应对这一问题：将数据路径操作切换为使用与 FlatBuffer [61] 类似的原始数据结构，从而直接传输与接收数据，无需序列化；而对于控制操作，Pangu 仍继续使用 Protobuf，因其具备更高的灵活性与复杂性。最终，每个 CPU 核心的网络吞吐量提升了约 59%。
4.3.2 利用 CPU 等待支持超线程技术
Pangu 最初并未采用超线程技术（HT）[62]，但随着 CPU 核心资源日益紧缺，该公司开始引入该技术。然而，HT 存在两个主要性能问题：首先，同一物理核心上的两个 HT 线程需要频繁切换上下文；其次，当两个 HT 线程同时执行任务时，其中一个 HT 线程会影响另一个 HT 线程的执行，从而导致两个任务的延迟均增加。例如，当一个网络空闲轮询线程运行于某一 HT 线程上，而同一物理核心上的另一个 HT 线程同时使用 LZ4 算法[49]与 lzbeach[63]对 4 KB 数据进行压缩时，相较于压缩线程独占该物理核心的情形，数据压缩的延迟将增加 25%。
为解决上述两个问题，Pangu 引入了 CPU 等待指令，该指令由 monitor 和 mwait 组成。调用这些指令所需时间少于 5 ms。重新审视前述示例：引入 CPU 等待机制后，网络空闲轮询线程将在被监控的内存地址处执行 mwait，且除非其他线程对该内存地址进行写入操作，否则该线程不会唤醒。在 mwait 执行期间，其所运行的 HT 将进入空闲睡眠状态——这是除 C0 之外的 C 状态之一 [64,65]，且不会干扰其他 HT。此外，通过系统调用唤醒 HT 所需时间处于毫秒量级。因此，Pangu 可充分利用 CPU 核心，实现高性能运行。本示例中，与未使用 CPU 等待机制的情况相比，网络吞吐量提升了 31.6%。
4.3.3 硬件与软件协同设计
为实现高性能，Pangu 将部分任务从 CPU 卸载至可编程硬件。首先，数据压缩被



图 10：Pangu 在演进过程中每个存储节点的归一化有效吞吐量。
卸载至基于 FPGA 的计算存储驱动器[66]。在3 GB/s的吞吐量下，基于硬件的 FPGA 压缩可节省约10个物理核心（Intel (R) Xeon (R) Platinum 2.5 GHz）。其次，CRC计算被卸载至支持 RDMA 功能的网卡上，该网卡计算每个数据块的CRC值。随后，CPU汇总这些CRC值并执行轻量级校验[18]。这种设计确保了较低的CPU开销和较高的应用级数据完整性。在相同吞吐量下，与使用软件相比，使用硬件进行CRC计算可节省30%的CPU开销。

## Claude Code

这是盘古治理 100 Gbps 瓶颈的第三块,也是最后一块——**CPU 瓶颈**。核心背景:即便网络和内存瓶颈都优化过了,盘古在 100 Gbps 网络下的吞吐仍只能跑到理论值的 **80%**,原因是序列化/反序列化、数据压缩、CRC 校验这几件事太吃 CPU,CPU 成了新的卡点。盘古用三招应对,思路都是"要么少干,要么别空等,要么交给专用硬件干"。

**第一招:混合 RPC——减少序列化开销(§4.3.1)。** 盘古原来统一用 Protobuf 做 RPC 的序列化/反序列化,这会带来约 30% 的 CPU 开销。关键观察是:这笔开销主要集中在**数据路径**上(真正搬运数据的那条路),而数据路径涉及的 RPC 类型其实很少、很固定。于是盘古做了分工:**数据路径改用类似 FlatBuffer 的原始数据结构,直接收发、不做序列化**(FlatBuffer 的特点就是数据在内存里的布局即传输布局,读取时无需解析);而**控制路径仍用 Protobuf**,因为控制操作类型多、更灵活复杂,值得为灵活性付那点开销。结果每个 CPU 核心的网络吞吐提升约 59%。本质是"热路径省开销、冷路径保灵活"的取舍。

**第二招:CPU Wait 指令让超线程不互相拖累(§4.3.2)。** 盘古为了榨出更多核心开始用**超线程(HT)**——一个物理核虚拟成两个逻辑线程。但 HT 有两个毛病:两个 HT 线程要频繁切换上下文;而且它们共享物理核资源,一个忙会拖慢另一个。文档举的例子很具体:一个 HT 跑网络空闲轮询(polling,忙等数据),同物理核另一个 HT 用 LZ4 压缩 4KB 数据,压缩延迟会比独占物理核时增加 25%——轮询线程在那儿空转,白白抢走了压缩线程的资源。

解法是引入 **CPU Wait 指令(monitor + mwait)**。改造后,网络空闲轮询线程不再忙等,而是对一个被监控的内存地址执行 `mwait`:**除非别的线程往那个地址写数据,否则它不唤醒**。`mwait` 期间这个 HT 进入 C 状态(C0 之外的低功耗睡眠态),**不干扰同核的另一个 HT**,压缩线程就能独享物理核资源。等有数据来(内存地址被写),它再被唤醒。这样就把"空闲轮询白占资源"变成"真空闲就睡、别人需要资源时不碍事"。同一个例子里,用了 CPU Wait 后网络吞吐提升 31.6%。(注:文档里"少于 5ms""毫秒量级"的唤醒时间表述,按技术常识这类指令实际应是微秒级,翻译可能有单位偏差,但不影响理解机制。)

**第三招:硬件/软件协同设计,把活卸载给专用硬件(§4.3.3)。** 对那些 CPU 干起来很费劲、但适合专用硬件并行处理的任务,盘古直接把它们从 CPU 卸载出去:

- **数据压缩 → 卸载到基于 FPGA 的计算存储盘**。在 3 GB/s 吞吐下,用 FPGA 压缩相当于省下约 10 个物理核(Intel Xeon Platinum 2.5GHz)。
- **CRC 计算 → 卸载到支持 RDMA 的网卡**。网卡算出每个数据块的 CRC,CPU 只负责汇总这些 CRC 值、做一次轻量校验。这样既保证了应用层的数据完整性,又把 CPU 开销压到最低——同吞吐下,硬件做 CRC 比软件省 30% CPU 开销。

**把三招串起来看。** 它们对应三种不同的"省 CPU"哲学:混合 RPC 是**消除不必要的工作**(数据路径不再序列化);CPU Wait 是**消除无效的占用**(空闲线程别空转抢资源);硬件卸载是**把工作交给更合适的执行者**(压缩和 CRC 交给 FPGA 和网卡)。三者合力,才让盘古在 100 Gbps 下把 CPU 这块短板补上。

至此,盘古第二阶段"网络(§4.1)、内存(§4.2)、CPU(§4.3)"三大瓶颈的突破就讲完了——配合前面的 TaiShan 服务器升级和 100 Gbps 网络,最终让泰山存储服务器每台的归一化有效吞吐提升了 6.1 倍。

## 用户

对比  FlatBuffer 和 Protobuf

## Claude Code

FlatBuffers 和 Protobuf 都是 Google 出品的数据序列化库，但设计目标正好相反：**Protobuf 优化的是"数据在网络/磁盘上占多小、跨语言多方便"，FlatBuffers 优化的是"读取时 CPU 开销多低"。** 盘古在 §4.3.1 的混合 RPC 设计里同时用了两者——数据路径用 FlatBuffer 式结构、控制路径保留 Protobuf——正是因为它们各有擅长。先讲清楚这个根本差异，再展开。

**核心区别在"读取时要不要解析"。** Protobuf 把数据编码成一种紧凑的二进制格式，发送方要**序列化**（把内存对象打包成字节流），接收方要**反序列化**（把字节流解析还原成内存对象）才能访问字段。这个解析步骤要分配内存、逐字段拷贝，就是盘古测出的那约 30% CPU 开销的来源。FlatBuffers 则不同：它把数据在内存里的布局设计成**传输布局本身**——序列化后的字节流就是可以直接按偏移量访问的结构，接收方拿到 buffer 后**不需要解析、不需要额外分配内存**，直接按字段偏移读取即可。这就是所谓的"零拷贝/零解析"访问。

这个差异带来一连串的取舍：

**访问速度与 CPU 开销。** FlatBuffers 读取几乎是零成本（直接内存偏移寻址），特别适合盘古数据路径那种"收到就要立刻处理、而且 RPC 类型少而固定"的热路径。Protobuf 每次访问前都要先完整反序列化，在高吞吐数据路径上这笔开销被 100 Gbps 放大得很明显。

**数据体积。** 这里 Protobuf 占优。Protobuf 用变长编码（varint）、省略默认值字段，编码非常紧凑，字节数通常比 FlatBuffers 小。FlatBuffers 为了支持随机访问，内部要存偏移表（vtable）、还要做对齐填充，buffer 体积更大。所以如果瓶颈是网络带宽或存储空间而不是 CPU，Protobuf 更划算。

**易用性与灵活性。** Protobuf 的 API 更友好、生态更成熟、跨语言支持更广，schema 演进（加字段、改字段）处理得很优雅，这也是盘古**控制路径仍然用 Protobuf** 的原因——控制操作类型多、逻辑复杂、更看重灵活性，而且不在高频数据路径上，那点序列化开销可以接受。FlatBuffers 的 API 相对底层、用起来更繁琐，schema 演进也要更小心。

**内存分配。** Protobuf 反序列化会在堆上构造完整的对象树，产生内存分配和 GC 压力；FlatBuffers 访问时不分配额外内存，对延迟敏感、追求稳定尾延迟的场景更友好。

用一个表把关键维度列出来：

| 维度 | FlatBuffers | Protobuf |
|---|---|---|
| 读取方式 | 零解析，直接按偏移访问 | 必须先完整反序列化 |
| CPU 开销 | 很低（热路径优势） | 较高（约 30%，盘古实测） |
| 数据体积 | 偏大（含偏移表、对齐填充） | 更紧凑（varint、省默认值） |
| 内存分配 | 读取时几乎不分配 | 反序列化构造对象树 |
| 易用性/生态 | 较底层、繁琐 | 成熟友好、跨语言广 |
| schema 演进 | 支持但需谨慎 | 优雅、成熟 |
| 适合场景 | 高频读取、低延迟、CPU 敏感 | 灵活控制逻辑、带宽/存储敏感 |

**回到盘古的选择。** 盘古的混合 RPC 本质是"按路径特性分别选型"：数据路径是性能热点，RPC 类型少、追求极致低 CPU 开销和低延迟，所以用 FlatBuffer 式的原始结构直接收发、省掉序列化；控制路径类型多、重灵活性、不是性能瓶颈，所以留着 Protobuf。这不是"谁更好"的问题，而是把两者各自的长处用在对的地方——最终换来每个 CPU 核心网络吞吐约 59% 的提升。

一句话总结：**Protobuf 用更小的体积和更好的灵活性换取了反序列化的 CPU 开销；FlatBuffers 用更大的体积换取了近乎零成本的读取。** 当瓶颈是 CPU、且访问频繁时选 FlatBuffers，当看重带宽/灵活性、且解析不是瓶颈时选 Protobuf——盘古两条路径分别命中了这两种情况。

## 用户

5.1 盘古的运行周期
Pangu 的基础运行周期包含五个阶段：规划、开发、测试、部署与监控。在进入开发阶段前，新的硬件与软件解决方案均需经过严格的规划流程（包括可行性分析、效益/成本分析，以及社会与法规研究）。在开发与部署之间，我们针对这些解决方案在各种应用场景下开展广泛测试。尤为重要的是，Pangu 采用自主研发的基于模板的准入测试机制，以解决来自不同供应商的异构硬件之间的互操作性问题。新解决方案按集群逐一部署至 Pangu 的生产环境集群中；一旦上线，Pangu 监控系统则通过细粒度监控、全面根因分析、快速响应及事后记录等方式，对其运行行为进行严密监测。
细粒度监控与智能诊断。在 Pangu 2.0 中，我们通过两项关键设计优化 Pangu 监控系统，以满足高性能需求（即 100 μs 量级的 I/O 延迟）。首先，我们将监控的时间粒度从 15 秒提升至 1 秒，并扩展日志服务 [68] 以构建按需追踪系统。相较于 Pangu 1.0 中的粗粒度监控，这一改进使我们能够基于每个文件操作执行进行追踪，从而精准捕获细粒度异常事件（例如内存分配异常及日志打印超时）。其次，我们引入人工智能技术，以更准确地捕捉异常事件与其根本原因之间的因果关系。系统推断出的根本原因将由运维团队评估，并反馈至训练好的模型中，进而提升模型精度。该设计显著提升了诊断准确率，同时减少了人工干预需求。

详解

## Claude Code

这段是论文第 5 章"运营经验"的开头，讲的是盘古作为一个要长期稳定运行的生产系统，它的**运维方法论**——一套闭环的运行周期，以及其中最关键的监控与诊断能力。可以分成两部分看：一个五阶段的生命周期框架，和在这个框架里盘古 2.0 对监控做的两项关键升级。

**五阶段运行周期：规划 → 开发 → 测试 → 部署 → 监控。** 这是盘古引入任何新软硬件方案都要走的完整闭环，每一步都有讲究：

- **规划**：在动手开发之前，新方案要先过严格的论证——可行性分析、收益/成本分析，还有社会与法规研究。值得注意的是它把"社会与法规"也纳入规划，说明盘古这种体量的基础设施，引入新技术不只看技术好不好，还要考虑合规、碳排放这类外部约束（前面提过 TaiShan 服务器的研发动机里就有碳排放成本的考量）。
- **开发到测试之间**：方案要在各种应用场景下做广泛测试。这里有个特别点出来的机制——**自研的、基于模板的准入测试（template-based admission testing）**，专门用来解决一个很现实的麻烦：不同供应商的硬件之间的**互操作性**问题。前面讲过盘古用了多家供应商的内存，带宽差异高达 57%；硬件异构是它的常态，所以需要一套标准化的准入测试，把"不同厂商硬件混在一起能不能正常协同"这件事在上线前验证掉。
- **部署**：新方案**按集群逐个（cluster by cluster）**灰度上线，而不是一次全量铺开。这是生产系统的标准审慎做法——先在一个集群验证，有问题影响面可控，稳了再推下一个。
- **监控**：一旦上线，监控系统就通过四个动作持续盯着它——细粒度监控、全面根因分析、快速响应、事后记录（post-mortem）。这四个动作构成了运行态的闭环。

**盘古 2.0 对监控系统的两项关键升级。** 为什么要升级？因为盘古 2.0 的目标是 100 微秒级 I/O 延迟，而**监控能力必须配得上被监控对象的性能等级**——如果系统已经快到微秒级，监控还停留在粗粒度，那很多瞬时异常根本抓不到。所以做了两件事：

**第一，把监控粒度从 15 秒提升到 1 秒，并建按需追踪系统。** 盘古 1.0 时代监控是 15 秒一个采样点，这种粗粒度在毫秒时代够用，但在微秒级系统里，一个只持续几百毫秒的抖动会被完全淹没在 15 秒的采样间隔里。提到 1 秒粒度后，再扩展日志服务构建**按需追踪（on-demand tracing）**，就能做到**按每个文件操作去追踪**——也就是能把监控下沉到单次 I/O 操作的粒度。这样那些细粒度的异常事件（文档举的例子是内存分配异常、日志打印超时）才能被精准捕获。这其实呼应了前面 §3.3 和运营经验里讲的——很多尾延迟激增的根因很细微，没有足够细的监控粒度就定位不到。

**第二，引入 AI 做根因分析，并形成人机反馈闭环。** 光监控到"出异常了"还不够，难的是搞清楚**异常和它的根本原因之间的因果关系**——一个表象（比如读延迟突增）背后可能有多个潜在原因（慢盘、分区迁移、服务器故障等，前面双 11 的案例就是如此）。盘古用 AI 技术来更准确地推断这种因果关系。更关键的是它设计了一个**闭环**：AI 推断出根因 → 运维团队评估这个推断对不对 → 把评估结果反馈回训练好的模型 → 模型精度进一步提升。这个"模型推断、人工校验、反馈再训练"的循环，让诊断越用越准，同时逐步减少对人工的依赖。这正是前面聊 Perseus 时提到的"AI 辅助根因分析"在整个监控体系里的位置——Perseus 做的是存储设备慢故障检测这个子问题，而这里描述的是更上层的、覆盖全系统的 AI 诊断框架。

**把这段放到全文脉络里看，它的意义在于：** 论文前面几章讲的都是"技术创新"（文件系统、USSOS、RDCA、CPU 卸载这些怎么把性能做上去），而从第 5 章开始转向"运营经验"——即这么一个高性能系统**怎么在真实生产环境里长期稳住**。它想传达的一个核心观点是：高性能不是一次性设计出来就完事的，它需要一整套配套的工程方法论（严格的准入、灰度部署）和与之匹配的监控诊断能力（粒度要跟上性能等级、诊断要靠 AI 提效）来持续保障。换句话说，**监控系统的性能必须和存储系统的性能同步演进**——当 I/O 进入微秒时代，15 秒粒度的监控本身就成了短板。这也是整篇论文"性能导向演进"主题在运维层面的延伸。

## 用户

并扩展日志服务 [68] ，是否有对应的论文

## Claude Code

我查一下论文参考文献 [68] 的确切条目，看它指向什么。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_1_17_translate_20261012202224.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('< ...`

参考文献 [68] 不是一篇论文，而是**阿里云的一个产品页面链接**——指向阿里云日志服务 **SLS（Simple Log Service / 阿里云日志服务）** 的产品介绍页。

参考文献原文是："[68] 阿里巴巴集团。阿里云产品与 SLS。https://www.aliyun.com/product/sls。访问日期：2022年9月18日。"

所以这里的"扩展日志服务 [68]"指的是：盘古构建按需追踪系统时，底层依托的是阿里云现成的商用产品 **SLS**。SLS 是阿里云提供的一站式日志采集、存储、查询、分析服务，盘古把它扩展用来做细粒度的 I/O 操作追踪。[68] 只是给出这个产品的官方出处，而不是对应某篇学术论文。

这和前面几个引用（Perseus、InfiniFS、ArkDB、smrstore 那些 FAST/SIGMOD 论文）性质不同，需要区分一下这篇论文里两类参考文献：

- **学术论文类**：如 [13] InfiniFS、[16] Perseus、[24] ArkDB、[14] smrstore，这些是发表在会议上、有完整技术细节的论文。
- **产品/文档链接类**：如 [67] ESSD、[68] SLS、[4] PolarDB、[5] MaxCompute、[23] AWS，这些是指向阿里云（或其它厂商）产品官网页面的引用，用来标明"这是一个已有的商用产品/服务"，背后没有对应的单篇公开论文。

[68] 属于后一类。所以如果你想深入了解盘古按需追踪系统所依赖的日志服务，能查的是**阿里云 SLS 的产品文档**（https://www.aliyun.com/product/sls ），而不是一篇学术论文。盘古这篇论文本身对"如何扩展 SLS 来做文件操作级追踪"也没有展开技术细节，只是一句话带过。

## 用户

5.2 案例研究
开展全面的数据完整性校验。Pangu 广泛采用 CRC 机制以确保数据完整性，具体包括：沿数据路径实施端到端 CRC 校验、对所有副本进行月度 CRC 校验、对随机抽样副本进行 CRC 校验，以及在 EC 构建阶段对额外一个副本进行 CRC 校验。在我们遇到的所有数据完整性问题中，CPU 静默错误是一个典型案例。具体而言，我们会发现若干端到端 CRC 校验错误，并将其根本原因追溯至特定 CPU 上的静默错误。为预防此类错误，我们与英特尔公司合作，在整体工作负载较低时，于生产环境中部署静默错误检测工具，并已取得一定成效。
在 USSOS 中处理 SLA 抖动。在 Pangu 运行期间，我们遇到并解决了若干导致 USSOS 中 SLA 抖动的问题（§3.2），例如内存分配、周期性重型任务以及 USSOS CPU 利用率上升。首先，我们发现现有的内存分配机制（例如，


TCMalloc [29]) 如果在进入全局内存分配阶段（例如新线程需要内存时）或内存组织阶段（例如过多 RDMA 队列对尝试预留高级内存空间时），其耗时会变得过长。为此，我们引入了用户空间内存分配池，并优化 RDMA 驱动程序以使用匿名页。其次，对于周期性重型任务（如日志打印），我们将这些任务迁移至异步线程，以避免影响数据操作的 SLA。第三，我们发现当内存占用率较高且 USSOS 需要执行内存回收时， USSOS 的 CPU 利用率会显著增加。因此，我们调整了内存回收的阈值，以减少 USSOS 进入内存回收状态的概率。此外，我们还后台回收分配给缓冲区及缓存的内存。
在 USSOS 中处理可纠正的机器检查异常（MCE），以提高可用性。最初， USSOS（§3.2）可以监控此类硬件故障，但无法感知内核如何为异常隔离而迁移物理内存。因此，当 USSOS 尝试基于过时的虚拟-物理内存地址映射访问已迁移的物理内存时，仍可能发生错误。
为此，我们在 USSOS 中的 MCE 监控守护进程中添加了一个处理程序。一旦检测到的可纠正 MCE 数量超过某个阈值，与之相关的用户空间进程便会暂停，由该处理程序通知内核迁移内存。迁移完成后，进程恢复运行，并在访问内存页面前更新其映射表。这种设计提高了 Pangu 的可用性，且性能下降微乎其微。例如，我们在一个包含 2300 台服务器的集群中，22 天内检测到的可纠正 MCE 数量少于 330 个。
来自不同供应商的异构内存带宽。Pangu 使用了来自不同供应商的内存。我们的测试表明，在 1:1 的内存读写比例下，来自三家不同供应商的 128 GB 内存所能实现的带宽分别为 94 GB/s、84 GB/s 和 60 GB/s（即差异达 57%）。此类异构内存带宽会导致集群性能下降。这一发现提醒我们，应更加关注内存的性能而非容量。这也是我们在接收端主机数据路径中观察到拥塞现象的最早证据，并为 RDCA（§4.2.3）提供了直接动机。
应对“双11”购物节期间尾部潜伏期激增问题。
本次节日活动是阿里巴巴规模最大的年度线上购物盛会。为确保 Pangu 在如此高强度的流量压力下仍能保持高性能，需要实施实时监控、诊断与响应机制，以确保所有技术特性协同运作。在 2019 年的双11 活动期间，我们注意到基于 Pangu 构建的关系型数据库服务（RDS）中读取尾延迟显著激增。通过分析系统追踪数据，我们确定根本原因为：同时发生的两个数据分区的重新平衡迁移，以及存储剩余未迁移分区的分区服务器发生故障。因此，客户端在发起请求前，需依次尝试访问全部三个副本。



最新分块服务器的 IP 地址导致延迟增加。为了解决这一问题，我们让客户端定期从主服务器获取异常分块服务器的分块信息；若其所需分块位于异常服务器上，则立即请求最新的分块元数据。该机制在应对当时尾延迟激增的情况下效果显著。
然而，该机制仍存在局限性。在2020年“双11”购物节期间，客户端再次遭遇尾延迟激增现象。经分析，其根本原因为大量分片服务器被判定为因内部故障而异常，客户端随后接收大量异常分片服务器的相关信息，并耗费大量资源进行处理（如反序列化与地址解析），从而导致长时间I/O挂起。面对即将到来的流量峰值，我们暂时禁用该机制，并在节日结束后通过一系列改进措施进行升级，包括为异常服务器操作分配独立线程，以及限制每次请求的异常服务器数量。

## Claude Code

这是论文 §5.2 的五个真实案例研究,它们是前面那些技术设计在生产环境里"遇到真问题、怎么解决"的实战记录。可以把它们看成盘古运维经验的具体注脚——每个案例都对应一类棘手的生产故障,以及盘古从中学到的教训。我逐个讲。

**案例一:全面的数据完整性校验,与 CPU 静默错误。** 盘古用 CRC(循环冗余校验)多层把关数据完整性:数据路径上做端到端 CRC、所有副本每月全量 CRC、随机抽样副本 CRC、EC 构建时额外加一个副本做 CRC。这套校验网抓到了一类很隐蔽的故障——**CPU 静默错误(silent data corruption)**:某颗 CPU 在计算时悄悄算错了结果,自己却不报错、不崩溃,数据就这样被默默写错。盘古是通过"发现若干端到端 CRC 校验错误、再反查根因"才定位到是特定 CPU 的静默错误。解法是和 Intel 合作,在整体负载低的时候于生产环境跑静默错误检测工具。这个案例的意义在于:它说明在超大规模下,连 CPU 本身都可能悄悄出错,而多层 CRC 是发现这类"硬件撒谎"问题的唯一手段。

**案例二:USSOS 里的 SLA 抖动。** 这对应前面讲过的用户态操作系统(§3.2)。盘古在运行中遇到三类让 SLA(延迟承诺)抖动的问题,各个击破:

- **内存分配变慢**:现有的 TCMalloc 在进入"全局内存分配"(如新线程要内存)或"内存组织"(如大量 RDMA 队列对要预留高级内存)阶段时会耗时过长。解法是自己做一个用户态内存分配池,并优化 RDMA 驱动改用匿名页。
- **周期性重型任务**:像日志打印这种定期要干的重活,会卡住数据操作。解法是把它们挪到异步线程,从关键路径上移走。
- **内存回收抬高 CPU**:当内存占用高、USSOS 要做内存回收时,CPU 利用率会飙升。解法是调高触发回收的阈值(减少进入回收的概率),并把缓冲区/缓存的内存放到后台慢慢回收。

这三条都是同一个思路:**把会突然占用资源的操作从关键 I/O 路径上挪开或摊平**,避免它们造成延迟尖刺。

**案例三:处理可纠正的机器检查异常(MCE),提升可用性。** MCE 是 CPU 报告的硬件错误,"可纠正"的那种虽然不致命,但内核会为了隔离故障而**迁移物理内存**。问题出在:USSOS 能监控到硬件故障,却感知不到内核什么时候迁移了内存——于是 USSOS 还拿着**过时的虚拟-物理地址映射**去访问已经被搬走的物理内存,就出错了。解法是在 USSOS 的 MCE 监控守护进程里加一个处理程序:当可纠正 MCE 数量超阈值,就暂停相关用户态进程、通知内核做内存迁移,迁移完再让进程恢复、并在访问内存前更新映射表。效果是提升了可用性而性能几乎不降(例子:2300 台服务器的集群,22 天只检测到不到 330 个可纠正 MCE)。这个案例体现的是用户态系统的一个代价——绕过内核拿到了性能,但也丢掉了内核的一些"全局视野",需要额外机制把这个信息差补回来。

**案例四:不同供应商的异构内存带宽。** 这个前面聊 RDCA 时提到过,这里是它的完整出处。盘古用了多家供应商的内存,实测同样 128GB、1:1 读写比下,三家的带宽分别是 94、84、60 GB/s,**差异高达 57%**。这种带宽不齐会拖垮整个集群的性能。它带来两个重要结论:一是提醒盘古**要更关注内存的性能(带宽)而不是容量**(这是贯穿全文的一条教训);二是这正是盘古**第一次在接收端主机数据路径上观察到拥塞**的证据,直接催生了 RDCA(§4.2.3)。所以这个案例是 RDCA 的"起源故事"。

**案例五:双 11 期间的尾延迟激增(一个"打补丁又反被补丁坑"的完整故事)。** 这是最生动的一个,展示了生产系统里"解法本身也可能变成新问题"的现实:

- **2019 年双 11**:基于盘古的关系型数据库 RDS 读尾延迟暴涨。查出根因是两件事撞一起——两个数据分区同时在做再平衡迁移,加上存着剩余未迁移分区的那台分区服务器又恰好故障了。结果客户端为了拿到数据,得依次把三个副本都试一遍(还因为拿到的是过期的 ChunkServer IP,进一步加剧延迟)。**第一版解法**:让客户端定期从主节点获取异常 ChunkServer 的块信息,一旦发现自己要的块在异常服务器上,就立刻去要最新的块元数据。当时很有效。
- **2020 年双 11**:同样的尾延迟激增又出现了,但**根因变了**——这次是大量分片服务器被判定为异常,客户端于是收到海量异常服务器信息,光是处理这些信息(反序列化、地址解析)就耗尽资源,导致 I/O 长时间挂起。讽刺的是,去年那个"主动获取异常服务器信息"的解法,在异常服务器数量巨大时反而成了拖垮客户端的负担。**应急处理**:面对即将到来的流量峰值,先临时**禁用**这个机制保平安;节后再做改进——给异常服务器操作分配独立线程、并限制每次请求处理的异常服务器数量。

**把五个案例串起来看它们想传达什么。** 这一节的价值不在单个技术点,而在它诚实地展示了超大规模生产系统的几条共性教训:(1)在足够大的规模下,连 CPU 和内存这些"可靠"的硬件都会悄悄出错或表现不一致,必须有多层校验和监控兜底;(2)用户态化、绕过内核换来了性能,但也要补回内核视角丢失带来的新问题(MCE 案例);(3)任何针对特定故障场景设计的优化,都可能在另一种规模或分布下失效甚至反噬(双 11 案例)——所以机制要能"关得掉"、要对异常数量设上限。这些正好印证了论文反复强调的一点:高性能不是设计一次就一劳永逸,而是要在真实流量和真实故障里持续迭代、不断补课。

## 用户

6 条启示
关于用户空间系统的经验总结。我们开发了 Pangu 的块服务器 USSOS（§3.2），以跟上新型网络和存储技术的高速发展。在开发和运行过程中，我们总结了三点经验。首先，用户空间系统更易于开发和操作。例如，我们的数据显示，在内核空间文件系统中，修复一个 bug 大约需要两个月时间，而在 USSFS 中（§3.2.3）仅需几周时间。在用户空间中开发新功能（如分区命名空间 [69]）所需的开发人员更少，开发时间也更短。此外，用户空间系统的行为监控与追踪更为便捷，参数调整也更为容易。
其次，开发用户空间系统时应借鉴内核空间的设计经验。特别是，为了构建高性能的 USSOS ，我们不仅需要统一存储与网络栈，还需设计用于内存管理、CPU调度及硬件故障处理的用户空间模块。内核空间在这些功能方面表现优异，因此，用户空间系统可以从其中汲取经验。
第三，用户空间系统的性能提升并不仅限于固态硬盘（SSD）等高速存储设备。具体而言，我们在Pangu的 USSFS 中提供了一系列机制，以加速传统机械硬盘（HDD）的性能。例如， USSFS 利用其自包含的块布局（§3.1.3）来减少元数据操作次数；同时，它利用磁盘内部与外部磁道之间的差异，提升HDD的写入效率。
关于性能与成本权衡的启示：为满足新的业务需求，Pangu 通常首先基于总体拥有成本（TCO）的平衡考量，选择增加更多硬件以提升性能（例如：将网络速率从 25 Gbps 升级至 100 Gbps，或通过部署更多小容量 DRAM 芯片来增加内存通道数量，并同步进行相关升级）。


配备更强大 CPU 的服务器）。硬件扩展虽可有效提升 Pangu 的性能，但由于相关成本较高，这种扩展方式并不可持续。因此，Pangu 还投入大量资源进行优化工作，例如流量优化（§4.1.2）、提升资源利用率及运行效率。
关于持久内存（PMem）的探讨。PMem 具有诸多优势，如快速数据持久化、与 RDMA 的兼容性、低读取延迟（PMem 上为 6 μs，而 SSD 上为 80 μs）、低尾延迟以及缓存友好性。基于这些优势，我们在 Pangu 中开发了一款基于 PMem 的 30 μs EBS 服务 [1]。然而，英特尔决定终止其 PMem 业务 [70]，这迫使我们重新审视这一服务。在开发新服务时，我们需要进行更全面的规划（例如，考虑可替代性、可持续性和成本权衡）。但我们仍对新型存储类内存 [71] 的出现抱有乐观态度，相信它将为这些问题提供更好的解决方案。
关于硬件卸载的探讨。成本与效益的权衡是硬件卸载的核心问题（§4.3.3），自2018年起，这一议题已成为Pangu系统中持续不断的讨论主题。整个硬件卸载压缩技术的开发过程耗时两年，需要一支20人的团队，期间我们解决了诸多问题，如 FPGA 硬件成本、压缩数据的完整性，以及与其他硬件功能的共存性。最终，所获效益远超过这些成本。硬件卸载显著降低了压缩处理的平均延迟及尾部延迟，从而在低延迟环境下有效减少了网络流量。由此，我们可将基础设施的服务提供能力提升约50%。2020年，我们在Pangu中以缓慢的节奏逐步部署硬件压缩技术：首先应用于内部服务（如日志/监控服务），随后逐步扩展至核心外部服务（如 EBS）。为防止硬件故障对数据完整性造成损害，我们在硬件端执行数据解压缩及CRC校验，并定期进行软件端随机CRC校验。自2022年起，Pangu中所有200个Gbps集群均默认启用硬件压缩功能，相关事件发生率持续下降。

总结

## Claude Code

这是论文第 6 章"启示"——盘古团队把十多年演进中最值得沉淀的经验,提炼成几条带普遍意义的教训。它不讲具体技术怎么实现,而讲"我们学到了什么"。核心可以归纳为四组。

**一、关于用户态系统的三点经验。** 这组是全文技术主线(内核态 → 用户态)的回顾性总结。

第一,**用户态系统更好开发和运维**。有个很具体的对比数据:修一个 bug,在内核态文件系统里大约要两个月,在用户态的 USSFS 里只要几周;开发新功能(如分区命名空间)也更省人、更快。而且用户态系统更容易做行为监控、追踪和参数调优。这其实回答了一个隐含问题——用户态化除了性能,还顺带换来了工程效率。

第二,**开发用户态系统要向内核学习**。这是一条很诚实的教训:为了做高性能 USSOS,光把存储栈和网络栈统一还不够,还得自己实现内存管理、CPU 调度、硬件故障处理这些模块——而这些恰恰是内核几十年来做得最好的部分。所以绕开内核拿性能的同时,得把内核在这些方面的设计智慧重新搬到用户态来(前面 §5.2 的 MCE 案例就是典型:用户态丢了内核视角,得补课)。

第三,**用户态的性能收益不只限于 SSD**。很多人以为用户态优化只对 SSD、RDMA 这类高速设备有用,盘古发现对传统 HDD 同样有效——比如 USSFS 用自包含块布局减少元数据操作、利用磁盘内外磁道的速度差异提升 HDD 写入效率。这说明用户态化是一种普适的架构收益,不绑定特定硬件。

**二、关于性能与成本的权衡。** 盘古面对新业务需求时的决策模式是:**通常先加硬件**(升网络到 100Gbps、插更多小容量 DRAM、换更强 CPU),因为这样见效快、TCO 上也算得过账。但它清醒地认识到——**硬件扩展虽然有效,却因成本高而不可持续**。所以盘古同时投入大量资源做软件优化(流量优化、提升资源利用率和运行效率)。一句话:加硬件是"快解",软件优化才是"长久解",两者要并行。这也解释了为什么前面那么多章节都在讲各种压榨硬件的软件技术(RDCA、CPU Wait、硬件卸载)——它们都是为了对冲"一味堆硬件不可持续"这个根本约束。

**三、关于持久内存(PMem)的教训。** 这是一个关于"押注新硬件有风险"的故事。PMem 优点很多(快速持久化、兼容 RDMA、读延迟 6μs 对比 SSD 的 80μs、低尾延迟、缓存友好),盘古还真的基于它做出了一个 30μs 的 EBS 服务。**但 Intel 停掉了 PMem 业务**,逼得盘古不得不重新评估这个服务。教训很直接:**开发依赖特定新硬件的服务时,规划阶段就要把"可替代性、可持续性、成本权衡"考虑进去**——不能把宝全押在一个供应商的单一产品上。不过盘古对新型存储级内存(SCM)的前景仍持乐观态度。

**四、关于硬件卸载的教训。** 这对应 §4.3.3 的 CPU 卸载。核心是**成本/收益的权衡**,从 2018 年起就一直是盘古内部持续争论的话题。它坦诚地给出了代价:光是硬件卸载压缩这一项,就花了**两年、一支 20 人的团队**,中间要解决 FPGA 成本、压缩数据完整性、与其它硬件功能共存等一堆问题。但最终收益远超成本——卸载大幅降低了压缩的平均延迟和尾延迟,进而减少网络流量,让基础设施的服务能力提升约 50%。部署策略也很审慎:2020 年先在内部服务(日志/监控)上慢慢铺,再逐步推到 EBS 这类核心外部服务;为防硬件故障毁数据,硬件端做解压和 CRC、软件端再定期随机 CRC 兜底。到 2022 年,所有 200Gbps 集群默认开启硬件压缩,事故率持续下降。

**把这四组启示合起来看,它们共同指向一个贯穿全文的核心观点:** 高性能存储系统的演进,不是一次漂亮的架构设计就能一劳永逸的,而是一连串**权衡**的持续管理——用户态 vs 内核态(性能/效率 vs 丢失内核能力)、加硬件 vs 软件优化(快但贵 vs 慢但可持续)、押注新硬件 vs 规避供应商风险、硬件卸载的投入 vs 回报。盘古的经验价值,恰恰在于它没有把这些讲成"我们做对了什么",而是讲成"我们在哪些权衡里反复摸索、交了什么学费、最后怎么取舍"。这种对权衡的坦诚,比单纯罗列技术亮点更有参考意义——也正好照应了论文标题 "More Than Capacity"(不止于容量):从以容量为先,到以性能为先,盘古真正沉淀下来的不是某项技术,而是一套在真实约束下做工程取舍的方法论。

至此,整篇盘古论文从摘要、架构(核心/服务/监控)、两阶段演进(SSD+RDMA 的文件系统重构与 USSOS、100Gbps 下的网络/内存/CPU 瓶颈突破)、SLA 保障、到运营经验和这 6 条启示,就完整覆盖了。如果你想把这些内容整理成一份结构化的阅读笔记或分享文档,我可以帮你汇总成一个文件。

## 用户

@"/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_中文翻译.docx"
基于这篇论文生成一份 html 版本的 ppt, 色调参考 claude code

## Claude Code

我先把这份中文翻译版完整读一遍，确认章节结构和要点，然后用 Claude Code 的配色做一份 HTML 版 PPT。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html, os\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_中文翻译.docx'\nprint('exists:', os.path.exists(p))\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxm ...`

我已经掌握了完整章节结构。现在把全文内容按节提取出来，用来填充每页幻灯片。

> [调用工具 `Bash`] `{"command": "cd /tmp && python3 -I -c \"\nimport zipfile, re, html\np='/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_中文翻译.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\nxml=xml.replace('</w:p>','\\n')\ntext=html. ...`

我读取全文内容，确认各节要点，然后开始构建 HTML PPT。

> [调用工具 `Read`] `{"file_path": "/tmp/pangu_zh.txt"}`

全文已通读完毕，章节结构、关键数据和要点都已掌握。现在用 Claude Code 的配色（暖珊瑚橘 `#D97757` + 奶白底 `#FAF9F5` + 深墨 `#262624`，带终端质感）构建一份自包含的 HTML 幻灯片。

> [调用工具 `Write`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "content": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"UTF-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n<title>超越容量：盘古以性能为导向的演进 · Pangu @ Alibaba</title>\n<style>\n  :root{\n ...`

HTML 版 PPT 已生成完毕，我把它发给你预览。

> [调用工具 `SendUserFile`] `{"caption": "盘古论文导读 HTML 幻灯片（17 页，Claude Code 配色）。浏览器打开后用 ← → 或空格翻页，F 全屏。", "display": "render", "files": "pangu-slides.html", "status": "normal"}`

HTML 版 PPT 已完成并发送，文件在 [pangu-slides.html](pangu-slides.html)。双击在浏览器打开即可，用 ← → 或空格翻页、F 全屏。

这份演示稿共 17 页，完全基于那篇中文翻译论文的内容组织，配色严格采用 Claude Code 的视觉语言——珊瑚橘主色 `#D97757`、奶白背景 `#FAF9F5`、深墨文字 `#262624`，并保留了终端质感（等宽字体标签、代码块里的注释高亮）。

内容按论文的叙事主线编排：封面与目录 → 从 1.0 到 2.0 的转折 → 三层架构与元数据设计 → 设计目标 → 阶段一（FlatLogFile 文件系统、用户态 USSOS、五重 SLA 保障）→ 阶段二（网络/内存 RDCA/CPU 三大瓶颈）→ NETPSN 从 1 到 6.1 的六阶段演进 → 运营经验与故障案例 → 启示与结论。关键数据（100µs 延迟、1M IOPS、流量放大 6.375×→2.9×、RDCA 省 89% 内存带宽、吞吐提升 6.1 倍等）都用醒目的数字块或代码块呈现，方便讲解时聚焦。

几点说明：

- 整个文件是**自包含的单一 HTML**，没有外部依赖（无 CDN、无图片），拷到任何地方都能直接打开。
- 幻灯片用 `vw/vh` 做响应式缩放，适配不同屏幕；底部有页码、进度条和翻页按钮。
- 论文里的几张实验图（延迟曲线、架构图）我用结构化的流程图/卡片/数据块做了等价表达，而不是嵌图片——因为原文档里的图是排版碎片，无法直接提取为可用图像。

如果你想要调整，比较常见的几个方向我可以直接改：换成 16:9 固定尺寸以便导出 PDF、把某几页拆得更细或合并、增加一页专门的"参考文献/相关论文"（Perseus、InfiniFS、ArkDB、Fisc、smrstore 那几篇），或者把配色再调深/调浅。告诉我即可。

## 用户

翻页风格参考 file:///Users/lyp/Dev/bigdata-tech-talk/%E5%AF%B9%E8%B1%A1%E5%AD%98%E5%82%A8%E5%88%86%E4%BA%ABv2/%E5%AF%B9%E8%B1%A1%E5%AD%98%E5%82%A8%E5%88%86%E4%BA%ABv2.html#26

## Claude Code

你想让盘古的 PPT 参考那份"对象存储分享v2"的翻页风格。我先读那个文件，看它的翻页实现（动画、交互、导航样式）。

> [调用工具 `Bash`] `{"command": "ls -la \"/Users/lyp/Dev/bigdata-tech-talk/对象存储分享v2/\" 2>/dev/null && echo \"---SIZE---\" && wc -l \"/Users/lyp/Dev/bigdata-tech-talk/对象存储分享v2/对象存储分享v2.html\" 2>/dev/null", "description": "定位参考 HTML 文件"}`

参考文件 1029 行，我读它来理解翻页风格——重点看它的切换动画、交互方式和导航布局。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/对象存储分享v2/对象存储分享v2.html"}`

你想要的是把参考文件那套翻页机制搬过来——特别是它支持 URL 锚点深链（你发的链接就带了 `#26`），还有右下角带页码的控制面板、底部进度条、左下角页脚标记，以及更顺滑的横向切入动画。我保留 Claude Code 配色，只替换翻页风格。先改动画和控件样式。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "old_string": "  .slide.active{display:flex}\n  @keyframes fade{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}", "new_string": "  .slide.active{display:flex;animation:enter .2s ease-out ...`

参考文件的翻页核心是：右下角带页码的控制面板、底部贯穿进度条、左下角页脚标记，以及 URL 锚点深链（你的链接 `#26` 就是靠这个定位）。我把这几样搬过来，配色仍用 Claude Code。先替换导航相关的 CSS。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "old_string": "  /* 导航 */\n  .nav{position:fixed;bottom:2.4vh;right:2.4vw;display:flex;align-items:center;gap:14px;z-index:50}\n  .nav button{background:rgba(217,119,87,.14);border:1px solid var(--claude);color ...`

现在替换页面底部的导航 HTML 结构和 JS 脚本，加入页码控制面板、进度条、页脚标记和 URL 锚点深链功能。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "old_string": "  <div class=\"progress\" id=\"progress\"></div>\n  <div class=\"counter\"><b id=\"cur\">1</b> / <span id=\"total\">17</span></div>\n  <div class=\"hint\">← → 翻页 · 空格下一页 · F 全屏</div>\n  <div clas ...`

## 用户

> [工具报错] <tool_use_error>String to replace not found in file.
String:   <div class="progress" id="progress"></div>
  <div class="counter"><b id="cur">1</b> / <span id="total">17</span></div>
  <div class="hint">← → 翻页 · 空格下一页 · F 全屏</div>
  <div class="nav">
    <button id="prev">‹</button>
    <button id="next">›</button>
  </div>
(note: Edit also tried swapping \uXXXX escapes and their characters; neither form matched, so the mismatch is likely elsewhere in old_string. Re-read the file and copy the exa

## Claude Code

编辑的旧文本没匹配上，我重新读取文件底部的实际内容再改。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "limit": 80, "offset": 470}`

找到了实际内容。现在替换导航 HTML 和 JS 脚本，保留全屏键 F 的同时加入页码控制面板、进度条、页脚标记和 URL 锚点深链。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/pangu-slides.html", "old_string": "<div class=\"progress\" id=\"progress\"></div>\n<div class=\"counter\"><b id=\"cur\">1</b> / <span id=\"total\">17</span></div>\n<div class=\"hint\">← → 翻页 · 空格下一页 · F 全屏</div>\n<div class=\"nav\ ...`

翻页风格已改好。我把更新后的文件发给你。

> [调用工具 `SendUserFile`] `{"caption": "盘古 PPT（翻页风格已参考\"对象存储分享v2\"重做）：右下角页码控制面板、底部渐变进度条、左下角页脚标记、横向切入动画，并支持 URL 锚点深链（如 #11 直接跳到第 11 页）。配色仍为 Claude Code。", "display": "render", "files": "pangu-slides.html", "status": "normal"}`

翻页风格已按参考文件 [对象存储分享v2.html](对象存储分享v2/对象存储分享v2.html) 重做完成，文件在 [pangu-slides.html](pangu-slides.html)。配色保持 Claude Code 不变，只替换了翻页交互。

具体改动有四处，都对齐了参考文件的做法：

- **右下角控制面板**：半透明毛玻璃背景的圆角面板，左右翻页按钮中间夹着 `01 / 17` 格式的页码，到首/尾页时对应按钮自动置灰禁用。
- **底部贯穿进度条**：顶在视口最底部的细条，用珊瑚橘渐变填充，随翻页平滑伸展。
- **左下角页脚标记**：等宽字体的 `PANGU · ALIBABA · FAST '23 · 性能导向演进`。
- **URL 锚点深链**：翻页时地址栏会同步更新成 `#页码`，并且打开时会读取锚点直接跳到对应页——也就是你发的那个 `#26` 式链接能直接定位（本套 17 页，`#11` 跳到第 11 页）。切换动画也从原来的纵向淡入改成了参考文件的横向切入（`translateX`）。

键盘操作同时支持 ← → / 空格 / Enter / PageUp·PageDown 翻页、Home·End 跳首尾，F 全屏。另外补了打印样式，用浏览器"打印成 PDF"时每页会单独成页、隐藏控件。
