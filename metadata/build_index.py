#!/usr/bin/env python3
"""汇总四套论文资料，生成统一总索引 docs/总索引.md。

映射每条摘要到项目内真实 PDF 相对路径，缺失则报告。
"""
import json
import csv
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rel(p):
    return os.path.relpath(p, ROOT)


def exists(relpath):
    return os.path.isfile(os.path.join(ROOT, relpath))


def snippet(text, n=240):
    if not text:
        return ""
    text = " ".join(text.split())
    return text[:n] + ("…" if len(text) > n else "")


missing = []


def load_json(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


# ---------- USENIX FAST (186 条, 2021-2026 全量) ----------
fast = load_json("metadata/usenix-fast/fast-2021-2026-abstracts/ABSTRACTS.json")
fast_rows = []
for e in fast:
    rp = f"papers/usenix/FAST/{e['year']}/{e['filename']}"
    if not exists(rp):
        missing.append(("FAST", rp))
    fast_rows.append({
        "year": str(e["year"]), "conf": "FAST", "title": e["title"],
        "pages": e.get("pages"), "abstract": e.get("abstract", ""), "path": rp,
    })

# ---------- USENIX OSDI/NSDI/ATC (88 条) ----------
usenix = load_json("metadata/usenix/STORAGE_ABSTRACTS.json")
usenix_rows = []
for e in usenix:
    # relative_path 形如 "ATC-2021-2026/2022/xxx.pdf" → "ATC/2022/xxx.pdf"
    relp = e["relative_path"]
    conf = relp.split("-", 1)[0]  # ATC / OSDI / NSDI
    tail = relp.split("/", 1)[1]  # 2022/xxx.pdf
    rp = f"papers/usenix/{conf}/{tail}"
    if not exists(rp):
        missing.append(("USENIX", rp))
    usenix_rows.append({
        "year": str(e["year"]), "conf": conf, "title": e["title"],
        "pages": e.get("pages"), "abstract": e.get("abstract", ""), "path": rp,
    })

# ---------- 顶会大厂 vendor (45 条) ----------
vendor = load_json("metadata/vendor/ABSTRACTS.json")
vendor_rows = []
for e in vendor:
    rp = f"papers/vendor/{e['region']}/{e['company']}/{e['filename']}"
    if not exists(rp):
        missing.append(("VENDOR", rp))
    vendor_rows.append({
        "region": e["region"], "company": e["company"], "conf": e["conference"],
        "title": e["title"], "pages": e.get("pages"),
        "abstract": e.get("abstract", ""), "path": rp,
    })

# ---------- Pangu (22 条, 从 TSV) ----------
pangu_rows = []
with open(os.path.join(ROOT, "metadata/pangu/论文清单.tsv"), encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        lp = r.get("local_path", "").strip()
        rp = ""
        if lp:
            # local_path 形如 .../Pangu存储生态论文/01_.../xxx.pdf
            idx = lp.find("Pangu存储生态论文/")
            if idx >= 0:
                sub = lp[idx + len("Pangu存储生态论文/"):]
                rp = f"papers/pangu/{sub}"
                if not exists(rp):
                    missing.append(("PANGU", rp))
                    rp = ""
        pangu_rows.append({
            "year": r.get("year", ""), "conf": r.get("conference", ""),
            "title": r.get("title", ""), "relation": r.get("relation", ""),
            "status": r.get("status", ""), "path": rp,
        })

# ---------- 生成总索引 ----------
out = []
w = out.append
w("# 大数据存储论文知识库 · 总索引\n")
w("> 覆盖 2021–2026 年顶会（FAST / OSDI / NSDI / ATC）与大厂存储方向论文，"
  "由四套原始策展资料统一归集。\n")
total_pdf = len(fast_rows) + len(usenix_rows)  # 唯一会议论文
w("## 规模概览\n")
w("| 集合 | 篇数 | 说明 |")
w("| --- | ---: | --- |")
w(f"| USENIX FAST (2021–2026) | {len(fast_rows)} | 存储顶会全量单篇 |")
w(f"| USENIX OSDI/NSDI/ATC | {len(usenix_rows)} | 系统/网络顶会存储相关 |")
w(f"| 大厂存储策展 (vendor) | {len(vendor_rows)} | 按公司核验的代表作，多与上面交叉 |")
w(f"| Pangu 存储生态 | {len(pangu_rows)} | 阿里云 Pangu 及周边，多与上面交叉 |")
w(f"\n项目内物理 PDF 共 **341** 篇（vendor / Pangu 与 USENIX 存在重复，为保留不同策展视角而各自成集）。\n")

w("## 目录\n")
w("- [一、USENIX FAST（按年）](#一usenix-fast按年)")
w("- [二、USENIX OSDI / NSDI / ATC（按会议与年）](#二usenix-osdi--nsdi--atc按会议与年)")
w("- [三、大厂存储策展（按公司）](#三大厂存储策展按公司)")
w("- [四、Pangu 存储生态](#四pangu-存储生态)\n")

# 一、FAST 按年
w("## 一、USENIX FAST（按年）\n")
by_year = defaultdict(list)
for r in fast_rows:
    by_year[r["year"]].append(r)
for y in sorted(by_year, reverse=True):
    rows = sorted(by_year[y], key=lambda x: x["title"].lower())
    w(f"### FAST {y}（{len(rows)} 篇）\n")
    for r in rows:
        pg = f"，{r['pages']}p" if r["pages"] else ""
        w(f"- [{r['title']}]({r['path']}){pg}")
        if r["abstract"]:
            w(f"  - {snippet(r['abstract'])}")
    w("")

# 二、OSDI/NSDI/ATC
w("## 二、USENIX OSDI / NSDI / ATC（按会议与年）\n")
by_conf = defaultdict(lambda: defaultdict(list))
for r in usenix_rows:
    by_conf[r["conf"]][r["year"]].append(r)
for conf in ["OSDI", "NSDI", "ATC"]:
    if conf not in by_conf:
        continue
    cnt = sum(len(v) for v in by_conf[conf].values())
    w(f"### {conf}（{cnt} 篇）\n")
    for y in sorted(by_conf[conf], reverse=True):
        rows = sorted(by_conf[conf][y], key=lambda x: x["title"].lower())
        w(f"#### {conf} {y}（{len(rows)} 篇）\n")
        for r in rows:
            pg = f"，{r['pages']}p" if r["pages"] else ""
            w(f"- [{r['title']}]({r['path']}){pg}")
            if r["abstract"]:
                w(f"  - {snippet(r['abstract'])}")
        w("")

# 三、vendor 按公司
w("## 三、大厂存储策展（按公司）\n")
by_comp = defaultdict(list)
for r in vendor_rows:
    by_comp[(r["region"], r["company"])].append(r)
for (region, comp) in sorted(by_comp, key=lambda x: (x[0], x[1])):
    rows = sorted(by_comp[(region, comp)], key=lambda x: x["conf"])
    w(f"### {region} / {comp}（{len(rows)} 篇）\n")
    for r in rows:
        pg = f"，{r['pages']}p" if r["pages"] else ""
        w(f"- `{r['conf']}` [{r['title']}]({r['path']}){pg}")
        if r["abstract"]:
            w(f"  - {snippet(r['abstract'])}")
    w("")

# 四、Pangu
w("## 四、Pangu 存储生态\n")
for r in pangu_rows:
    label = f"{r['conf']} {r['year']}".strip()
    if r["path"]:
        line = f"- `{label}` [{r['title']}]({r['path']})"
    else:
        line = f"- `{label}` {r['title']} _(未下载/付费墙)_"
    w(line)
    if r["relation"]:
        w(f"  - {r['relation']}")
w("")

with open(os.path.join(ROOT, "docs/总索引.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))

_text = "\n".join(out)
print(f"总索引已生成: docs/总索引.md ({len(_text)} 字符)")
print(f"FAST {len(fast_rows)} / USENIX {len(usenix_rows)} / vendor {len(vendor_rows)} / pangu {len(pangu_rows)}")
if missing:
    print(f"\n⚠ 缺失路径 {len(missing)} 条:")
    for tag, p in missing[:20]:
        print(f"  [{tag}] {p}")
else:
    print("\n✓ 全部摘要均映射到真实 PDF，无缺失")
