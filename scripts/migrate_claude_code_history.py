#!/usr/bin/env python3
"""把 Claude Code 的 jsonl 会话导出为可读 Markdown。

用法:
    python3 scripts/migrate_claude_code_history.py [--src DIR] [--out DIR]
"""
import argparse
import json
import os
import re
from datetime import datetime

DEFAULT_SRC = os.path.expanduser(
    "~/.claude/projects/-Users-lyp-Dev-bigdata-tech-talk"
)


def text_of(message):
    """从 message.content 中提取 text 块。"""
    content = message.get("content")
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = []
    for block in content:
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        if kind == "text":
            parts.append(block.get("text", ""))
        elif kind == "tool_use":
            name = block.get("name", "tool")
            raw = json.dumps(block.get("input", {}), ensure_ascii=False)
            if len(raw) > 300:
                raw = raw[:300] + " ..."
            parts.append(f"> [调用工具 `{name}`] `{raw}`")
        elif kind == "tool_result":
            # 工具结果体积大，仅保留错误信息
            if block.get("is_error"):
                body = block.get("content")
                if isinstance(body, list):
                    body = " ".join(
                        b.get("text", "") for b in body if isinstance(b, dict)
                    )
                parts.append(f"> [工具报错] {str(body)[:500]}")
    return "\n\n".join(p for p in parts if p and p.strip())


def load_session(path):
    records = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC)
    ap.add_argument("--out", default="docs/claude-code-history")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sessions = []
    for name in os.listdir(args.src):
        if not name.endswith(".jsonl"):
            continue
        sid = name[:-6]
        path = os.path.join(args.src, name)
        records = load_session(path)
        title_path = os.path.join(args.src, sid, "custom-title.json")
        title = sid
        if os.path.exists(title_path):
            try:
                title = json.load(open(title_path, encoding="utf-8")).get(
                    "customTitle", sid
                )
            except Exception:
                pass
        stamps = [r.get("timestamp") for r in records if r.get("timestamp")]
        sessions.append(
            {
                "id": sid,
                "title": title,
                "records": records,
                "start": min(stamps) if stamps else "",
                "end": max(stamps) if stamps else "",
            }
        )

    sessions.sort(key=lambda s: s["start"])
    index_lines = ["# Claude Code 会话归档", ""]
    index_lines.append(
        f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}；"
        f"共 {len(sessions)} 个会话。原始数据位于 "
        "`~/.claude/projects/-Users-lyp-Dev-bigdata-tech-talk`。"
    )
    index_lines.append("")

    for idx, s in enumerate(sessions, 1):
        safe = re.sub(r"[^\w\u4e00-\u9fff.-]+", "-", s["title"]).strip("-")
        filename = f"{idx:02d}-{safe or s['id'][:8]}.md"
        out_path = os.path.join(args.out, filename)

        lines = [
            f"# {s['title']}",
            "",
            f"- 会话 ID：`{s['id']}`",
            f"- 时间范围：{s['start']} ~ {s['end']}",
            "",
            "---",
            "",
        ]
        # 按说话人合并连续消息，避免一次回复被工具调用切碎
        merged = []
        for rec in s["records"]:
            kind = rec.get("type")
            if kind not in ("user", "assistant"):
                continue
            message = rec.get("message") or {}
            if message.get("role") != kind:
                continue
            body = text_of(message).strip()
            if not body:
                continue
            # 过滤系统注入内容
            if kind == "user" and body.startswith(("<", "Caveat:")):
                continue
            who = "用户" if kind == "user" else "Claude Code"
            if merged and merged[-1][0] == who:
                merged[-1][1].append(body)
            else:
                merged.append((who, [body]))

        turns = 0
        for who, bodies in merged:
            lines.append(f"## {who}")
            lines.append("")
            lines.append("\n\n".join(bodies))
            lines.append("")
            turns += 1

        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines).rstrip() + "\n")

        index_lines.append(
            f"- [{s['title']}]({filename}) — {s['start'][:16].replace('T', ' ')}，"
            f"{turns} 段对话"
        )
        print(f"wrote {out_path} ({turns} turns)")

    with open(os.path.join(args.out, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(index_lines) + "\n")
    print(f"wrote {os.path.join(args.out, 'README.md')}")


if __name__ == "__main__":
    main()
