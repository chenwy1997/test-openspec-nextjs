---
name: "OPSX: Archive"
description: 归档已完成的变更
category: Workflow
tags: [workflow, archive, experimental]
---

归档已完成的 OpenSpec 变更。

**输入**：可选地在 `/opsx:archive` 后指定变更名称（如 `/opsx:archive add-auth`）。如果省略，从对话上下文推断。如果不明确，必须提示用户选择。

**前置条件（归档前建议完成）**

建议在归档前依次完成以下审查步骤：
1. `/opsx:verify` — 验证实现与 OpenSpec 工件一致
2. `/prepare-review` — 生成 PR 摘要
3. `/nextjs-architecture-review` — 分层架构检查
4. `/sql-risk-review` — Prisma / SQL 风险检查
5. `@reviewer` — 只读代码审查

**执行步骤**

1. **如果未提供变更名称，提示选择**

   运行 `openspec list --json` 获取可用变更。使用 **AskUserQuestion 工具** 让用户选择。

   只显示活跃变更（未归档的）。

   **重要**：不要猜测或自动选择变更，必须让用户确认。

2. **检查工件完成状态**

   运行 `openspec status --change "<name>" --json` 检查工件完成情况。

   **如果有未完成的工件：**
   - 显示警告，列出未完成的工件
   - 提示用户确认是否继续
   - 用户确认后继续

3. **检查任务完成状态**

   读取 tasks 文件（通常是 `tasks.md`）检查未完成的任务。

   **如果发现未完成任务：**
   - 显示警告，说明未完成任务数量
   - 提示用户确认是否继续
   - 用户确认后继续

4. **评估规范同步状态**

   检查 `openspec/changes/<name>/specs/` 是否有 delta specs。如果没有，跳过同步提示直接继续。

5. **执行归档**

   如果不存在，先创建归档目录：
   ```bash
   mkdir -p openspec/changes/archive
   ```

   使用当前日期生成目标名称：`YYYY-MM-DD-<change-name>`

   ```bash
   mv openspec/changes/<name> openspec/changes/archive/YYYY-MM-DD-<name>
   ```

6. **展示摘要**

   显示归档完成摘要，包括：
   - 变更名称和归档位置
   - 规范同步状态
   - 下一步建议（提交 PR 等）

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
- 显示发生了什么的清晰摘要
