---
name: "OPSX: Apply"
description: 按任务清单实现 OpenSpec 变更（实验性）
category: Workflow
tags: [workflow, artifacts, experimental]
---

按照 OpenSpec 变更的任务清单执行代码实现。

**输入**：可选地在命令后指定变更名称（如 `/opsx:apply add-auth`）。如果省略，从对话上下文推断。如果不明确，必须提示用户选择。

**执行步骤**

1. **确定要操作的变更**

   如果提供了名称，直接使用。否则：
   - 从对话上下文推断用户提到的变更
   - 如果只有一个活跃变更，自动选择
   - 如果不明确，运行 `openspec list --json` 获取可用变更，使用 **AskUserQuestion 工具** 让用户选择

   始终声明："使用变更：<name>"，并说明如何覆盖（如 `/opsx:apply <other>`）。

2. **读取项目上下文（必须）**

   实现前先读取：
   - `docs/architecture/implicit-contracts.md` — 了解隐性约定，避免实现踩坑
   - `docs/architecture/index.md` — 确认分层规范

3. **检查状态以了解 schema**
   ```bash
   openspec status --change "<name>" --json
   ```

4. **获取实现指令**
   ```bash
   openspec instructions apply --change "<name>" --json
   ```

5. **读取上下文文件**

   读取实现指令输出中 `contextFiles` 列出的文件。

6. **展示当前进度**

7. **实现任务（循环直到完成或阻塞）**

   对每个待处理任务：
   - 声明当前处理的任务
   - 进行代码变更
   - 保持变更最小化，聚焦于当前任务范围
   - 完成后立即在 tasks 文件中标记：`- [ ]` → `- [x]`
   - 继续下一个任务

   **每完成一个里程碑后**（数据库层完成、Service 层完成等）：
   - 执行类型检查：`npm run type-check`
   - 确认通过后再继续下一阶段

   **遇到以下情况时暂停：**
   - 任务不明确 → 询问澄清
   - 实现过程中发现设计问题 → 建议更新工件
   - 与 `implicit-contracts.md` 中的约定冲突 → 停下来确认
   - 遇到错误或阻塞 → 报告并等待指引

8. **完成或暂停时展示状态**

   如果全部完成：建议依次执行 `/prepare-review` → `/nextjs-architecture-review` → `/sql-risk-review` → `@reviewer` → `/opsx:verify` → `/opsx:archive`

**实现过程中的输出格式**

```
## 实现中：<change-name>（schema: <schema-name>）

正在处理任务 3/7：<任务描述>
[...实现中...]
✓ 任务完成
```

**全部完成时的输出格式**

```
## 实现完成

**变更：** <change-name>
**Schema：** <schema-name>
**进度：** 7/7 个任务全部完成 ✓

所有任务已完成！建议按以下顺序进行审查：
1. /prepare-review              — 生成 PR 摘要
2. /nextjs-architecture-review  — 分层架构检查
3. /sql-risk-review             — Prisma / SQL 风险检查
4. @reviewer                    — 只读代码审查
5. /opsx:verify                 — 验证实现与工件一致性
6. /opsx:archive                — 归档本次变更
```

**Next.js 分层实现顺序**

按以下顺序实现，每层完成后执行类型检查：
1. **数据库层**：Prisma schema 变更 → `npx prisma migrate dev`
2. **数据访问层**：Repository 函数（封装 Prisma 操作）
3. **业务逻辑层**：Service 函数
4. **API 层**：Route Handler 或 Server Action
5. **UI 层**：React 组件、页面
6. **测试**：Vitest 单元测试、Playwright E2E 测试

**护栏规则**
- 持续执行任务，直到全部完成或遇到阻塞
- 开始前必须读取上下文文件和 `implicit-contracts.md`
- 任务不明确时，暂停询问，不要猜测实现
- 代码变更保持最小化，限定在每个任务范围内
- 完成每个任务后立即更新任务复选框
- 遇到错误、阻塞或需求不明确时暂停，不要猜测
