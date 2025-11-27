# Task Scheduler Module

## Overview

This module provides asynchronous task processing using Celery + Redis for the competitor analysis system.

## Features

### Async Tasks
1. **crawl_task** - Crawl competitor websites for activities
2. **generate_report_task** - Generate PDF reports
3. **analyze_task** - Main analysis workflow (crawl + AI + report)

### Periodic Tasks
1. **weekly_crawl_task** - Auto-crawl all enabled competitors weekly
2. **monthly_report_task** - Generate monthly trend reports

### Task Management
- Priority queues (high/default/low)
- Automatic retry on failure (max 3 retries)
- Timeout handling (3 minutes per task)
- Task status tracking
- Queue statistics

## Architecture

```
FastAPI --> Celery Tasks --> Redis Queue --> Celery Workers
                                                  |
                                                  v
                                          Database + PDF Files
```

## Configuration

### Celery Settings (celeryconfig.py)
- Broker: Redis (localhost:6379/0)
- Result Backend: Redis
- Task timeout: 180 seconds (3 minutes)
- Max retries: 3
- Concurrency: 4 workers

### Queue Priority
- **high_priority**: analyze_task (priority 10)
- **default**: crawl_task, generate_report_task (priority 5)
- **low_priority**: weekly/monthly tasks (priority 1)

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Ensure Redis is running
sudo systemctl start redis
```

## Usage

### Start Services

```bash
# 1. Start Celery worker
cd /home/speak/craw/backend/scheduler
./start_worker.sh

# 2. Start Celery beat (for periodic tasks)
./start_beat.sh

# 3. Start Flower monitoring (optional)
./start_flower.sh
```

### Stop Services

```bash
./stop_all.sh
```

### Submit Tasks Programmatically

```python
from scheduler.tasks import analyze_task, crawl_task

# Submit analysis task
result = analyze_task.delay(task_id=1)

# Check status
print(result.state)  # PENDING, STARTED, SUCCESS, FAILURE
print(result.result)  # Task result when completed

# Submit crawl task with priority
result = crawl_task.apply_async(
    args=[competitor_id, start_date, end_date],
    queue='high_priority'
)
```

### Monitor Tasks

```python
from scheduler.task_manager import task_manager

# Get task status
status = task_manager.get_task_status(task_id)

# Get queue statistics
stats = task_manager.get_queue_stats()

# Get active tasks count
count = task_manager.get_active_tasks_count()

# Get failed tasks
failed = task_manager.get_failed_tasks(limit=10)
```

### Flower Web UI

Access Flower monitoring dashboard:
- URL: http://localhost:5555
- View active tasks, workers, queues
- Monitor task execution time
- Inspect task results

## Task Status Flow

```
pending --> processing --> completed
                      \--> failed
```

## Error Handling

### Automatic Retry
- Network errors: Retry up to 3 times with 60s delay
- Temporary failures: Exponential backoff
- Permanent failures: Mark as failed in database

### Timeout Handling
- Soft timeout: 180 seconds (graceful shutdown)
- Hard timeout: 200 seconds (force kill)

### Error Notification
- Failed tasks logged to celery_worker.log
- Error messages stored in database
- Can integrate with email/Slack notifications

## Testing

```bash
# Run all tests
pytest scheduler/tests/ -v

# Run specific test file
pytest scheduler/tests/test_crawl_task.py -v

# Run with coverage
pytest scheduler/tests/ --cov=scheduler --cov-report=html
```

## Logs

- Worker log: `/home/speak/craw/logs/celery_worker.log`
- Beat log: `/home/speak/craw/logs/celery_beat.log`
- Flower log: `/home/speak/craw/logs/flower.log`

## Troubleshooting

### Worker not starting
```bash
# Check Redis connection
redis-cli ping

# Check Python path
echo $PYTHONPATH

# Check logs
tail -f /home/speak/craw/logs/celery_worker.log
```

### Tasks stuck in PENDING
- Ensure worker is running
- Check queue name matches configuration
- Verify Redis connection

### High memory usage
- Reduce worker concurrency
- Lower max-tasks-per-child
- Add more workers instead of increasing concurrency

## Performance Optimization

### Scaling Workers
```bash
# Horizontal scaling: Multiple workers
celery -A scheduler.celery_app worker --concurrency=4 &
celery -A scheduler.celery_app worker --concurrency=4 &

# Vertical scaling: More concurrency
celery -A scheduler.celery_app worker --concurrency=8
```

### Resource Limits
- Current: 4 concurrent tasks per worker
- Memory: ~200MB per worker
- CPU: Moderate (mostly I/O bound)

## Production Deployment

### Systemd Service (Recommended)

Create `/etc/systemd/system/celery-worker.service`:
```ini
[Unit]
Description=Celery Worker
After=network.target redis.target

[Service]
Type=forking
User=speak
Group=speak
WorkingDirectory=/home/speak/craw/backend
Environment=PYTHONPATH=/home/speak/craw/backend
ExecStart=/home/speak/craw/backend/scheduler/start_worker.sh
ExecStop=/bin/kill -s TERM $MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable celery-worker
sudo systemctl start celery-worker
sudo systemctl status celery-worker
```

## API Integration

See FastAPI endpoints for task submission:
- `POST /api/analyze` - Submit analysis task
- `GET /api/tasks/{id}` - Get task status
- `GET /api/reports/{id}` - Download report

## Security

- Redis should not be exposed to public network
- Use Redis password in production
- Sanitize user inputs before task submission
- Rate limit task submissions

## License

Internal use only - AK Company
