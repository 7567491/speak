# 友商竞争分析系统 - 前端开发文档

## 项目概述

基于 Vue 3 + Vite + Element Plus 构建的前端应用，用于分析友商的市场活动和联合 PR。

## 技术栈

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite 7
- **UI 框架**: Element Plus
- **路由**: Vue Router 4
- **HTTP 客户端**: Axios
- **测试**: Vitest + Vue Test Utils
- **语言**: TypeScript

## 项目结构

```
src/
├── api/              # API 调用层
│   ├── client.ts     # Axios 实例配置
│   └── index.ts      # API 接口定义
├── assets/           # 静态资源
├── components/       # 可复用组件
├── router/           # 路由配置
│   └── index.ts
├── types/            # TypeScript 类型定义
│   └── index.ts
├── views/            # 页面组件
│   ├── AnalyzeView.vue      # 竞争分析页面
│   ├── ResultView.vue       # 结果展示页面
│   ├── HistoryView.vue      # 历史报告页面
│   └── CompetitorsView.vue  # 友商管理页面
├── App.vue           # 根组件
└── main.ts           # 应用入口
```

## 开发指南

### 环境要求

- Node.js >= 20.19.0 或 >= 22.12.0
- npm >= 10.0.0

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
# 运行所有测试
npm run test:unit

# 监视模式运行测试
npm run test:unit -- --watch

# 运行特定测试文件
npm run test:unit -- --run src/views/AnalyzeView.spec.ts
```

### 类型检查

```bash
npm run type-check
```

### 生产构建

```bash
npm run build
```

构建产物将生成在 `dist/` 目录

### 预览生产构建

```bash
npm run preview
```

## 页面说明

### 1. 竞争分析页面 (`/`)

**功能**:
- 输入客户公司名称
- 选择要分析的友商（多选）
- 选择分析时间范围
- 提交分析任务

**组件**: `AnalyzeView.vue`

### 2. 结果展示页面 (`/result/:taskId`)

**功能**:
- 显示任务进度（处理中）
- 展示完整分析报告：
  - 参与人员列表
  - 兴趣分析（带权重）
  - 活动统计表格
- 下载 PDF 报告

**组件**: `ResultView.vue`

**特性**:
- 自动轮询任务状态（每 3 秒）
- 任务完成后停止轮询
- 响应式布局

### 3. 历史报告页面 (`/history`)

**功能**:
- 查看所有历史报告
- 查看报告详情
- 下载已完成的报告

**组件**: `HistoryView.vue`

### 4. 友商管理页面 (`/competitors`)

**功能**:
- 查看友商列表
- 添加新友商
- 编辑友商信息
- 启用/禁用友商

**组件**: `CompetitorsView.vue`

## API 配置

### 环境变量

- **开发环境** (`.env`):
  ```
  VITE_API_BASE_URL=http://localhost:38888/api
  ```

- **生产环境** (`.env.production`):
  ```
  VITE_API_BASE_URL=https://speak.linapp.fun/api
  ```

### API 接口

所有 API 调用通过 `src/api/index.ts` 导出：

```typescript
// 友商管理
competitorApi.list()
competitorApi.create(data)
competitorApi.update(id, data)
competitorApi.toggle(id, enabled)

// 分析任务
analyzeApi.submit(data)
analyzeApi.getTaskStatus(taskId)

// 报告管理
reportApi.list()
reportApi.get(reportId)
reportApi.download(reportId)
```

## TDD 开发流程

本项目采用测试驱动开发（TDD）方法：

1. **编写测试** - 先写失败的测试用例
2. **实现功能** - 编写最小化代码使测试通过
3. **重构** - 优化代码结构和性能
4. **验证** - 确保所有测试通过

### 测试示例

```typescript
// AnalyzeView.spec.ts
it('renders the form with all required fields', () => {
  const wrapper = mount(AnalyzeView, {
    global: {
      plugins: [router, ElementPlus],
    },
  })

  expect(wrapper.text()).toContain('客户名称')
  expect(wrapper.text()).toContain('友商')
  expect(wrapper.text()).toContain('开始分析')
})
```

## 响应式设计

项目支持以下设备：

- **桌面端**: >= 1024px
- **平板端**: 768px - 1023px
- **移动端**: < 768px

使用 Element Plus 的栅格系统实现响应式布局。

## 代码规范

- 使用 Composition API (`<script setup>`)
- TypeScript 严格模式
- Props 和 Emits 类型定义
- 组件命名采用 PascalCase
- 文件命名采用 PascalCase (组件) 或 camelCase (工具)

## 构建优化

- 路由懒加载
- 代码分割
- Tree shaking
- 资源压缩

## 浏览器支持

- Chrome >= 90
- Firefox >= 88
- Safari >= 14
- Edge >= 90

## 常见问题

### Q: 如何修改 API 地址？

A: 修改 `.env` 或 `.env.production` 中的 `VITE_API_BASE_URL`

### Q: 测试失败怎么办？

A: Element Plus Table 组件与 happy-dom 存在兼容性问题，这是已知问题。组件本身功能正常，可以通过浏览器手动测试验证。

### Q: 如何添加新页面？

A:
1. 在 `src/views/` 创建组件
2. 在 `src/router/index.ts` 添加路由
3. 在 `App.vue` 菜单中添加导航项
4. 编写测试用例

## 部署

### Nginx 配置示例

```nginx
server {
    listen 80;
    server_name speak.linapp.fun;

    root /var/www/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:38888;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 维护者

- 开发团队: AK 公司前端组
- 联系方式: frontend@ak.com

## 许可证

内部项目，仅供 AK 公司使用
