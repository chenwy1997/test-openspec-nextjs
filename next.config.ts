import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  // 启用 React 严格模式
  reactStrictMode: true,

  // 实验性功能
  experimental: {
    // Server Actions 已在 Next.js 14 中稳定，无需额外配置
  },

  // 日志配置（开发环境）
  logging: {
    fetches: {
      fullUrl: true,
    },
  },
}

export default nextConfig
