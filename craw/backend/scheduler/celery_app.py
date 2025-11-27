"""
Celery application initialization
"""
from celery import Celery

# Create Celery app
app = Celery('scheduler')

# Load configuration
app.config_from_object('scheduler.celeryconfig')

# Auto-discover tasks
app.autodiscover_tasks(['scheduler'])

@app.task(bind=True)
def debug_task(self):
    """Debug task for testing"""
    print(f'Request: {self.request!r}')
