# 项目架构总览

> 此文件是项目架构的权威说明。AI 在做任何涉及架构层面的变更前，必须先阅读本文件。

## 项目概述

本项目是一个基于 Next.js 14 App Router 的全栈 Web 应用，使用 React Server Components + Server Actions 提供 SSR 渲染，同时支持 Route Handler 提供 RESTful API 供第三方或移动端消费。

**技术栈**：
- React 18 + Next.js 14（App Router）
- TypeScript 5.x（strict 模式）
- Prisma ORM（数据访问，类型安全）
- PostgreSQL 18（主数据库）
- Zod（参数校验）
- next-safe-action（Server Action 包装）
- Vitest + Testing Library（单元测试 / 集成测试）
- Playwright（E2E 测试）
- Docker + Docker Compose（容器化）
- npm（包管理）

## 分层架构

```
┌──────────────────────────────────────────────┐
│           UI 层（React Components）            │  ← Server / Client Components，只做渲染
├──────────────────────────────────────────────┤
│    Route Handler / Server Action 层           │  ← HTTP 接口 / 表单提交入口，参数校验
├──────────────────────────────────────────────┤
│            Service 层                         │  ← 业务逻辑编排，事务管理
├──────────────────────────────────────────────┤
│           Repository 层                       │  ← 数据访问（Prisma），软删除过滤
├──────────────────────────────────────────────┤
│            数据库（PostgreSQL）                │
└──────────────────────────────────────────────┘
```

### 包结构规范

```
src/
├── app/                        # Next.js App Router
│   ├── layout.tsx              # 根布局
│   ├── page.tsx                # 首页
│   └── api/                   # Route Handlers
│       └── [resource]/
│           └── route.ts
├── components/                 # React 组件
│   ├── ui/                    # 通用 UI 组件（Button, Input 等）
│   └── [feature]/             # 功能模块组件
├── server/                     # 纯服务端代码
│   ├── services/              # Service 层
│   ├── repositories/          # Repository 层（Prisma 查询）
│   └── actions/               # Server Actions
├── lib/                       # 通用工具函数
│   ├── prisma.ts              # Prisma Client 单例
│   └── utils.ts
└── types/                     # TypeScript 类型定义
    └── index.ts
```

## 各层职责边界

### UI 层（React Components）
**职责**：数据展示、用户交互、调用 Server Action 或 fetch Route Handler
**禁止**：直接调用 Prisma、直接调用 Repository、包含复杂业务逻辑

```tsx
// ✅ 正确：Server Component 直接调用 Service 获取数据
export default async function UserPage({ params }: { params: { id: string } }) {
  const user = await userService.getUserById(params.id)
  return <UserProfile user={user} />
}

// ❌ 错误：Component 直接操作数据库
export default async function UserPage({ params }: { params: { id: string } }) {
  const user = await prisma.user.findUnique({ where: { id: params.id } })
  return <UserProfile user={user} />
}
```

### Route Handler / Server Action 层
**职责**：接收请求，Zod 参数校验，调用 Service，返回统一格式
**禁止**：直接调用 Prisma、包含超过 3 层的业务嵌套逻辑

```ts
// ✅ 正确的 Route Handler
export async function POST(req: Request) {
  const body = await req.json()
  const parsed = CreateUserSchema.safeParse(body)
  if (!parsed.success) {
    return Response.json({ error: parsed.error.flatten() }, { status: 400 })
  }
  const user = await userService.createUser(parsed.data)
  return Response.json({ data: user })
}

// ✅ 正确的 Server Action（使用 next-safe-action）
export const createUserAction = actionClient
  .schema(CreateUserSchema)
  .action(async ({ parsedInput }) => {
    return userService.createUser(parsedInput)
  })
```

### Service 层
**职责**：业务逻辑编排，事务管理，处理 Repository 返回 null 的情况
**禁止**：直接使用 Prisma Client、静默捕获异常（空 catch）

```ts
// ✅ 正确
export async function createUser(input: CreateUserInput): Promise<UserVO> {
  const existing = await userRepository.findByEmail(input.email)
  if (existing) throw new Error('邮箱已存在')
  return userRepository.create(input)
}

// ❌ 错误：Service 直接用 Prisma
export async function createUser(input: CreateUserInput) {
  return prisma.user.create({ data: input })
}
```

### Repository 层
**职责**：Prisma 数据库操作，软删除过滤，返回数据库原始类型或 null
**禁止**：包含业务判断逻辑，省略软删除条件

```ts
// ✅ 正确：Repository 只做数据操作，加软删除条件
export async function findById(id: string) {
  return prisma.user.findUnique({
    where: { id, deletedAt: null }
  })
}

// ❌ 错误：Repository 里有业务逻辑
export async function findById(id: string) {
  const user = await prisma.user.findUnique({ where: { id } })
  if (!user) throw new Error('用户不存在') // 业务逻辑应在 Service 层
  return user
}
```

## 统一响应格式

Route Handler 响应统一使用以下格式：

```json
{
  "data": { },
  "error": null,
  "message": "success"
}
```

错误响应：
```json
{
  "data": null,
  "error": { "code": "VALIDATION_ERROR", "details": {} },
  "message": "参数校验失败"
}
```

## Server Component vs Client Component

| 场景 | 推荐 |
|------|------|
| 数据获取（DB / API） | Server Component |
| 静态内容展示 | Server Component |
| 需要 useState / useEffect | Client Component（`"use client"`）|
| 事件处理（onClick 等） | Client Component |
| 使用浏览器 API | Client Component |

**原则**：尽量使用 Server Component，只在必要时下推到 Client Component。

## 异常处理

- 业务异常：在 Service 层抛出 `Error` 或自定义 `AppError`，由 Route Handler 统一捕获
- 参数校验异常：Zod safeParse + 早返回
- 系统异常：不对外暴露堆栈，统一返回 500 并记录日志

## 相关文档

- [隐性约定与坑点](./implicit-contracts.md) — **重点阅读**
- [测试规范](../standards/testing.md)
- [数据库与 Prisma 规范](../standards/database.md)
- [产品规则](../product/index.md)
