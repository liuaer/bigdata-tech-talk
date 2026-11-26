# Pangu 架构分析

- 会话 ID：`8299eafa-48fb-48f7-b35b-1cdca032c40a`
- 时间范围：2026-10-14T02:36:22.572Z ~ 2026-10-14T08:03:54.571Z

---

## 用户

@"/Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_中文翻译.docx" @"/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf"
基于提供的文档，和当前项目的所有的论文资料，帮我详细分析当前pangu的架构，并输出到文档中

## Claude Code

用户希望我基于提供的 Pangu 论文（中文翻译 docx + 英文 PDF）以及项目中所有相关论文资料，详细分析 Pangu 的架构并输出成文档。

我先读取这两份核心文档，并摸清项目里 Pangu 相关的论文资料有哪些。

> [调用工具 `Bash`] `{"command": "echo \"=== papers 目录结构 ===\" && find papers -type d | head -50 && echo \"\" && echo \"=== pangu 相关文件 ===\" && find papers -iname \"*pangu*\" -o -iname \"*盘古*\" 2>/dev/null", "description": "查看 papers 目录结构和 pangu 相关文件"}`

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.pdf"}`

PDF 读取只返回了占位信息，我需要提取实际文本内容。我用两份主要来源：中文翻译 docx 和英文 PDF 原文。先把它们的文本抽出来。

> [调用工具 `Bash`] `{"command": "python3 -I -c \"\nimport zipfile, re, sys\np='papers/pangu/01_直接Pangu与核心存储/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba.docx'\nz=zipfile.ZipFile(p)\nxml=z.read('word/document.xml').decode('utf-8','ignore')\n# split paragraphs\nxml=xml.replace('</w:p>','\\n')\n#  ...`

翻译全文已抽取到临时文件，我来完整阅读中文翻译内容，再抽取英文 PDF 作为交叉校对。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/.claude/projects/-Users-lyp-Dev-bigdata-tech-talk/8299eafa-48fb-48f7-b35b-1cdca032c40a/tool-results/buywn9ml7.txt"}`

我已读完论文主体，还差末尾的经验教训与结论部分。我把剩余内容读完，同时看一下项目里 Pangu 相关的其它论文有哪些可供交叉引用。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/.claude/projects/-Users-lyp-Dev-bigdata-tech-talk/8299eafa-48fb-48f7-b35b-1cdca032c40a/tool-results/buywn9ml7.txt", "offset": 400}`

> [调用工具 `Bash`] `{"command": "cd papers/pangu && for d in */; do echo \"=== $d ===\"; ls -1 \"$d\" 2>/dev/null; echo; done", "description": "列出 pangu 相关论文清单"}`

中文翻译 docx 我的简易提取只拿到英文部分（可能中文在表格/文本框里没抽到）。按你的建议用 markitdown 重新解析，同时确认是否有中文译文。

> [调用工具 `Bash`] `{"command": "f=/Users/lyp/.claude/projects/-Users-lyp-Dev-bigdata-tech-talk/8299eafa-48fb-48f7-b35b-1cdca032c40a/tool-results/buywn9ml7.txt; echo \"总行数: $(wc -l < $f)\"; echo \"中文字符出现次数: $(grep -c '[一-龥]' $f)\"; echo \"--- 含中文的前几行 ---\"; grep -n '[一-龥]' $f | head -5", "description": "查看提取文件总行数和尾部，检查 ...`

> [调用工具 `mcp__markitdown__convert_to_markdown`] `{"uri": "file:///Users/lyp/Downloads/More_Than_Capacity_Performance_oriented_Evolution_of_Pangu_in_Alibaba(1)_%E4%B8%AD%E6%96%87%E7%BF%BB%E8%AF%91.docx"}`

我已经完整读到了中文译文和英文原文。论文核心内容、架构、两阶段演进、各子系统设计、运维经验和经验教训都已掌握。现在把项目里相关论文做个映射核对，然后输出一份完整的架构分析文档。

Pangu 相关论文在主论文中大多作为引用出现（InfiniFS、Perseus、Fisc、SMRSTORE、When Cloud Storage Meets RDMA、POLARDB 计算存储等），我会在文档末尾建立"延伸阅读映射"把它们归位。现在撰写文档。

