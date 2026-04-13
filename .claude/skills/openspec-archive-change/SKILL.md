---
name: openspec-archive-change
description: 归档已完成的变更。当用户想在实现完成后归档变更时使用。
license: MIT
compatibility: Requires openspec CLI.
metadata:
  author: openspec
  version: "1.0"
  generatedBy: "1.2.0"
---

归档已完成的 OpenSpec 变更。

**输入**：可选地指定变更名称。如果省略，从对话上下文推断。如果不明确，必须提示用户选择。

**前置条件（归档前建议完成）**

1. `/opsx:verify` — 验证实现与 OpenSpec 工件一致
2. `/prepare-review` — 生成 PR 摘要
3. `/nextjs-architecture-review` — 分层架构检查
4. `/sql-risk-review` — Prisma / SQL 风险检查
5. `@reviewer` — 只读代码审查

**执行步骤**

1. **如果未提供变更名称，提示选择**

   运行 `openspec list --json`，使用 **AskUserQuestion 工具** 让用户选择。**重要**：不要猜测或自动选择。

2. **检查工件完成状态**

   运行 `openspec status --change "<name>" --json`，如有未完成工件显示警告并询问确认。

3. **检查任务完成状态**

   读取 `tasks.md`，统计未完成任务，如有则显示警告并询问确认。

4. **评估规范同步状态**

   检查 `openspec/changes/<name>/specs/` 是否有 delta specs，如有则提示同步。

5. **执行归档**

   ```bash
   mkdir -p openspec/changes/archive
   mv openspec/changes/<name> openspec/changes/archive/YYYY-MM-DD-<name>
   ```

6. **展示摘要**

**成功归档的输出格式**

```
## 归档完成

**变更：** <change-name>
**Schema：** <schema-name>
**归档位置：** openspec/changes/archive/YYYY-MM-DD-<name>/
**规范：** ✓ 已同步到主规范

所有工件已完成。所有任务已完成。
```

**护栏规则**
- 未提供变更名称时，始终提示用户选择
- 不因警告阻止归档——只告知并确认
- 移动到归档时保留 `.openspec.yaml`
