#!/bin/bash
# run_checks.sh — 代码写入后自动检查 Hook
#
# 在 Claude 写入/编辑 TypeScript/TSX 文件后自动触发，执行类型检查。
# 文档类文件（.md、.json 配置、.prisma）跳过类型检查。

set -e

# 从 stdin 读取 hook 输入（JSON 格式）
INPUT=$(cat)

# 解析目标文件路径
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('file_path',''))" 2>/dev/null || echo "")

if [ -z "$FILE_PATH" ]; then
    exit 0
fi

# 只对 TypeScript / TSX 文件触发类型检查
if [[ "$FILE_PATH" != *.ts && "$FILE_PATH" != *.tsx ]]; then
    exit 0
fi

# 排除测试配置文件和声明文件（不影响运行时类型）
if [[ "$FILE_PATH" == *.d.ts ]]; then
    exit 0
fi

# 检查 package.json 是否存在（确认是 Node.js 项目）
if [ ! -f "package.json" ]; then
    exit 0
fi

echo "🔍 [run_checks] 检测到 TypeScript 文件变更，执行类型检查..."
echo "   文件：$FILE_PATH"

# 执行类型检查（不编译输出，只验证类型）
if npm run type-check 2>&1; then
    echo "✅ [run_checks] 类型检查通过"
else
    echo "❌ [run_checks] 类型检查失败，请检查代码后重试" >&2
    exit 1
fi

exit 0
