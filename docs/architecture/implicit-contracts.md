# 隐性业务约定与项目坑点

> **这是整个 docs/ 里最重要的文件。**
>
> AI 在做任何代码变更前，必须先读本文件，检查是否有相关约定需要遵守。
>
> 所有人工审查时，也必须对照本文件检查实现是否符合这些约定。

---

## 如何维护本文件

每当发现新的隐性约定、已知坑点，或"改完能跑、联调出错"的问题，**立即记录在此**。

格式：
```
## [模块/功能名]

**约定**：[具体约定内容]
**来源**：[为什么有这个约定，历史背景]
**风险**：[如果违反会发生什么]
**示例**：[可选，正反例]
```

---

## 通用约定

### 软删除约定
**约定**：本项目所有模型均使用软删除，Prisma schema 中以 `deletedAt DateTime?` 字段标记删除状态。`deletedAt: null` 为正常记录，`deletedAt` 有值为已删除。

**风险**：查询时忘记加 `deletedAt: null` 条件，会查出已删除数据。**Prisma 没有全局软删除拦截器，每条手写查询都必须手动加此条件。**

**示例**：
```ts
// ✅ 正确
const user = await prisma.user.findUnique({
  where: { id, deletedAt: null }
})

// ❌ 错误：忘记软删除条件，会查出已删除用户
const user = await prisma.user.findUnique({
  where: { id }
})
```

---

### status 字段语义
**约定**：`status = null` 与 `status = 'INACTIVE'` 在历史数据中**语义不等价**。

- `status = null`：历史遗留数据，表示"初始化未完成"状态
- `status = 'INACTIVE'`：明确的"禁用/关闭"状态
- `status = 'ACTIVE'`：正常/启用状态

**风险**：使用 `status !== 'ACTIVE'` 查询"非正常"数据时，会把 `null` 值数据也包含进来，可能引发错误的业务判断。

**正确处理**：
```ts
// ✅ 判断是否"正常"
if (entity.status === 'ACTIVE') { ... }

// ✅ 查询正常数据（Prisma）
await prisma.user.findMany({
  where: { status: 'ACTIVE', deletedAt: null }
})
```

---

### 分页约定
**约定**：所有列表接口必须支持分页，禁止不加 `take` 的 `findMany` 返回给前端。

**风险**：数据量大时直接压垮接口，返回超大 JSON。

**默认值**：`page = 1`，`pageSize = 20`，`pageSize` 最大不超过 100（超出则强制截断为 100）。

```ts
// ✅ 正确
const users = await prisma.user.findMany({
  where: { deletedAt: null },
  take: Math.min(pageSize, 100),
  skip: (page - 1) * pageSize,
  orderBy: { createdAt: 'desc' }
})

// ❌ 错误：无分页，可能返回全表
const users = await prisma.user.findMany({
  where: { deletedAt: null }
})
```

---

### 金额字段
**约定**：所有金额字段在 Prisma schema 中使用 `Decimal` 类型，TypeScript 层使用 `Decimal`（来自 `@prisma/client`），单位为**元**。

**风险**：`Float` / `number` 存在浮点精度问题，用于金额计算会产生误差，可能导致账务异常。

```prisma
// ✅ 正确
model Order {
  amount Decimal @db.Decimal(10, 2)
}

// ❌ 错误：Float 有精度丢失风险
model Order {
  amount Float
}
```

---

### 时间字段
**约定**：所有模型必须有 `createdAt` 和 `updatedAt` 字段，由 Prisma 自动维护（`@default(now())` / `@updatedAt`），**代码层面不要手动设置这两个字段**。

```prisma
// ✅ 正确
model User {
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}
```

---

## 前端接口约定

### 接口向后兼容
**约定**：已上线 Route Handler 的响应字段**只能新增，不能删除或重命名**。客户端可能已经硬编码了某些字段名。

**风险**：删除或重命名响应字段会导致前端展示异常或 TypeScript 类型报错（如果客户端已生成类型）。

**正确做法**：废弃字段保留并在注释中标记 `// @deprecated`，新字段用新名称添加。

---

### Server Action 错误处理
**约定**：使用 `next-safe-action` 的 Server Action，错误通过返回值传递（`result.serverError` / `result.validationErrors`），**不要在 Action 层 throw**。

---

## 数据库约定

### Prisma `$queryRaw` 安全
**约定**：使用 `$queryRaw` 时，必须使用模板字面量标签（tagged template literal），禁止字符串拼接用户输入。

```ts
// ✅ 正确：使用模板字面量，Prisma 自动参数化
const users = await prisma.$queryRaw`SELECT * FROM "User" WHERE email = ${email}`

// ❌ 极度危险：字符串拼接，存在 SQL 注入
const users = await prisma.$queryRaw(
  Prisma.raw(`SELECT * FROM "User" WHERE email = '${email}'`)
)
```

---

### 批量操作安全
**约定**：`updateMany` 和 `deleteMany` 必须有 `where` 条件，禁止无条件批量操作。

```ts
// ✅ 正确
await prisma.user.updateMany({
  where: { id: { in: ids }, deletedAt: null },
  data: { status: 'INACTIVE' }
})

// ❌ 极度危险：可能更新整张表
await prisma.user.updateMany({
  data: { status: 'INACTIVE' }
})
```

---

## 待补充区域

> 以下模块的隐性约定尚未整理，开发时需要与相关人员确认：
>
> - [ ] 订单状态机流转规则
> - [ ] 文件上传的路径规范
> - [ ] 第三方对接的重试策略
> - [ ] 缓存策略（Next.js fetch cache / revalidation）
> - [ ] 认证 token 刷新策略
