---
name: openspec-apply-change
description: 实现 OpenSpec 变更中的任务。当用户想开始实现、继续实现或逐步完成任务时使用。
license: MIT
compatibility: Requires openspec CLI.
metadata:
  author: openspec
  version: "1.0"
  generatedBy: "1.2.0"
---

按照 OpenSpec 变更的任务清单执行代码实现。

**输入**：可选地指定变更名称。如果省略，从对话上下文推断。如果不明确，必须提示用户选择。

**执行步骤**

1. **确定要操作的变更**

   如果只有一个活跃变更，自动选择。如果不明确，运行 `openspec list --json`，使用 **AskUserQuestion 工具** 让用户选择。

2. **读取项目上下文（必须）**

   实现前先读取：
   - `docs/architecture/implicit-contracts.md` — 了解隐性约定，避免实现踩坑
   - `docs/architecture/index.md` — 确认分层规范

3. **检查状态**
   ```bash
   openspec status --change "<name>" --json
   ```

4. **获取实现指令**
   ```bash
   openspec instructions apply --change "<name>" --json
   ```

5. **读取上下文文件**（来自 apply 指令输出的 `contextFiles`）

6. **实现任务（循环直到完成或阻塞）**

   对每个待处理任务：
   - 声明当前处理的任务
   - 进行代码变更，保持变更最小化
   - 完成后立即标记：`- [ ]` → `- [x]`
   - 继续下一个任务

   **每完成一个里程碑后**（数据库层完成、Service 层完成等）：
   - 执行类型检查：`npm run type-check`
   - 确认通过后再继续下一阶段

   **遇到以下情况时暂停：**
   - 任务不明确 → 询问澄清
   - 发现设计问题 → 建议更新工件
   - 与 `implicit-contracts.md` 约定冲突 → 停下来确认

7. **完成后展示状态并建议后续步骤**

   全部完成：建议依次执行 `/prepare-review` → `/nextjs-architecture-review` → `/sql-risk-review` → `@reviewer` → `/opsx:verify` → `/opsx:archive`

**Next.js 分层实现顺序**

按以下顺序实现，每层完成后执行类型检查：
1. **数据库层**：Prisma schema 变更 → `npx prisma migrate dev`
2. **数据访问层**：Repository 函数（`src/server/repositories/`）
3. **业务逻辑层**：Service 函数（`src/server/services/`）
4. **API 层**：Route Handler（`src/app/api/`）或 Server Action
5. **UI 层**：React 组件（`src/components/`）、页面（`src/app/`）
6. **测试**：Vitest 单元测试、Playwright E2E 测试

**护栏规则**
- 持续执行任务，直到全部完成或遇到阻塞
- 开始前必须读取上下文文件和 `implicit-contracts.md`
- 任务不明确时，暂停询问，不要猜测实现
- 代码变更保持最小化，限定在每个任务范围内
- 完成每个任务后立即更新任务复选框
