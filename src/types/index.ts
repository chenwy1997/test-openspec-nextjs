// ============================================================
// 通用响应类型
// ============================================================

export type ApiResponse<T = unknown> = {
  data: T | null
  error: ApiError | null
  message: string
}

export type ApiError = {
  code: string
  details?: unknown
}

// ============================================================
// 通用分页类型
// ============================================================

export type PaginationInput = {
  page?: number
  pageSize?: number
}

export type PaginatedResult<T> = {
  items: T[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}

// ============================================================
// 工具类型
// ============================================================

/** 从 Prisma 模型中排除软删除和时间字段，用于 VO/DTO 定义 */
export type WithoutMeta<T> = Omit<T, 'deletedAt' | 'createdAt' | 'updatedAt'>
