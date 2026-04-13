#!/bin/bash
# restore-opsx-commands.sh
#
# 如果 .claude/settings.json 中的 hooks 因为某种原因被清空，
# 用本脚本将完整 hooks 配置恢复回去。
#
# 使用方式：
#   bash scripts/restore-opsx-commands.sh

set -e

SETTINGS_FILE=".claude/settings.json"

if [ ! -f "$SETTINGS_FILE" ]; then
  echo "错误：找不到 $SETTINGS_FILE"
  exit 1
fi

echo "正在恢复 hooks 配置到 $SETTINGS_FILE ..."

python3 - <<'EOF'
import json

with open('.claude/settings.json', 'r') as f:
    s = json.load(f)

s['hooks'] = {
    "PreToolUse": [
        {
            "matcher": "Write|Edit|MultiEdit",
            "hooks": [
                {
                    "type": "command",
                    "command": "python3 .claude/hooks/guard_write.py"
                },
                {
                    "type": "command",
                    "command": "python3 .claude/hooks/tiered_permission.py"
                }
            ]
        },
        {
            "matcher": "Bash",
            "hooks": [
                {
                    "type": "command",
                    "command": "python3 .claude/hooks/ensure_change_context.py"
                }
            ]
        }
    ],
    "PostToolUse": [
        {
            "matcher": "Write|Edit|MultiEdit",
            "hooks": [
                {
                    "type": "command",
                    "command": "bash .claude/hooks/run_checks.sh"
                }
            ]
        },
        {
            "matcher": "Bash",
            "hooks": [
                {
                    "type": "command",
                    "command": "python3 .claude/hooks/update_memory.py"
                }
            ]
        }
    ]
}

with open('.claude/settings.json', 'w') as f:
    json.dump(s, f, indent=2, ensure_ascii=False)

print("✅ Hooks 配置已恢复。")
EOF