> [调用工具 `Write`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "content": "# Pangu 架构深度分析\n\n> 本文基于阿里巴巴 FAST '23 论文 *More Than Capacity: Performance-oriented Evolution of Pangu in Alibaba*（李强等，Alibaba Group / 厦门大学）为主干，结合本仓库 `papers/pangu/` 下的配套论文，系统梳理 Pangu 分布式存储系统的整体架构、关键设计与演进脉络。\n>\ ...`

已完成。我把 FAST '23 论文《More Than Capacity》的英文原文和中文译文完整读通（用 markitdown 解析出了译文正文），交叉核对后输出了一份架构分析文档：[Pangu架构深度分析.md](papers/pangu/Pangu架构深度分析.md)。

文档涵盖以下内容：

**演进主线**——Pangu 1.0（2009–2015，容量导向，HDD+TCP 内核态）→ Pangu 2.0 阶段一（2015 起，拥抱 SSD+RDMA，做到 100µs 级延迟）→ 阶段二（2018 起，性能导向，自研 Taishan 服务器 + 100Gbps 网络，单机有效吞吐提升 6.1 倍）。

**整体架构**——用一张 Mermaid 图画出三层结构（Pangu Core / Service / Monitoring），并逐一拆解 Core 的三个角色：重型 Client、分布式 Masters（Namespace + Stream 两服务拆分 + Raft）、Chunkserver（USSFS）。

**两阶段关键设计**——阶段一的统一追加接口 FlatLogFile、自包含 Chunk 布局、元数据优化（批处理/预取/数据捎带省 RTT）、用户态 USSOS（run-to-completion + 大页零拷贝 + USSFS）、四大 SLA 机制（chasing/non-stop write/backup read/blacklisting）；阶段二按"网络→内存→CPU"逐层突破瓶颈（EC+LZ4 降流量放大、RDCA 远程直接缓存访问、Hybrid RPC/CPU Wait/硬件卸载），并用 NETPSN 从 1.0 到 6.1 的六阶段表说明每打通一层就暴露下一层。

**运维经验与教训**——监控（Perseus）、CPU 静默错误、异构内存带宽（57% 差异直接催生 RDCA）、双 11 尾延迟案例，以及关于用户态系统、成本权衡、PMem、硬件卸载的四条教训。

此外第 8 节建立了一张**映射表**，把仓库 `papers/pangu/` 下的配套论文（When Cloud Storage Meets RDMA、SMRSTORE、Fisc、InfiniFS、Perseus、POLARDB 计算存储等）按架构层面归位到对应子系统，方便顺着主论文的引用关系延伸阅读。

有一处我按正文做了标注：摘要称读密集型 P999 < 11ms，而正文 Figure 8 为 < 5ms，口径不同，文档中以正文图为准并做了说明。

如果你想把其中某个子系统（比如 RDCA、USSOS 或 EC 流量优化）结合对应的配套论文单独展开成更深的一篇，或需要我把这份文档转成 PPT/发布到 Confluence，告诉我即可。

## 用户

绘制流程图请基于 codex 中关于绘图的 skill

## Claude Code

用户希望我用 mermaid-diagram skill 来绘制流程图。我先加载该 skill 的规范，再据此完善文档里的图。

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

流程图规范已加载。我将按 mermaid-diagram skill 的类型选择和语法，把文档里的 ASCII 图替换为规范 Mermaid 图，并补齐几张关键流程图：两阶段演进、Chunk 自包含布局、写入+chasing 时序图、EBS 流量放大流程、RDCA 数据路径、NETPSN 六阶段演进。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "**最终成效**：阶段二把网络从 2×25 Gbps 升到 2×100 Gbps 并打通三大瓶颈后，单台 Taishan 存储服务器的归一化有效吞吐量提升 **6.1 倍**。\n\n---", "new_string": "**最终成效**：阶段二把网络从 2×25 Gbps 升到 2×100 Gbps 并打通三大瓶颈后，单台 Taishan 存储服务器的归一化有效 ...`

流程图规范已加载。继续把文档里剩余的 ASCII 图替换为规范 Mermaid 图，并补上写入+chasing 时序图、EBS 流量放大流程、RDCA 数据路径、NETPSN 演进等关键流程图。

先替换自包含 Chunk 布局图：

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "**方案**：文件以 chunk 形式（基于 FlatLogFile 的追加语义）存在 chunkserver 上，**每个 chunk 自带自己的元数据**（Figure 3）：\n\n```\nChunk\n├── Sector Unit 1 ── [ Data | Padding | Footer ]\n├── Sector Unit 2 ── [ Data | ...`

继续替换 EBS 流量放大流程图，并新增写入+chasing 时序图、RDCA 数据路径图。先定位 EBS 流量放大那段的确切文本。

> [调用工具 `Bash`] `{"command": "grep -n \"业务客户端 → Pangu\\|合计放大比\\|① Chasing\\|RDCA（Remote Direct\\|关键观察：数据离开\\|NETPSN）的六阶段\" Pangu架构深度分析.md", "description": "定位需要改造的图相关行号"}`

继续改造。先替换 EBS 流量放大流程图（第 266–271 行那段 ASCII），把它换成 Mermaid 流程图。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 14, "offset": 262}`

继续改造 EBS 流量放大流程图，换成完整生命周期的 Mermaid 流程图。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "```\n业务客户端 → Pangu 客户端      : 1x   (a)\nPangu 客户端 → 3 副本写入       : 3x   (b1)\nGCWorker 读取做 GC             : 1x   (c1)\nGC 后以 EC(8,3) 写回           : 1.375x (d1)\n──────────────────────── ...`

继续补充。给写入+chasing 加一张时序图，给 RDCA 加一张数据路径对比图。先在 Chasing 小节后插入时序图。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 16, "offset": 207}`

