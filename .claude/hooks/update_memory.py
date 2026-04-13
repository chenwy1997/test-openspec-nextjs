#!/usr/bin/env python3
"""
update_memory.py — MEMORY.md 跨会话记忆自动更新 Hook

在 PostToolUse 阶段监听 Bash 工具执行。
当检测到 openspec archive 相关命令完成后，自动从最新归档的 change 中
提取摘要并追加到 MEMORY.md，实现跨会话的项目知识积累。

触发条件：Bash 工具执行后，命令包含 "archive" 关键词
不触发条件：其他任何 Bash 命令
"""

import sys
import json
import os
import re
from datetime import date
from pathlib import Path


MEMORY_FILE = "MEMORY.md"
ARCHIVE_DIR = "openspec/changes/archive"

# MEMORY.md 中的占位符，用于定位插入点
PLACEHOLDER = "（暂无记录。随第一次 `/opsx:archive` 自动写入第一条。）"


def find_latest_archived_change() -> Path | None:
    archive_path = Path(ARCHIVE_DIR)
    if not archive_path.exists():
        return None

    archived = [d for d in archive_path.iterdir() if d.is_dir()]
    if not archived:
        return None

    archived.sort(key=lambda d: d.name, reverse=True)
    return archived[0]


def extract_proposal_summary(proposal_path: Path) -> str:
    if not proposal_path.exists():
        return "（未找到 proposal.md）"

    content = proposal_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    in_section = False
    summary_lines = []
    for line in lines:
        if re.match(r"^##\s+做什么", line):
            in_section = True
            continue
        if in_section:
            if line.startswith("## "):
                break
            if line.strip():
                summary_lines.append(line.strip())
            elif summary_lines:
                break

    return " ".join(summary_lines) if summary_lines else content.splitlines()[0].lstrip("# ").strip()


def extract_key_decisions(design_path: Path) -> str:
    if not design_path.exists():
        return "（未找到 design.md）"

    content = design_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    decisions = []
    for line in lines:
        if re.match(r"^##\s+", line) and len(decisions) < 3:
            title = line.lstrip("#").strip()
            if title and "design" not in title.lower():
                decisions.append(f"- {title}")

    return "\n".join(decisions) if decisions else "（详见 design.md）"


def already_recorded(change_name: str) -> bool:
    memory_path = Path(MEMORY_FILE)
    if not memory_path.exists():
        return False
    content = memory_path.read_text(encoding="utf-8")
    core_name = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", change_name)
    return core_name in content


def append_to_memory(change_dir: Path) -> bool:
    change_name = change_dir.name

    if already_recorded(change_name):
        return False

    summary = extract_proposal_summary(change_dir / "proposal.md")
    decisions = extract_key_decisions(change_dir / "design.md")

    date_match = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", change_name)
    if date_match:
        record_date = date_match.group(1)
        core_name = date_match.group(2)
    else:
        record_date = str(date.today())
        core_name = change_name

    record = (
        f"\n"
        f"## [{record_date}] {core_name}\n"
        f"\n"
        f"**变更摘要**：{summary}\n"
        f"\n"
        f"**关键决策**：\n"
        f"{decisions}\n"
        f"\n"
        f"**踩坑记录**：（归档时未记录，如有请手动补充）\n"
    )

    memory_path = Path(MEMORY_FILE)
    if not memory_path.exists():
        return False

    content = memory_path.read_text(encoding="utf-8")

    if PLACEHOLDER in content:
        content = content.replace(PLACEHOLDER, record.strip())
        memory_path.write_text(content, encoding="utf-8")
    else:
        with memory_path.open("a", encoding="utf-8") as f:
            f.write(record)

    return True


def main():
    try:
        input_data = json.loads(sys.stdin.read())
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_name = input_data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)

    command = input_data.get("tool_input", {}).get("command", "")
    if "archive" not in command.lower():
        sys.exit(0)

    latest = find_latest_archived_change()
    if not latest:
        sys.exit(0)

    written = append_to_memory(latest)
    if written:
        print(
            f"📝 [update_memory] 已将变更 '{latest.name}' 的摘要追加到 MEMORY.md",
            file=sys.stderr,
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
