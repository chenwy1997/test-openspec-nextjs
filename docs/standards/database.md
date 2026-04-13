# 数据库与 Prisma 规范

> AI 在涉及数据库操作时，必须遵守本规范。`/sql-risk-review` 将按本文件内容进行审查。

## 基本原则

1. 所有 Schema 变更通过 Prisma Migrate 版本管理（`npx prisma migrate dev`）
2. **禁止直接在数据库手动执行 DDL**（生产环境使用 `prisma migrate deploy`）
3. 所有新增模型必须包含：`id`（主键）、`createdAt`、`updatedAt`、`deletedAt`（软删除）

## Prisma Schema 规范

### 模型设计规范

```prisma
// ✅ 标准模型模板
model User {
  id        String    @id @default(cuid())
  createdAt DateTime  @default(now())
  updatedAt DateTime  @updatedAt
  deletedAt DateTime?              // 软删除：null = 正常，有值 = 已删除

  // 业务字段
  email     String    @unique
  name      String
  status    String    @default("ACTIVE")

  @@index([email])
  @@map("users")                   // 表名使用小写复数
}
```

### 命名规范

| 对象 | 命名规则 | 示例 |
|------|---------|------|
| 模型名 | PascalCase 单数 | `User`、`Order` |
| 字段名 | camelCase | `createdAt`、`userId` |
| 表名（`@@map`）| 小写下划线复数 | `users`、`order_items` |
| 索引名 | Prisma 自动生成或手动指定 | `users_email_idx` |

### 必须字段

```prisma
id        String    @id @default(cuid())   // 或 @default(uuid())
createdAt DateTime  @default(now())
updatedAt DateTime  @updatedAt
deletedAt DateTime?
```

### 字段类型规范

| 数据类型 | Prisma 类型 | TypeScript 类型 | 注意事项 |
|---------|-----------|----------------|---------|
| 主键 | `String @id @default(cuid())` | `string` | 使用 cuid 或 uuid |
| 文本 | `String` | `string` | 按需加长度限制 `@db.VarChar(255)` |
| 金额 | `Decimal @db.Decimal(10,2)` | `Decimal` | **禁止用 Float** |
| 布尔 | `Boolean` | `boolean` | |
| 整数 | `Int` / `BigInt` | `number` / `bigint` | |
| 时间 | `DateTime` | `Date` | |
| JSON | `Json` | `Prisma.JsonValue` | 谨慎使用 |
| 枚举 | Prisma `enum` | 生成的枚举类型 | 优先用 Prisma enum |

## Prisma 查询规范

### 软删除条件（必须）

```ts
// ✅ 正确：所有查询必须加 deletedAt: null
const user = await prisma.user.findUnique({
  where: { id, deletedAt: null }
})

const users = await prisma.user.findMany({
  where: { deletedAt: null }
})

// ❌ 错误：忘记软删除条件
const user = await prisma.user.findUnique({ where: { id } })
```

### 软删除操作（不能用 delete）

```ts
// ✅ 正确：软删除
await prisma.user.update({
  where: { id, deletedAt: null },
  data: { deletedAt: new Date() }
})

// ❌ 错误：物理删除，数据不可恢复
await prisma.user.delete({ where: { id } })
```

### `$queryRaw` 安全规范

```ts
// ✅ 正确：模板字面量，自动参数化，防 SQL 注入
const users = await prisma.$queryRaw`
  SELECT * FROM users WHERE email = ${email} AND deleted_at IS NULL
`

// ❌ 极度危险：字符串拼接，存在 SQL 注入
const users = await prisma.$queryRaw(
  Prisma.raw(`SELECT * FROM users WHERE email = '${email}'`)
)
```

### 批量操作必须有 WHERE 条件

```ts
// ✅ 正确
await prisma.user.updateMany({
  where: { id: { in: ids }, deletedAt: null },
  data: { status: 'INACTIVE' }
})

// ❌ 极度危险：无 where 条件，可能更新整张表
await prisma.user.updateMany({
  data: { status: 'INACTIVE' }
})
```

### `in` 条件列表大小保护

```ts
// ✅ 正确：限制 in 条件的数量，防止超大 SQL
if (ids.length === 0) return []
if (ids.length > 1000) throw new Error('批量操作不能超过 1000 条')

await prisma.user.findMany({
  where: { id: { in: ids }, deletedAt: null }
})
```

### findMany 必须有 take 限制

```ts
// ✅ 正确
const users = await prisma.user.findMany({
  where: { deletedAt: null },
  take: 100,
  orderBy: { createdAt: 'desc' }
})

// ❌ 危险：可能返回全表数据
const users = await prisma.user.findMany({
  where: { deletedAt: null }
})
```

## 索引规范

- 查询条件中的字段必须有索引（`@index` 或 `@@index`）
- 唯一约束字段使用 `@unique` 或 `@@unique`
- 新增索引需评估对写入性能的影响（大表加索引会锁表）
- 不要过度索引：每个索引都会降低写入速度

```prisma
model User {
  email  String @unique          // 唯一索引
  status String

  @@index([status, deletedAt])   // 组合索引（按查询频率设计）
}
```

## 事务规范

- 事务尽量短，避免在 `$transaction` 内做远程调用或复杂计算
- 事务方法避免捕获异常后不重新抛出（会导致事务不回滚）

```ts
// ✅ 正确：异常自然向上抛，Prisma 自动回滚
await prisma.$transaction(async (tx) => {
  await tx.account.update({ where: { id: fromId }, data: { balance: { decrement: amount } } })
  await tx.account.update({ where: { id: toId }, data: { balance: { increment: amount } } })
})

// ❌ 错误：捕获异常后静默处理，事务不会回滚
await prisma.$transaction(async (tx) => {
  try {
    await tx.account.update(...)
    await tx.account.update(...)
  } catch (e) {
    console.error(e) // 静默处理！事务不回滚！
  }
})
```

## 高风险操作检查清单

在提交涉及以下操作的 change 前，必须经过 `/sql-risk-review` 审查：

- [ ] 新增或修改索引
- [ ] 批量 updateMany / deleteMany（特别是影响行数可能超过 1000 的）
- [ ] 新增大表的全表扫描查询（无索引 where 条件）
- [ ] 修改字段类型（可能需要数据迁移）
- [ ] 删除字段（不可逆）
- [ ] 涉及金额的计算或更新
- [ ] 新增 `$queryRaw` 或 `$executeRaw` 使用

## Prisma Migrate 规范

```bash
# 开发环境：生成迁移文件并应用
npx prisma migrate dev --name <migration-name>

# 生产环境：只应用已有迁移（不生成新的）
npx prisma migrate deploy

# 重置数据库（仅开发，危险！）
# 需要在 CLAUDE.md 允许列表或通过 OPSX change 才能执行
npx prisma migrate reset
```

**迁移文件命名规范**：`<动词>_<模型名>_<变更内容>`
- `add_user_table`
- `add_email_index_to_users`
- `add_soft_delete_to_orders`
