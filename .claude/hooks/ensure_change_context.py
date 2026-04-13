#!/usr/bin/env python3
"""
ensure_change_context.py — 上下文变更保护 Hook

在 Claude 执行高风险 Bash 命令前触发，检查是否存在活跃的 OpenSpec change。
如果没有活跃 change，对高风险命令输出警告（ask 模式，不强制阻塞）。
"""

import sys
import json
import os

# 高风险命令关键词（包含这些词的 Bash 命令需要检查 change 上下文）
HIGH_RISK_KEYWORDS = [
    "npx prisma migrate dev",
    "npx prisma db push",
    "git commit",
    "git merge",
    "npm run build",
]

# 纯安全命令（这些命令始终放行，不做检查）
SAFE_COMMANDS = [
    "git status",
    "git diff",
    "git log",
    "git show",
    "git branch",
    "npm run type-check",
    "npm run lint",
    "npm test",
    "npx prisma generate",
    "npx prisma migrate status",
    "npx prisma studio",
    "npx prisma validate",
    "npx prisma format",
]


def has_active_change() -> bool:
    changes_dir = "openspec/changes"
    if not os.path.isdir(changes_dir):
        return False

    for entry in os.listdir(changes_dir):
        if entry == "archive":
            continue
        full_path = os.path.join(changes_dir, entry)
        if os.path.isdir(full_path):
            has_proposal = os.path.exists(os.path.join(full_path, "proposal.md"))
            has_tasks = os.path.exists(os.path.join(full_path, "tasks.md"))
            if has_proposal or has_tasks:
                return True

    return False


def is_safe_command(command: str) -> bool:
    for safe in SAFE_COMMANDS:
        if command.strip().startswith(safe):
            return True
    return False


def is_high_risk_command(command: str) -> bool:
    for keyword in HIGH_RISK_KEYWORDS:
        if keyword in command:
            return True
    return False


def main():
    try:
        input_data = json.loads(sys.stdin.read())
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    command = input_data.get("command", "")

    if not command:
        sys.exit(0)

    if is_safe_command(command):
        sys.exit(0)

    if not is_high_risk_command(command):
        sys.exit(0)

    if not has_active_change():
        print(
            f"⚠️  [ensure_change_context] 检测到高风险命令，但当前没有活跃的 OpenSpec change。\n"
            f"\n"
            f"命令：{command}\n"
            f"\n"
            f"建议流程：\n"
            f"  1. 先执行 /opsx:propose 创建变更工件\n"
            f"  2. 审核 proposal.md / design.md / tasks.md\n"
            f"  3. 再执行 /opsx:apply 进行开发\n"
            f"\n"
            f"如果当前操作确实是计划内的，请确认后继续。\n",
            file=sys.stderr
        )
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
