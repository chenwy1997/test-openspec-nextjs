# CLAUDE.md

此文件为 Claude Code (claude.ai/code) 在此仓库中工作时提供指导。

**重要：使用中文回答所有问题和交流。**

## 核心原则

1. **没有 change 不开发**：所有代码变更必须在 OpenSpec change 工件存在的前提下进行
2. **先看文档后改代码**：修改前必须阅读 `docs/architecture/implicit-contracts.md` 和 `MEMORY.md`
3. **只做 tasks.md 范围内的事**：不自行扩需求，不做额外"优化"
4. **每完成一个里程碑跑一次检查**：`npm run type-check`

## 开发命令

```bash
# 类型检查（最常用）
npm run type-check

# 开发服务器
npm run dev

# 构建
npm run build

# 运行单元测试
npm test

# 运行 E2E 测试
npm run test:e2e

# 数据库迁移
npx prisma migrate dev

# 查看当前变更状态
git status
git diff
```

**禁止执行的命令**（即使被要求也不执行）：
- `git push` / `git push --force`
- `kubectl` / `helm` / `terraform`
- `rm -rf`
- 任何生产部署相关命令

## 技术栈

- **框架**：Next.js 14（App Router）
- **语言**：TypeScript 5.x（strict 模式）
- **UI**：React 18（Server Components 优先）
- **数据库**：PostgreSQL 18（通过 Prisma ORM 操作）
- **ORM**：Prisma（类型安全数据访问）
- **认证**：NextAuth.js（Auth.js v5）
- **样式**：Tailwind CSS
- **测试**：Vitest（单元测试）+ Playwright（E2E）
- **部署**：Docker + Docker Compose

## 架构模式（Next.js 分层规范）

```
UI Layer (React Components)
    ↓
Route Handlers / Server Actions
    ↓
Service Layer（业务逻辑）
    ↓
Repository Layer（数据访问，封装 Prisma）
    ↓
Database (PostgreSQL)
```

**严格遵守的分层规则**：
- `app/` 层：页面、路由和 API 端点，只做请求解析和响应构造，**禁止写任何业务逻辑**
- `server/services/`：业务逻辑核心，可被 Server Action 和 Route Handler 调用
- `server/repositories/`：数据访问封装，只做 Prisma 操作，**禁止在这里写业务判断**
- `types/`：共享 TypeScript 类型定义
- `lib/`：工具函数、配置初始化

**禁止的反模式**：
- 在 React 组件中直接调用 Prisma
- 在 Route Handler 里写业务逻辑
- 在 Repository 里做业务判断
- 跳过 Service 层直接从 API 操作数据库

## 代码规范

- 字段命名：camelCase（TypeScript）/ snake_case（数据库字段）
- 组件命名：PascalCase
- 常量命名：UPPER_SNAKE_CASE
- 所有 `async` 函数必须有明确的返回类型注解
- 日志使用 `logger`，不使用 `console.log`（生产代码）
- 不允许捕获异常后静默处理（空 catch）

## 样式方案

- 统一 API 响应格式：`{ data, error, message }`
- 错误统一由 `errorHandler` 中间件处理
- 参数校验使用 `zod` schema
- Server Actions 使用 `next-safe-action` 包装

## 关键文件导航

| 文件 | 说明 |
|------|------|
| `AGENTS.md` | AI 入口导航地图 |
| `REVIEW.md` | 只读评审代理提示词 |
| `MEMORY.md` | **跨会话项目记忆（每次开工必读）** — 记录历次变更踩坑，自动维护 |
| `docs/architecture/index.md` | 项目整体架构 |
| `docs/architecture/implicit-contracts.md` | 隐性约定与坑点（必读） |
| `docs/standards/database.md` | PostgreSQL 与 Prisma 规范 |
| `docs/standards/testing.md` | 测试规范 |
| `openspec/changes/` | 当前进行中的变更 |
| `openspec/specs/` | 当前系统规范文档 |

## Claude Code 集成

本项目已集成以下能力（详见 `.claude/` 目录）：

- **Hooks**：
  - PreToolUse 写入保护：`guard_write.py`（高风险路径阻断）+ `tiered_permission.py`（三档分级治理）
  - PreToolUse Bash 检查：`ensure_change_context.py`（变更上下文检查）
  - PostToolUse 写入后：`run_checks.sh`（TypeScript 自动类型检查）
  - PostToolUse Bash 后：`update_memory.py`（归档后自动更新 MEMORY.md）
- **Skills**：`/prepare-review`、`/nextjs-architecture-review`、`/sql-risk-review`
- **Agents**：`@reviewer`（只读评审子代理）
- **OPSX 命令**：`/opsx:propose`、`/opsx:apply`、`/opsx:verify`、`/opsx:archive`、`/opsx:resume`（会话恢复）
