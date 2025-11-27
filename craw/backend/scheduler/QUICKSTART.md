# 快速启动指南

## 前置条件

确保 Redis 已启动：
```bash
# 检查 Redis 状态
redis-cli ping
# 应该返回: PONG

# 如果未启动，启动 Redis
sudo systemctl start redis
# 或
redis-server &
```

## 1. 启动 Celery Worker

```bash
cd /home/speak/craw/backend/scheduler
./start_worker.sh
```

启动后会看到：
```
[tasks]
  . scheduler.tasks.analyze_task
  . scheduler.tasks.crawl_task
  . scheduler.tasks.debug_task
  . scheduler.tasks.generate_report_task
  . scheduler.tasks.monthly_report_task
  . scheduler.tasks.weekly_crawl_task

[2025-11-20 12:00:00,000: INFO/MainProcess] Connected to redis://localhost:6379/0
[2025-11-20 12:00:00,000: INFO/MainProcess] celery@hostname ready.
```

## 2. 启动 Celery Beat (定时任务)

**新开一个终端**，执行：
```bash
cd /home/speak/craw/backend/scheduler
./start_beat.sh
```

启动后会看到：
```
LocalTime -> 2025-11-20 12:00:00
Configuration ->
    . broker -> redis://localhost:6379/0
    . loader -> celery.loaders.app.AppLoader
    . scheduler -> celery.beat.PersistentScheduler

[2025-11-20 12:00:00,000: INFO/MainProcess] beat: Starting...
```

## 3. 启动 Flower 监控 (可选)

**再开一个终端**，执行：
```bash
cd /home/speak/craw/backend/scheduler
./start_flower.sh
```

然后访问: http://localhost:5555

## 4. 测试任务执行

### 方式1: Python 代码测试

```bash
cd /home/speak/craw/backend
python3
```

```python
# 导入任务
from scheduler.tasks import crawl_task, analyze_task
from database import SessionLocal, Competitor, AnalysisTask
from datetime import datetime

# 测试爬取任务
db = SessionLocal()
competitor = db.query(Competitor).first()
result = crawl_task.delay(competitor.id, "2024-01-01", "2024-12-31")

print(f"Task ID: {result.id}")
print(f"Status: {result.state}")
print(f"Result: {result.get()}")  # 等待结果

# 测试分析任务
analysis = AnalysisTask(
    customer_name="测试客户",
    competitor_names='["AWS", "Azure"]',
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 12, 31),
    status='pending'
)
db.add(analysis)
db.commit()

result = analyze_task.delay(analysis.id)
print(f"Analysis Task ID: {result.id}")
print(f"Status: {result.state}")
```

### 方式2: 使用 TaskManager

```python
from scheduler.task_manager import task_manager

# 获取任务状态
status = task_manager.get_task_status('task-id-here')
print(status)

# 获取分析任务状态
analysis_status = task_manager.get_analysis_task_status(1)
print(analysis_status)

# 获取活跃任务数
count = task_manager.get_active_tasks_count()
print(f"Active tasks: {count}")

# 获取失败任务
failed = task_manager.get_failed_tasks(limit=5)
print(failed)
```

## 5. 查看日志

```bash
# Worker 日志
tail -f /home/speak/craw/logs/celery_worker.log

# Beat 日志
tail -f /home/speak/craw/logs/celery_beat.log
```

## 6. 停止所有服务

```bash
cd /home/speak/craw/backend/scheduler
./stop_all.sh
```

## 常见问题

### Q: Worker 无法连接到 Redis
**A**: 检查 Redis 是否运行: `redis-cli ping`

### Q: 任务状态一直是 PENDING
**A**: 确保 Worker 已启动，检查队列名称是否正确

### Q: 找不到任务
**A**: 确保 PYTHONPATH 包含 /home/speak/craw/backend

### Q: 报告生成失败
**A**: 检查 /home/speak/craw/data/reports/ 目录是否存在且有写权限

## 运行测试

```bash
cd /home/speak/craw/backend

# 运行所有测试
python3 -m pytest scheduler/tests/ -v

# 运行特定测试
python3 -m pytest scheduler/tests/test_crawl_task.py -v

# 运行测试并显示覆盖率
python3 -m pytest scheduler/tests/ --cov=scheduler --cov-report=term
```

## 生产环境部署

### 使用 Supervisor (推荐)

1. 安装 Supervisor:
```bash
sudo apt-get install supervisor
```

2. 创建配置文件 `/etc/supervisor/conf.d/celery.conf`:
```ini
[program:celery-worker]
command=/home/speak/craw/backend/scheduler/start_worker.sh
directory=/home/speak/craw/backend
user=speak
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/speak/craw/logs/celery_worker_supervisor.log

[program:celery-beat]
command=/home/speak/craw/backend/scheduler/start_beat.sh
directory=/home/speak/craw/backend
user=speak
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/speak/craw/logs/celery_beat_supervisor.log
```

3. 重载配置并启动:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start celery-worker
sudo supervisorctl start celery-beat
```

## 性能监控

### 使用 Flower
访问 http://localhost:5555 查看：
- 实时任务列表
- Worker 状态
- 任务执行历史
- 队列深度
- 任务成功/失败率

### 使用 Celery CLI
```bash
# 查看活跃任务
celery -A scheduler.celery_app inspect active

# 查看 Worker 统计
celery -A scheduler.celery_app inspect stats

# 查看已注册任务
celery -A scheduler.celery_app inspect registered
```

## 下一步

1. 集成到 FastAPI (创建 API 端点)
2. 实现 AI 分析功能 (Kimi API)
3. 添加邮件通知
4. 实现更详细的进度追踪

## 相关文档

- [README.md](README.md) - 详细使用文档
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 实现总结
- [Celery 官方文档](https://docs.celeryq.dev/)