继续在 Chasing 小节后插入时序图，更契合这类"按时间顺序的多副本交互"场景。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "- **安全性论证**：在 [T, T+t] 内，仅当两个已写副本的 SSD 同时损坏且 client 内存副本也失败/集群断电才会丢数据；鉴于 SSD 年故障率（~1.5%）与服务器年停机率（<2%）相近，其丢数据概率≈三副本全写成功时的概率。**Pangu 部署 chasing 十余年未因它丢过数据。**\n\n**② Non-stop write（不停写）——  ...`

继续补 RDCA 数据路径对比图。先看该小节上下文。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": "14\">\n<parameter name=\"offset\">309"}`

## 用户

> [工具报错] <tool_use_error>InputValidationError: Read failed due to the following issue:
The parameter `limit` type is expected as `number` but provided as `string`</tool_use_error>

## Claude Code

继续补 RDCA 数据路径对比图。先读该小节的准确上下文。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 16, "offset": 309}`

继续补 RDCA 数据路径对比图。先看 RDCA 小节具体内容。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 16, "offset": 288}`

继续补 RDCA 数据路径对比图。先读 RDCA 小节完整内容。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 15, "offset": 325}`

继续补 RDCA 数据路径对比图（内核/传统路径 vs RDCA 直达 cache），插在 RDCA 要点之后。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "  - 基于 Intel DDIO 在商用硬件上实现。实测：每机占用 **12 MB LLC（约总量 20%）**，平均内存带宽消耗 **↓~89%**、网络吞吐 **↑9%**；对非存储负载也有效（延迟敏感 HPC 集合通信平均延迟最多 ↓35.1%）。**2022 年底在 Pangu 全量上线。**\n\n### 4.4 CPU 瓶颈（§4.3）", "new_s ...`

继续补最后一张图：NETPSN 六阶段演进（这是典型的递进流程），放在 §4.5 的表格后。先定位。

> [调用工具 `Bash`] `{"command": "grep -n \"这条曲线清晰\\|### 4.5\\|NETPSN）\\| 6.1x\\b\\|graph TB\" Pangu架构深度分析.md | head", "description": "定位 NETPSN 表格和架构图位置"}`

继续补最后一张图：NETPSN 六阶段递进流程图，插在该结论句之后。

> [调用工具 `Read`] `{"file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "limit": 4, "offset": 381}`

继续插入最后一张图：NETPSN 六阶段递进流程图。

