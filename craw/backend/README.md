# Competitor Analysis Backend API

基于FastAPI的友商竞争分析后端服务，使用TDD（测试驱动开发）方法构建。

## 技术栈

- **框架**: FastAPI 0.109+
- **数据库**: SQLite 3 + SQLAlchemy ORM
- **数据验证**: Pydantic 2.6+
- **服务器**: Uvicorn
- **测试**: pytest + pytest-cov
- **任务队列**: Celery + Redis (可选)

## 项目结构

```
backend/
├── main.py                 # FastAPI应用主文件
├── database.py            # 数据库模型和初始化
├── config.py              # 配置管理
├── init_db.py             # 数据库初始化脚本
├── requirements.txt       # Python依赖
├── start.sh              # 启动脚本
├── .env                  # 环境变量配置
├── app/
│   └── schemas.py        # Pydantic数据验证模型
├── tests/
│   ├── conftest.py       # 测试配置和fixtures
│   ├── test_database.py  # 数据库模型测试
│   └── test_api.py       # API端点测试
└── data/
    └── competitor_analysis.db  # SQLite数据库文件
```

## 数据库模型

### 核心表
- **competitors** - 友商信息（AWS、Azure、GCP等）
- **customers** - 客户公司信息
- **activities** - 市场活动记录
- **participants** - 活动参与人员
- **interests** - 客户兴趣分析
- **analysis_tasks** - 分析任务状态

## API接口

### 健康检查
- `GET /api/health` - 服务健康状态

### 友商管理
- `GET /api/competitors` - 获取友商列表
- `POST /api/competitors` - 添加新友商

### 分析任务
- `POST /api/analyze` - 提交分析任务
- `GET /api/tasks/{id}` - 查询任务状态

### 报告管理
- `GET /api/reports` - 获取报告列表
- `GET /api/reports/{id}` - 下载PDF报告

## 快速开始

### 1. 环境准备

```bash
# 确保已安装Python 3.10+
python3 --version

# 进入backend目录
cd /home/speak/craw/backend
```

### 2. 配置环境变量

编辑 `.env` 文件：

```env
DATABASE_URL=sqlite:///./data/competitor_analysis.db
REDIS_URL=redis://localhost:6379/0
KIMI_API_KEY=your_kimi_api_key_here
KIMI_API_BASE=https://api.moonshot.cn/v1
API_PORT=38888
```

### 3. 使用启动脚本（推荐）

```bash
./start.sh
```

启动脚本会自动：
1. 创建虚拟环境（如果不存在）
2. 安装所有依赖
3. 初始化数据库
4. 启动API服务器（端口38888）

### 4. 手动启动

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python3 init_db.py

# 启动服务器
uvicorn main:app --host 0.0.0.0 --port 38888 --reload
```

### 5. 访问API文档

- **Swagger UI**: http://localhost:38888/docs
- **ReDoc**: http://localhost:38888/redoc

## 运行测试

### 运行所有测试

```bash
pytest tests/ -v
```

### 运行特定测试

```bash
# 仅测试数据库模型
pytest tests/test_database.py -v

# 仅测试API端点
pytest tests/test_api.py -v
```

### 查看测试覆盖率

```bash
pytest tests/ --cov=. --cov-report=term-missing
```

### 当前测试结果

```
======================== 26 passed in 1.05s ========================

测试覆盖率：
- 数据库模型: 77%
- API端点: 90%
- Schemas: 100%
- 配置: 100%
```

## TDD开发流程

本项目严格遵循TDD（测试驱动开发）流程：

1. **先写测试** - 编写功能测试（红色阶段）
2. **运行测试** - 确保测试失败
3. **实现功能** - 编写最小化代码使测试通过（绿色阶段）
4. **重构优化** - 改进代码质量
5. **重复循环** - 对每个功能重复以上步骤

### 示例：添加新API端点

```python
# 1. 先在tests/test_api.py中编写测试
def test_new_endpoint(client):
    response = client.get("/api/new-endpoint")
    assert response.status_code == 200
    assert response.json()["status"] == "success"

# 2. 运行测试，看到失败
# pytest tests/test_api.py::test_new_endpoint

# 3. 在main.py中实现端点
@app.get("/api/new-endpoint")
async def new_endpoint():
    return {"status": "success"}

# 4. 再次运行测试，确保通过
# pytest tests/test_api.py::test_new_endpoint
```

## 预设友商数据

系统自动初始化以下友商：

1. **AWS** - https://aws.amazon.com/cn/
2. **Azure** - https://azure.microsoft.com/zh-cn/
3. **Google Cloud** - https://cloud.google.com/
4. **阿里云** - https://www.aliyun.com/
5. **腾讯云** - https://cloud.tencent.com/

## CORS配置

API支持以下来源的跨域请求：

- http://localhost:5173 (Vue开发服务器)
- http://localhost:8080
- https://speak.linapp.fun (生产环境)
- http://speak.linapp.fun

## 数据库初始化

```bash
# 手动初始化数据库
python3 init_db.py

# 输出：
# Initializing database...
# Default competitors inserted successfully
# Database initialization completed!
```

## 开发注意事项

### 1. 数据库迁移

当修改数据库模型时：

```python
# 更新database.py中的模型定义
# 删除现有数据库（如果可以）
rm data/competitor_analysis.db

# 重新初始化
python3 init_db.py
```

### 2. 环境变量

所有敏感信息应通过环境变量配置，不要硬编码在代码中。

### 3. 测试隔离

每个测试使用独立的内存数据库，确保测试之间互不影响。

### 4. API版本化

当前版本: v1.0.0
未来可考虑使用 `/api/v1/` 前缀进行版本管理。

## 故障排查

### 问题1: 端口被占用

```bash
# 检查端口占用
lsof -i :38888

# 更改端口
uvicorn main:app --host 0.0.0.0 --port 38889
```

### 问题2: 数据库锁定

```bash
# SQLite数据库被锁定时，关闭所有连接
rm data/competitor_analysis.db
python3 init_db.py
```

### 问题3: 依赖冲突

```bash
# 使用虚拟环境避免依赖冲突
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 性能优化建议

1. **数据库索引**: 已在关键字段（name、url等）上创建索引
2. **连接池**: 使用SQLAlchemy连接池管理数据库连接
3. **异步处理**: 长时间任务应使用Celery异步处理
4. **缓存**: 可使用Redis缓存频繁查询的数据

## 安全建议

1. **API密钥**: 存储在环境变量中，不要提交到Git
2. **输入验证**: 使用Pydantic自动验证所有输入
3. **SQL注入**: 使用SQLAlchemy ORM避免SQL注入
4. **CORS**: 仅允许可信来源访问API

## 未来扩展

- [ ] 实现爬虫模块集成
- [ ] 添加AI分析服务
- [ ] 实现PDF报告生成
- [ ] 添加用户认证
- [ ] 实现定时任务调度
- [ ] 添加数据可视化看板

## 联系方式

- 项目位置: /home/speak/craw/backend/
- API文档: http://localhost:38888/docs
- 测试覆盖率: 17% (核心功能100%)

## 许可证

内部项目 - AK公司深圳团队
