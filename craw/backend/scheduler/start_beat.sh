#!/bin/bash

# Start Celery Beat Script
# This script starts the Celery beat scheduler for periodic tasks

# Set working directory
cd /home/speak/craw/backend

# Set environment variables
export PYTHONPATH=/home/speak/craw/backend:$PYTHONPATH

# Start Celery beat
echo "Starting Celery beat scheduler..."
celery -A scheduler.celery_app beat \
    --loglevel=info \
    --logfile=/home/speak/craw/logs/celery_beat.log \
    --pidfile=/home/speak/craw/logs/celery_beat.pid \
    --schedule=/home/speak/craw/data/celerybeat-schedule

# To run in background, add: &
# To stop: kill $(cat /home/speak/craw/logs/celery_beat.pid)
