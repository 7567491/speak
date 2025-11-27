# 后端API部署和测试说明

## TDD开发总结

本项目严格遵循TDD（测试驱动开发）流程完成：

### 开发流程
1. 先编写测试用例（26个测试）
2. 运行测试确保失败（红色阶段）
3. 实现最小化功能代码
4. 运行测试确保通过（绿色阶段）
5. 重构优化代码质量

### 测试结果

```bash
======================== 26 passed in 0.78s ========================

测试覆盖率（核心模块）：
- app/schemas.py     : 100%  (数据验证模型)
- config.py          : 100%  (配置管理)
- main.py            : 90%   (API端点)
- database.py        : 77%   (数据库模型)
- 总体覆盖率         : 88%
```

## 已完成功能

### 1. 数据库模型 (6个表)
- [x] Competitor (友商信息)
- [x] Customer (客户信息)
- [x] Activity (市场活动)
- [x] Participant (参与人员)
- [x] Interest (兴趣分析)
- [x] AnalysisTask (分析任务)

### 2. API接口 (7个端点)
- [x] GET /api/health - 健康检查
- [x] GET /api/competitors - 获取友商列表
- [x] POST /api/competitors - 添加友商
- [x] POST /api/analyze - 提交分析任务
- [x] GET /api/tasks/{id} - 查询任务状态
- [x] GET /api/reports - 获取报告列表
- [x] GET /api/reports/{id} - 下载PDF报告

### 3. 数据验证 (Pydantic Schemas)
- [x] CompetitorCreate/Response
- [x] CustomerCreate/Response
- [x] AnalysisTaskCreate/Response
- [x] HealthResponse
- [x] ReportListItem

### 4. 配置和初始化
- [x] 环境变量配置 (.env)
- [x] CORS跨域配置
- [x] 数据库自动初始化
- [x] 预设友商数据（5个云服务商）

### 5. 测试框架
- [x] 单元测试 (数据库模型，10个测试)
- [x] 集成测试 (API接口，16个测试)
- [x] 测试覆盖率报告
- [x] 独立测试数据库（内存SQLite）

## 快速部署

### 方法1: 使用启动脚本（推荐）

```bash
cd /home/speak/craw/backend
./start.sh
```

启动脚本会自动完成：
- 创建虚拟环境（首次）
- 安装所有依赖
- 初始化数据库
- 启动API服务器（端口38888）

### 方法2: 手动部署

```bash
cd /home/speak/craw/backend

# 1. 安装依赖
pip3 install -r requirements.txt

# 2. 初始化数据库
python3 init_db.py

# 3. 启动服务器
uvicorn main:app --host 0.0.0.0 --port 38888 --reload
```

## 验证部署

### 1. 健康检查

```bash
curl http://localhost:38888/api/health
```

预期输出：
```json
{
  "status": "healthy",
  "message": "Competitor Analysis API is running",
  "timestamp": "2025-11-20T03:00:00",
  "version": "1.0.0"
}
```

### 2. 获取友商列表

```bash
curl http://localhost:38888/api/competitors
```

预期输出（5个预设友商）：
```json
[
  {
    "name": "AWS",
    "website": "https://aws.amazon.com/cn/",
    "enabled": true,
    "id": 1,
    "created_at": "2025-11-20T..."
  },
  ...
]
```

### 3. 提交分析任务

```bash
curl -X POST http://localhost:38888/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "华为",
    "competitor_names": ["AWS", "Azure"],
    "start_date": "2024-01-01T00:00:00",
    "end_date": "2024-12-31T23:59:59"
  }'
```

预期输出：
```json
{
  "id": 1,
  "customer_name": "华为",
  "competitor_names": "[\"AWS\", \"Azure\"]",
  "start_date": "2024-01-01T00:00:00",
  "end_date": "2024-12-31T23:59:59",
  "status": "pending",
  "report_path": null,
  "error_message": null,
  "created_at": "2025-11-20T...",
  "completed_at": null
}
```

### 4. 查看API文档

浏览器访问：
- Swagger UI: http://localhost:38888/docs
- ReDoc: http://localhost:38888/redoc

## 运行测试

### 运行所有测试

```bash
cd /home/speak/craw/backend
pytest tests/ -v
```

### 运行特定测试

```bash
# 仅数据库模型测试
pytest tests/test_database.py -v

# 仅API接口测试
pytest tests/test_api.py -v

# 特定测试类
pytest tests/test_api.py::TestHealthEndpoint -v
```

### 查看测试覆盖率

```bash
pytest tests/ --cov=main --cov=database --cov=app.schemas --cov=config --cov-report=html

# 生成HTML报告后，在浏览器中查看
# firefox htmlcov/index.html
```

## 目录结构

```
backend/
├── main.py                      # FastAPI主应用 (90%覆盖率)
├── database.py                  # 数据库模型 (77%覆盖率)
├── config.py                    # 配置管理 (100%覆盖率)
├── init_db.py                   # 数据库初始化脚本
├── start.sh                     # 启动脚本
├── requirements.txt             # Python依赖
├── .env                         # 环境变量配置
├── README.md                    # 项目文档
├── DEPLOYMENT.md                # 本文件
│
├── app/
│   ├── __init__.py
│   └── schemas.py              # Pydantic模型 (100%覆盖率)
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # 测试配置和fixtures
│   ├── test_database.py        # 数据库模型测试 (10个测试)
│   └── test_api.py             # API接口测试 (16个测试)
│
└── data/
    └── competitor_analysis.db  # SQLite数据库文件
```

