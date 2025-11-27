#!/bin/bash

# Start Flower Monitoring Script
# This script starts Flower for monitoring Celery tasks

# Set working directory
cd /home/speak/craw/backend

# Set environment variables
export PYTHONPATH=/home/speak/craw/backend:$PYTHONPATH

# Start Flower
echo "Starting Flower monitoring on http://localhost:5555"
celery -A scheduler.celery_app flower \
    --port=5555 \
    --broker=redis://localhost:6379/0 \
    --logfile=/home/speak/craw/logs/flower.log

# Access Flower at: http://localhost:5555
