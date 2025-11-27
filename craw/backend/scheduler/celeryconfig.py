"""
Celery configuration for task scheduling
"""
from kombu import Queue, Exchange

# Redis broker and backend
broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'

# Timezone
timezone = 'Asia/Shanghai'
enable_utc = True

# Task serialization
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']

# Task result expiration (7 days)
result_expires = 60 * 60 * 24 * 7

# Task tracking
task_track_started = True
task_send_sent_event = True

# Task timeout settings (3 minutes max for single task)
task_soft_time_limit = 180  # 3 minutes
task_time_limit = 200  # 3 minutes 20 seconds (hard limit)

# Task retry settings
task_acks_late = True
task_reject_on_worker_lost = True
task_default_retry_delay = 60  # 1 minute
task_max_retries = 3

# Worker settings
worker_prefetch_multiplier = 4
worker_max_tasks_per_child = 1000

# Queue configuration with priority
task_queues = (
    Queue('default', Exchange('default'), routing_key='default', priority=5),
    Queue('high_priority', Exchange('high_priority'), routing_key='high', priority=10),
    Queue('low_priority', Exchange('low_priority'), routing_key='low', priority=1),
)

task_default_queue = 'default'
task_default_exchange = 'default'
task_default_routing_key = 'default'

# Task routes
task_routes = {
    'scheduler.tasks.analyze_task': {'queue': 'high_priority'},
    'scheduler.tasks.crawl_task': {'queue': 'default'},
    'scheduler.tasks.generate_report_task': {'queue': 'default'},
    'scheduler.tasks.weekly_crawl_task': {'queue': 'low_priority'},
    'scheduler.tasks.monthly_report_task': {'queue': 'low_priority'},
}

# Celery Beat schedule for periodic tasks
beat_schedule = {
    'weekly-crawl-competitors': {
        'task': 'scheduler.tasks.weekly_crawl_task',
        'schedule': 60.0 * 60.0 * 24.0 * 7.0,  # Every week (7 days)
        'options': {'queue': 'low_priority'},
    },
    'monthly-trend-report': {
        'task': 'scheduler.tasks.monthly_report_task',
        'schedule': 60.0 * 60.0 * 24.0 * 30.0,  # Every month (30 days)
        'options': {'queue': 'low_priority'},
    },
}

# Logging
worker_log_format = '[%(asctime)s: %(levelname)s/%(processName)s] %(message)s'
worker_task_log_format = '[%(asctime)s: %(levelname)s/%(processName)s][%(task_name)s(%(task_id)s)] %(message)s'
