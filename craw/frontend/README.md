# 友商市场活动竞争分析系统 - 前端

基于 Vue 3 + Vite + Element Plus 构建的现代化前端应用。

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

应用将在 http://localhost:5173 启动

### 运行测试

```bash
npm run test:unit
```

### 生产构建

```bash
npm run build
```

### 预览构建

```bash
npm run preview
```

## 技术栈

- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Element Plus** - 基于 Vue 3 的组件库
- **Vue Router** - 官方路由管理器
- **Axios** - HTTP 客户端
- **TypeScript** - JavaScript 的超集
- **Vitest** - 单元测试框架

## 主要功能

### 1. 竞争分析 (`/`)
- 输入客户名称
- 选择友商（多选）
- 设置时间范围
- 提交分析任务

### 2. 结果展示 (`/result/:taskId`)
- 任务进度实时显示
- 参与人员列表
- 兴趣分析图表
- 活动统计表格
- PDF 报告下载

### 3. 历史报告 (`/history`)
- 查看所有历史报告
- 报告详情查看
- 下载已完成报告

### 4. 友商管理 (`/competitors`)
- 友商列表展示
- 添加/编辑友商
- 启用/禁用友商

## 项目结构

```
src/
├── api/              # API 调用层
├── assets/           # 静态资源
├── components/       # 公共组件
├── router/           # 路由配置
├── types/            # TypeScript 类型
├── views/            # 页面组件
├── App.vue           # 根组件
└── main.ts           # 应用入口
```

## 环境配置

开发环境使用 `.env`，生产环境使用 `.env.production`

```env
VITE_API_BASE_URL=http://localhost:38888/api
```

## 开发文档

详细开发文档请查看:
- [DEVELOPMENT.md](./DEVELOPMENT.md) - 完整开发指南
- [DELIVERY_REPORT.md](./DELIVERY_REPORT.md) - 项目交付报告

## 测试

项目采用 TDD 开发方法，包含单元测试：

```bash
# 运行所有测试
npm run test:unit

# 监视模式
npm run test:unit -- --watch

# 特定文件
npm run test:unit -- --run src/views/AnalyzeView.spec.ts
```

**测试状态**:
- AnalyzeView: 4/4 通过
- ResultView: 1/3 通过 (2 个因 Element Plus Table 与 happy-dom 兼容性问题失败)

## 部署

构建产物位于 `dist/` 目录，可部署到任何静态文件服务器。

推荐使用 Nginx 部署，配置示例见 [DEVELOPMENT.md](./DEVELOPMENT.md#部署)。

## 浏览器支持

- Chrome >= 90
- Firefox >= 88
- Safari >= 14
- Edge >= 90

## 许可证

内部项目，仅供 AK 公司使用

---

**版本**: v1.0.0
**最后更新**: 2025-11-20