> [调用工具 `Edit`] `{"replace_all": false, "file_path": "/Users/lyp/Dev/bigdata-tech-talk/papers/pangu/Pangu架构深度分析.md", "old_string": "这条曲线清晰展示了\"**每打通一个瓶颈，下一个瓶颈就浮现**\"的系统工程规律。\n\n---", "new_string": "```mermaid\nflowchart LR\n    S1[\"① 基线<br/>2×25G + 4T SSD<br/>NETPSN 1.0\"]\n    S2[\"② 100G 网络<br/>PCIe gen3 + 8T SSD ...`

图表已全部按 mermaid-diagram skill 规范重绘完成。我快速核对一下所有 mermaid 代码块的完整性。

> [调用工具 `Bash`] `{"command": "f=Pangu架构深度分析.md\necho \"mermaid 开栏数: $(grep -c '```mermaid' $f)\"\necho \"代码块总栏数(应为偶数): $(grep -c '^```' $f)\"\necho \"\"\necho \"--- 各 mermaid 图类型 ---\"\ngrep -A1 '```mermaid' $f | grep -E 'flowchart|sequenceDiagram|graph|classDiagram|stateDiagram|erDiagram'", "description": "统计并校验 me ...`

全部图表已按 mermaid-diagram skill 规范重绘并校验通过——文档里现有 7 张 Mermaid 图，代码块围栏成对闭合（14 条，7 对），图类型按 skill 的选型原则各就各位。

更新后的 [Pangu架构深度分析.md](papers/pangu/Pangu架构深度分析.md) 包含这几张图：

- **两阶段演进流程图**（`flowchart LR`）——1.0 → 2.0 阶段一 → 阶段二，箭头上标注每次跃迁的驱动力。
- **整体架构图**（`graph TB`）——三层结构 + Core 的三个角色，这张是原有的、本就符合 skill 的架构图范式，保留。
- **自包含 Chunk 布局图**（`flowchart TB`）——Sector Unit 的 Data/Padding/Footer 结构，Footer 自带元数据，用配色区分数据块与元数据。
- **Chasing 写入时序图**（`sequenceDiagram`）——这是改造的重点：MinCopy/MaxCopy 提前确认的多副本交互天然是时间序，用时序图比流程图更贴切，含 `par` 并行写和 `alt` 三分支（成功释放/重试/seal 补副本）。
- **EBS 流量放大流程图**（`flowchart LR`）——a→b1→c1→d1 的文件完整生命周期与 6.375x 累计放大比，前端/后台流量用配色区分。
- **RDCA 数据路径对比图**（`flowchart LR`）——传统"过主机内存"路径 vs RDCA"直达 LLC"路径并排对比，标红内存争抢瓶颈、标绿 LLC 缓冲池。
- **NETPSN 六阶段演进图**（`flowchart LR`）——①到⑥递进，箭头标注每一步暴露的下一个瓶颈，呼应"每打通一层下一层就浮现"的主旨。

选型依据 skill 的 Step 1：多副本按时间顺序的交互用时序图，其余流程/生命周期/递进关系用 flowchart，系统分层用 graph 架构图。原先文档里的 ASCII 画框图（Chunk 布局、流量放大）已全部替换掉。

要预览效果，可以把任一 ` ```mermaid ` 代码块贴到 https://mermaid.live ，或直接在支持 Mermaid 的 Markdown 预览里打开该文档。如果你接下来要发布到 Confluence，我可以用对应的 skill 把这些 Mermaid 图渲染成附件再上传。

## 用户

* 数据捎带（data piggybacking）省 1 个 RTT：借鉴 QUIC/HTTP3，client 从 Master 拿到 chunk 地址后，把"chunk 创建请求 + 待写数据"合并成一个请求发给 chunkserver，省掉一个 RTT 的写延迟。

中为什么能实现 chunk 创建请求 + 待写数据 合并，pangu 中元数据时保留在 master 还是 chunkserver

## Claude Code

这是个理解机制的好问题。先直接回答你的第二问，因为它是第一问的前提。

## Pangu 的元数据分两层，分别放在不同角色

论文里"元数据"其实指两类东西，存放位置不同：

**位置/逻辑元数据 → 放在 Master。** 这是 Master 的两个服务管的：namespace service 管目录树和命名空间，stream meta service 管"文件→chunk 的映射"，也就是**chunk 分配到哪个 chunkserver、chunk ID 是什么**。Master 用 Raft 保证这层元数据的一致性，它是 chunk 归属和位置的权威。

**chunk 自身的物理元数据 → 放在 Chunkserver。** 这就是 §3.1.3 自包含布局里每个 chunk 的 footer：chunk ID、length、CRC。它跟数据一起写在存储介质上，chunkserver 内存里也留一份并周期性 checkpoint，故障时靠它自愈。

所以不是"二选一"，而是 Master 掌握 chunk 的**身份和位置**，chunkserver 掌握 chunk 的**内容和校验**。

## 为什么"创建 chunk + 写数据"能合并成一个请求

关键是看清这个被合并的请求是**发给 chunkserver 的，不是发给 Master 的**。论文原文（§3.1.4）：client 先从 Master 取到 chunk 地址（`retrieves the chunk address from the masters`），**然后**才把 chunk 创建请求和待写数据合并成一个请求发给 chunkserver。

也就是说这里有两个不同的"创建"动作，别混淆：

1. 向 **Master** 申请一个 chunk（分配、拿到 chunk ID 和它该落在哪个 chunkserver）——这步是元数据操作，已经先完成了。
2. 向 **Chunkserver** 请求在它本地介质上真正建立这个 chunk 文件——传统做法是 client 先发"创建/打开 chunk"等 chunkserver 确认（第 1 个 RTT），再发数据（第 2 个 RTT）。

data piggybacking 省掉的，是 **client↔chunkserver 之间"先建后写"的那个 RTT**，跟 Master 无关。

它之所以能合并，靠三个前提同时成立：

- **append-only 语义 + 自包含布局**：chunk 的元数据（footer）本来就是跟数据一起落盘的，一次写操作同时完成"分配空间 + 写数据 + 写元数据"（§3.1.3 的"一次写入而非两次"）。chunk 的创建不需要先在别处登记、等回执、再写——chunkserver 收到"创建+数据"的合并请求后能一把落盘。
- **chunk 的身份已经由 Master 定好**：client 手里已经有 Master 给的 chunk ID 和目标 chunkserver，chunkserver 这步只是按指令在本地物化它，不需要再回 Master 确认，所以"创建"这个动作可以安全地和数据捆在一起发。
- **推测性 chunk 预取（speculative prefetching）配合**：Master 响应写请求时会返回比 client 请求更多的可用 chunk，client 往往**提前**就持有了可用 chunk 地址。于是真正要写时，连向 Master 要地址的往返也常常省了，直接对 chunkserver 发合并请求。

一句话概括：Master 事先把"这个 chunk 是谁、该放哪"定好了，而"把 chunk 建出来并写入第一笔数据"是 chunkserver 的纯本地操作且能一次落盘，所以这两件事没有先后依赖，可以塞进同一个请求，省下一个 RTT。

需要的话我可以在文档的 §3.1.4 那条下补一句话，澄清"合并的是发往 chunkserver 的请求、省的是 client↔chunkserver 的 RTT"，避免读者误以为是省了跟 Master 的往返。

## 用户

- **并行元数据处理**：Namespace 与 Stream 服务都并行化（借鉴 InfiniFS）；用哈希把高内聚元数据映射到不同元数据服务器；用支持**可预测目录 ID** 的新数据结构，让客户端能高效并行解析路径。
- **可变长大 Chunk**：选用大 chunk（减少元数据数量、减少频繁取 chunk 的 I/O 延迟、延长 SSD 寿命），但为避免碎片化，采用**可变长度**（1 MB ~ 2 GB）。例如 EBS 的 chunk 大小 P95 为 64 MB、P99 为 286.4 MB。既降碎片概率，又兼容 Pangu 1.0。
- **客户端缓存 chunk 信息**：每个 client 维护本地元数据缓存池（LRU）。缓存未命中、或命中但 chunkserver 通知其缓存已过期（如副本迁移）时，才向 Master 发新请求。
- **请求批处理（batching）**：client 把短时间内多个 chunk 信息请求聚合成一批发给 Master；Master 并行处理、聚合结果回传，client 再拆分分发给各应用。
- **推测性预取（speculative prefetching）**：贪心+概率式预取。读请求时 Master 额外返回相关及其它 chunk 的元数据；写请求时返回比请求更多的可用 chunk，使 client 遇到写异常时无需再请求即可切换 chunk。
- **数据捎带（data piggybacking）省 1 个 RTT**：借鉴 QUIC/HTTP3，client 从 Master 拿到 chunk 地址后，把"chunk 创建请求 + 待写数据"合并成一个请求发给 chunkserver，省掉一个 RTT 的写延迟。

pangu 中的 client 是不是像流量代理？

[Request interrupted by user]

- **并行元数据处理**：Namespace 与 Stream 服务都并行化（借鉴 InfiniFS）；用哈希把高内聚元数据映射到不同元数据服务器；用支持**可预测目录 ID** 的新数据结构，让客户端能高效并行解析路径。
- **可变长大 Chunk**：选用大 chunk（减少元数据数量、减少频繁取 chunk 的 I/O 延迟、延长 SSD 寿命），但为避免碎片化，采用**可变长度**（1 MB ~ 2 GB）。例如 EBS 的 chunk 大小 P95 为 64 MB、P99 为 286.4 MB。既降碎片概率，又兼容 Pangu 1.0。
- **客户端缓存 chunk 信息**：每个 client 维护本地元数据缓存池（LRU）。缓存未命中、或命中但 chunkserver 通知其缓存已过期（如副本迁移）时，才向 Master 发新请求。
- **请求批处理（batching）**：client 把短时间内多个 chunk 信息请求聚合成一批发给 Master；Master 并行处理、聚合结果回传，client 再拆分分发给各应用。
- **推测性预取（speculative prefetching）**：贪心+概率式预取。读请求时 Master 额外返回相关及其它 chunk 的元数据；写请求时返回比请求更多的可用 chunk，使 client 遇到写异常时无需再请求即可切换 chunk。
- **数据捎带（data piggybacking）省 1 个 RTT**：借鉴 QUIC/HTTP3，client 从 Master 拿到 chunk 地址后，把"chunk 创建请求 + 待写数据"合并成一个请求发给 chunkserver，省掉一个 RTT 的写延迟。

pangu 中的 client 是否是流量代理，还是直接嵌入在上层服务中

## Claude Code

直接回答：Pangu 的 client 不是一个独立的流量代理进程，而是以 **SDK（库）的形式嵌入进上层服务进程里**运行的。

论文 §2.1 说得很明确：客户端"向 Pangu 云存储服务（如 EBS、OSS）提供 SDK，负责接收来自这些服务的文件请求"。也就是说，EBS、OSS、NAS 这些服务在自己的进程里链接并调用 Pangu client 这个库，client 跟着上层服务一起部署、一起运行，而不是单独起一个进程、让流量先打到它再转发。所以它不是网络拓扑里旁路出来的那种 proxy/sidecar。

不过你会觉得它"像代理"是有道理的，因为从**数据流的职责**看，它确实干着数据面网关该干的活：

- 向下它直接和 chunkserver 收发数据，自己做副本分发、EC 编解码、压缩；
- 它持有并执行复制协议/EC 协议，做重试（backup read）、探测、黑名单、chasing 这些 SLA 逻辑；
- 它缓存 chunk 元数据、向 Master 批量取元数据。

这些本来可能由一个中间层来做，Pangu 把它们全塞进了 client，这就是论文反复强调的"**heavyweight client（重型客户端）**"。它和 GFS 的 thin client + chunkserver 转发那种模式相反，走的是 Tectonic / Colossus 那一派——把智能放在客户端，让 Master 只管元数据、chunkserver 只管存储。

所以准确的说法是：**它是嵌入在上层服务中的 in-process 胖客户端库，承担了数据面代理的职责，但不是一个独立的代理进程。** 区别的实际意义在于——数据路径上没有多一跳独立代理带来的额外网络延迟和部署单元，client 直连 chunkserver，这正是它能做到 100µs 级延迟的前提之一。

有一个边界要说清楚：这里的"上层服务"指的是 EBS、OSS 这些存储服务的**后端**。终端用户的虚拟机或应用并不直接链接 Pangu client——比如 EBS 自己还有 BlockClient/BlockServer 这套前端，Pangu client 嵌在 EBS 的持久化后端里。换句话说，Pangu client 是"存储服务访问 Pangu Core 的入口库"，不是"终端业务访问存储的入口"。
