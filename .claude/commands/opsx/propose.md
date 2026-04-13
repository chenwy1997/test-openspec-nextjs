---
name: "OPSX: Propose"
description: 提案一个新变更 - 一步创建变更并生成所有工件
category: Workflow
tags: [workflow, artifacts, experimental]
---

提案一个新变更，一步完成变更创建和所有工件生成。

执行完成后将生成以下工件：
- `proposal.md`（做什么 & 为什么）
- `design.md`（怎么做，包括接口设计、数据库设计、核心逻辑）
- `tasks.md`（可执行的实现步骤清单）

工件生成完毕后，运行 `/opsx:apply` 开始实现。

---

**输入**：`/opsx:propose` 后面跟变更名（kebab-case），或者直接描述你要做什么。

**执行步骤**

1. **没有输入时，询问用户想做什么**

   使用 **AskUserQuestion 工具**（开放式提问，不预设选项）：
   > "你想做什么变更？请描述要构建或修复的内容。"

   根据描述推导出 kebab-case 名称（如"添加用户认证" → `add-user-auth`）。

   **重要**：没有弄清楚用户要做什么之前，不要继续执行。

2. **阅读项目上下文（必须）**

   在创建变更之前，先读取：
   - `docs/architecture/index.md` — 了解整体架构和分层规范
   - `docs/architecture/implicit-contracts.md` — 了解隐性约定，避免 proposal 阶段就踩坑
   - `openspec/specs/` — 了解当前系统规范（如果存在）

3. **创建变更目录**
   ```bash
   openspec new change "<name>"
   ```
   这会在 `openspec/changes/<name>/` 下创建带有 `.openspec.yaml` 的脚手架。

4. **获取工件构建顺序**
   ```bash
   openspec status --change "<name>" --json
   ```
   解析 JSON 获取：
   - `applyRequires`：实现前必须完成的工件 ID 列表
   - `artifacts`：所有工件及其状态和依赖关系

5. **按顺序创建工件，直到满足实现条件**

   使用 **TodoWrite 工具** 跟踪工件创建进度。

   对每个状态为 `ready` 的工件：
   - 获取生成指令：
     ```bash
     openspec instructions <artifact-id> --change "<name>" --json
     ```
   - 指令 JSON 包含 `context`（约束，不写入文件）、`rules`（约束，不写入文件）、`template`（结构模板）、`outputPath`、`dependencies`
   - 读取依赖工件，按 `template` 创建文件
   - 简短提示："已创建 <artifact-id>"

   每创建一个工件后重新运行 status，检查是否所有 `applyRequires` 均为 `done`。

6. **展示最终状态**
   ```bash
   openspec status --change "<name>"
   ```

**输出格式**

完成所有工件后，输出摘要：
- 变更名称和路径
- 已创建的工件列表及简要描述
- 就绪状态："所有工件已创建！可以开始实现了。"
- 提示："运行 `/opsx:apply` 开始实现。"

**工件创建规范**

- 遵循 `openspec instructions` 返回的 `instruction` 字段
- 用 `template` 作为输出文件结构，填充各章节
- `context` 和 `rules` 是对你的约束，**不要写入文件**，不要复制 `<context>`、`<rules>`、`<project_context>` 块

**Next.js 项目特有注意事项**

在生成 `design.md` 时，需额外关注：
- API 设计（Route Handler 路径、HTTP 方法、请求/响应结构）或 Server Action 设计
- Service 层核心业务逻辑（伪代码）
- 涉及的 Prisma schema 变更（新增模型/字段/索引）
- Server Component vs Client Component 边界
- 数据获取策略（SSR / SSG / ISR / Server Action）
- 是否与 `implicit-contracts.md` 中的隐性约定有冲突

在生成 `tasks.md` 时，建议按分层拆分任务：
1. 数据库层（Prisma schema + migration）
2. 数据访问层（Repository 函数）
3. 业务逻辑层（Service 函数）
4. API / Server Action 层（Route Handler 或 Server Action）
5. UI 层（React 组件、页面）
6. 测试（单元测试 + E2E 测试）

**护栏规则**
- 必须创建实现所需的所有工件
- 创建新工件前必须先读取依赖工件
- 上下文不明确时询问用户
- 如果同名变更已存在，询问用户是继续还是新建
- 写入每个工件后验证文件是否存在再继续
