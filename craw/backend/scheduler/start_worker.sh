#!/bin/bash

# Start Celery Worker Script
# This script starts the Celery worker for processing tasks

# Set working directory
cd /home/speak/craw/backend

# Set environment variables
export PYTHONPATH=/home/speak/craw/backend:$PYTHONPATH

# Start Celery worker
echo "Starting Celery worker..."
celery -A scheduler.celery_app worker \
    --loglevel=info \
    --concurrency=4 \
    --max-tasks-per-child=100 \
    --logfile=/home/speak/craw/logs/celery_worker.log \
    --pidfile=/home/speak/craw/logs/celery_worker.pid

# To run in background, add: &
# To stop: kill $(cat /home/speak/craw/logs/celery_worker.pid)