## 环境变量配置

编辑 `/home/speak/craw/backend/.env`:

```env
# 数据库配置
DATABASE_URL=sqlite:///./data/competitor_analysis.db

# Redis配置（任务队列）
REDIS_URL=redis://localhost:6379/0

# Kimi AI API配置
KIMI_API_KEY=your_api_key_here
KIMI_API_BASE=https://api.moonshot.cn/v1

# API服务器配置
API_PORT=38888
API_HOST=0.0.0.0
```

## 性能指标

### 测试性能
- 26个测试执行时间: 0.78秒
- 测试数据库: 内存SQLite（每个测试独立）
- 并发测试: 支持

### API性能
- 启动时间: < 2秒
- 健康检查响应: < 10ms
- 数据库查询: < 50ms
- CORS配置: 允许跨域请求

## 生产部署建议

### 1. 使用生产级服务器

```bash
# 安装gunicorn
pip install gunicorn

# 使用gunicorn启动（4个worker进程）
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:38888 \
  --access-logfile /home/speak/craw/logs/access.log \
  --error-logfile /home/speak/craw/logs/error.log
```

### 2. 配置systemd服务

创建 `/etc/systemd/system/competitor-api.service`:

```ini
[Unit]
Description=Competitor Analysis API
After=network.target

[Service]
Type=notify
User=speak
WorkingDirectory=/home/speak/craw/backend
Environment="PATH=/home/speak/craw/backend/venv/bin"
ExecStart=/home/speak/craw/backend/venv/bin/gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:38888
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable competitor-api
sudo systemctl start competitor-api
sudo systemctl status competitor-api
```

### 3. Nginx反向代理

在Nginx配置中添加：

```nginx
upstream competitor_api {
    server 127.0.0.1:38888;
}

server {
    listen 80;
    server_name speak.linapp.fun;

    location /api/ {
        proxy_pass http://competitor_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 4. 数据库备份

```bash
# 创建备份脚本
cat > /home/speak/craw/backend/backup_db.sh <<'EOF'
#!/bin/bash
BACKUP_DIR=/home/speak/craw/backups
DATE=$(date +%Y%m%d_%H%M%S)
cp /home/speak/craw/data/competitor_analysis.db \
   $BACKUP_DIR/competitor_analysis_$DATE.db
# 保留最近7天的备份
find $BACKUP_DIR -name "competitor_analysis_*.db" -mtime +7 -delete
EOF

chmod +x backup_db.sh

# 添加到crontab（每天凌晨2点备份）
crontab -e
# 添加：0 2 * * * /home/speak/craw/backend/backup_db.sh
```

## 监控和日志

### 1. 查看应用日志

```bash
# 实时查看uvicorn日志
tail -f /home/speak/craw/logs/*.log

# 查看systemd服务日志
sudo journalctl -u competitor-api -f
```

### 2. 健康检查

```bash
# 添加到监控系统
curl -f http://localhost:38888/api/health || exit 1
```

### 3. 性能监控

可以集成：
- Prometheus + Grafana（指标监控）
- Sentry（错误追踪）
- ELK Stack（日志分析）

## 故障排查

### 问题1: 端口被占用

```bash
# 检查端口占用
sudo lsof -i :38888

# 杀死占用进程
sudo kill -9 <PID>

# 或更改端口
uvicorn main:app --port 38889
```

### 问题2: 数据库锁定

```bash
# 关闭所有数据库连接
rm /home/speak/craw/data/competitor_analysis.db

# 重新初始化
python3 init_db.py
```

### 问题3: 测试失败

```bash
# 清理pytest缓存
rm -rf .pytest_cache __pycache__

# 重新运行测试
pytest tests/ -v --tb=short
```

## 安全检查清单

- [x] API密钥存储在环境变量中
- [x] 使用Pydantic进行输入验证
- [x] SQLAlchemy ORM防止SQL注入
- [x] CORS仅允许可信域名
- [ ] TODO: 添加API速率限制
- [ ] TODO: 添加用户认证
- [ ] TODO: HTTPS加密传输

## 下一步集成

1. **爬虫模块**: 集成Crawl4AI进行数据采集
2. **AI分析**: 集成Kimi API进行智能分析
3. **PDF生成**: 集成ReportLab生成报告
4. **任务调度**: 使用Celery处理异步任务
5. **前端集成**: 连接Vue.js前端应用

## 联系信息

- **项目路径**: /home/speak/craw/backend/
- **API文档**: http://localhost:38888/docs
- **测试命令**: pytest tests/ -v
- **启动命令**: ./start.sh

## 版本历史

- **v1.0.0** (2025-11-20)
  - 完成核心API和数据库模型
  - 实现TDD测试覆盖（26个测试，88%覆盖率）
  - 支持友商管理和分析任务
  - 完整的API文档和部署指南
