#!/bin/bash

# Stop All Celery Processes Script

echo "Stopping Celery worker..."
if [ -f /home/speak/craw/logs/celery_worker.pid ]; then
    kill $(cat /home/speak/craw/logs/celery_worker.pid)
    rm /home/speak/craw/logs/celery_worker.pid
    echo "Celery worker stopped"
else
    echo "Celery worker PID file not found"
fi

echo "Stopping Celery beat..."
if [ -f /home/speak/craw/logs/celery_beat.pid ]; then
    kill $(cat /home/speak/craw/logs/celery_beat.pid)
    rm /home/speak/craw/logs/celery_beat.pid
    echo "Celery beat stopped"
else
    echo "Celery beat PID file not found"
fi

echo "Stopping Flower..."
pkill -f "celery.*flower"
echo "Flower stopped"

echo "All Celery processes stopped"
