# 测试规范

> AI 在编写测试代码时，必须遵守本规范。

## 测试策略

本项目采用**单元测试为主、集成测试和 E2E 测试为辅**的策略：

- **单元测试**：覆盖 Service 层业务逻辑（必须）
- **集成测试**：覆盖关键 Route Handler 和 Server Action（重要接口必须）
- **E2E 测试**：覆盖核心用户流程（关键场景必须）
- **不强制要求**：Repository 层的独立单元测试（由集成测试间接覆盖）

## 测试框架

- **Vitest**（单元测试 / 集成测试框架，替代 Jest）
- **@testing-library/react**（React 组件测试）
- **@testing-library/user-event**（用户交互模拟）
- **msw**（Mock Service Worker，拦截 fetch 请求）
- **Playwright**（E2E 测试）

## 单元测试规范

### 文件命名

测试文件放在被测文件同级目录，或集中在 `__tests__/` 目录：

```
src/server/services/user.service.ts
src/server/services/__tests__/user.service.test.ts
```

### 测试方法命名

格式：`方法名_场景描述_预期结果`

```ts
// ✅ 正确
it('createUser_whenEmailAlreadyExists_throwsError', async () => { })
it('createUser_withValidInput_returnsUserVO', async () => { })

// ❌ 错误
it('test create', async () => { })
it('works', async () => { })
```

### 测试结构（AAA 原则）

```ts
it('createUser_withValidInput_returnsUser', async () => {
  // Arrange（准备）
  const input = { email: 'test@example.com', name: 'Test User' }
  vi.mocked(userRepository.findByEmail).mockResolvedValue(null)
  vi.mocked(userRepository.create).mockResolvedValue({ id: '1', ...input })

  // Act（执行）
  const result = await userService.createUser(input)

  // Assert（断言）
  expect(result).toBeDefined()
  expect(result.email).toBe('test@example.com')
})
```

### Mock 规范

使用 `vi.mock()` Mock Repository 层，Service 层单元测试不连接真实数据库：

```ts
// ✅ 正确：Mock Repository
vi.mock('@/server/repositories/user.repository')
import * as userRepository from '@/server/repositories/user.repository'

// 在测试中设置 mock 返回值
vi.mocked(userRepository.findByEmail).mockResolvedValue(null)
```

**注意**：集成测试（Route Handler / Server Action）可以使用真实数据库（测试数据库），也可以使用 Mock。

## 覆盖要求

每个 Service 方法至少覆盖：

| 场景类型 | 是否必须 |
|---------|---------|
| 正常路径（happy path） | 必须 |
| 参数为 null / 空值边界 | 必须 |
| 数据不存在的情况 | 按需（存在数据库查询时必须）|
| 业务异常路径（如重复、权限不足）| 必须 |
| 系统异常（如数据库超时）| 不强制 |

## 组件测试规范

```tsx
// ✅ 测试用户可见的行为，不测试实现细节
it('shows error message when form is submitted with empty email', async () => {
  render(<LoginForm />)
  
  await userEvent.click(screen.getByRole('button', { name: /登录/i }))
  
  expect(screen.getByText(/邮箱不能为空/i)).toBeInTheDocument()
})

// ❌ 不要测试内部状态
it('sets isLoading to true when submitting', async () => {
  // 测试内部 state 变量，脆弱且无业务价值
})
```

## E2E 测试规范（Playwright）

```ts
// tests/e2e/auth.spec.ts
test('用户可以登录并看到首页', async ({ page }) => {
  await page.goto('/login')
  await page.fill('[name="email"]', 'test@example.com')
  await page.fill('[name="password"]', 'password123')
  await page.click('button[type="submit"]')
  
  await expect(page).toHaveURL('/dashboard')
  await expect(page.getByText('欢迎回来')).toBeVisible()
})
```

E2E 测试文件放在 `tests/e2e/` 目录，按功能模块组织。

## 禁止事项

- 禁止测试只写 happy path，不写异常路径
- 禁止在单元测试中连接真实数据库（使用 Mock 或专用测试数据库）
- 禁止测试之间相互依赖（每个测试必须可以独立运行）
- 禁止使用 `any` 类型绕过类型检查

## 测试覆盖说明格式

当某个场景**刻意不测试**时，必须在 PR 描述或 `/prepare-review` 输出中说明：

```
测试覆盖说明：
- ✅ 正常创建用户
- ✅ 邮箱重复异常
- ⏭️ 数据库超时场景：当前阶段暂不覆盖，下一迭代补充
```

## 运行测试命令

```bash
# 运行所有单元测试
npm test

# 监听模式（开发时）
npm run test:watch

# 运行 E2E 测试
npm run test:e2e

# 查看测试覆盖率
npm run test:coverage
```

## Vitest 配置要点

```ts
// vitest.config.ts
export default defineConfig({
  test: {
    environment: 'node',        // Service/Repository 测试
    // environment: 'jsdom',    // 组件测试
    setupFiles: ['./src/test/setup.ts'],
    coverage: {
      reporter: ['text', 'html'],
      exclude: ['node_modules', '.next', 'prisma']
    }
  }
})
```
