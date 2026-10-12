# bigdata-tech-talk

大数据存储方向技术分享的资料库，统一归集了 2021–2026 年顶会与大厂的存储论文及中文总结，供准备 tech talk 时检索和引用。

## 快速入口

- **[docs/总索引.md](docs/总索引.md)** — 全部论文的统一索引，按会议 / 公司 / 年份分类，每篇带摘要节选和 PDF 链接。推荐从这里开始。

## 目录结构

```
papers/          论文 PDF（共 341 篇）
  usenix/
    FAST/{2021..2026}/   FAST 存储顶会全量 186 篇
    OSDI/ NSDI/ ATC/     系统/网络顶会存储相关 88 篇
  vendor/        大厂策展 45 篇（国内 / 海外，按公司）
  pangu/         阿里云 Pangu 存储生态 22 篇（01..04 分主题）
metadata/        各集合的原始清单与摘要（TSV / JSON）
  usenix/ usenix-fast/ vendor/ pangu/
  build_index.py  由摘要重建 docs/总索引.md 的脚本
docs/            中文汇总与总索引
```

## 四套来源说明

本库由四套独立策展资料合并而成，彼此的 FAST 论文存在交叉。为保留各自的分类视角（会议视角 / 公司视角 / Pangu 生态视角），各集合各自成册，未做去重：

| 集合 | 篇数 | 视角 |
| --- | ---: | --- |
| USENIX FAST | 186 | 存储顶会全量 |
| USENIX OSDI/NSDI/ATC | 88 | 系统/网络顶会存储相关 |
| vendor（顶会大厂） | 45 | 按公司核验的代表作 |
| Pangu 存储生态 | 22 | 阿里云 Pangu 及周边 |

物理 PDF 共 341 篇；索引覆盖的唯一会议论文为 274 篇（FAST 186 + OSDI/NSDI/ATC 88），vendor 与 pangu 多与其交叉。

## 中文汇总文档

`docs/` 下保留了各来源原有的中文逐篇总结，可配合总索引深度阅读：

- [USENIX存储论文中文逐篇总结-2021-2026.md](docs/USENIX存储论文中文逐篇总结-2021-2026.md)
- [新增OSDI-NSDI-ATC-论文中文总结.md](docs/新增OSDI-NSDI-ATC-论文中文总结.md)
- [新增OSDI-NSDI-ATC-论文内容概览.md](docs/新增OSDI-NSDI-ATC-论文内容概览.md)
- [Pangu存储生态论文汇总.md](docs/Pangu存储生态论文汇总.md)
- [顶会大厂-论文内容总结.md](docs/顶会大厂-论文内容总结.md)

## 重建索引

摘要数据更新后，重新生成总索引：

```bash
python3 -I metadata/build_index.py
```
