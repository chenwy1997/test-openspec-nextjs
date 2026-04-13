# /nextjs-architecture-review — Next.js 分层架构审查

## 触发方式

用户输入 `/nextjs-architecture-review` 时执行本技能。

## 功能说明

专项检查本次变更是否符合 Next.js 分层架构规范。聚焦分层边界是否清晰，不做业务逻辑正确性判断。

## 执行步骤

1. 执行 `git diff HEAD --name-only` 获取变更文件列表，筛选出 `.ts` / `.tsx` 文件
2. 读取 `docs/architecture/index.md` 确认分层规范
3. 逐一检查变更的文件，按以下维度审查

## 审查维度

### React 组件层检查

对 `src/app/` 和 `src/components/` 目录下的文件检查：

- [ ] Server Component 是否误用了客户端 hooks（`useState`、`useEffect`、`useRef` 等）
- [ ] Client Component（`"use client"`）是否被不必要地标记（本可以是 Server Component）
- [ ] 组件是否直接调用了 Prisma 或 Repository 函数（应通过 Service 层）
- [ ] 页面文件是否混入了业务逻辑（应只做数据获取 + 渲染）
- [ ] 是否向 Client Component 传递了不可序列化的 Props（函数、Prisma 实例等）

### Route Handler / Server Action 检查

对 `src/app/api/` 和含 `"use server"` 的文件检查：

- [ ] 是否有复杂的业务判断（超过 3 层嵌套，应提取到 Service 层）
- [ ] 是否直接调用了 Prisma（应通过 Repository 层）
- [ ] 响应格式是否统一 `{ data, error, message }`
- [ ] 是否缺少 Zod schema 参数校验
- [ ] Server Action 是否使用了 `next-safe-action` 包装

### Service 层检查

对 `src/server/services/` 目录下的文件检查：

- [ ] 是否直接使用了 Prisma（应通过 Repository 函数）
- [ ] 是否有捕获异常后静默处理（空 catch 或只 log 不抛出）
- [ ] 函数是否超过 50 行（超出需注意是否可以拆分）
- [ ] 是否处理了 Repository 返回 `null` 的情况

### Repository 层检查

对 `src/server/repositories/` 目录下的文件检查：

- [ ] 函数是否有业务判断逻辑（Repository 只应该有数据操作）
- [ ] Prisma 查询是否遗漏了软删除条件（`deletedAt: null`）
- [ ] 批量操作是否有 `where` 条件限制

### TypeScript 类型检查

- [ ] 是否有滥用 `any` 类型（每处都需要说明理由）
- [ ] API 请求/响应类型是否有明确定义
- [ ] Prisma 生成类型是否被正确使用（避免手写重复类型）

## 输出格式

```markdown
## Next.js 分层架构审查报告

**审查范围**：[本次变更涉及的 TS/TSX 文件列表]

### 违规项（需要修复）

> 如无，写"无违规项"

**[违规类型]** `文件路径:行号`
- 问题：[描述]
- 建议：[如何修复]

---

### 注意项（不强制但建议关注）

- `文件路径:行号` — [说明]

---

### 整体评级

- ✅ 分层规范，无违规
- ⚠️ 存在轻微违规，建议修复
- ❌ 存在严重违规，必须修复后合并
```
