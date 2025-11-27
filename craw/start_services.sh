#!/bin/bash

###############################################################################
# Competitor Analysis System - Start All Services
###############################################################################

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Starting All Services${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check Redis
log_info "Checking Redis..."
if systemctl is-active --quiet redis-server || systemctl is-active --quiet redis; then
    log_info "Redis is running"
else
    log_error "Redis is not running. Please start Redis first:"
    echo "  sudo systemctl start redis-server"
    exit 1
fi

# Start Backend
log_info "Starting Backend service..."
sudo systemctl start backend.service
sudo systemctl enable backend.service
log_info "Backend service started"

# Start Celery Worker
log_info "Starting Celery Worker..."
sudo systemctl start celery-worker.service
sudo systemctl enable celery-worker.service
log_info "Celery Worker started"

# Start Celery Beat
log_info "Starting Celery Beat..."
sudo systemctl start celery-beat.service
sudo systemctl enable celery-beat.service
log_info "Celery Beat started"

# Wait a moment for services to start
sleep 2

# Check status
echo ""
log_info "Service Status:"
echo "----------------------------------------"
sudo systemctl status backend.service --no-pager -l | head -n 10
echo "----------------------------------------"
sudo systemctl status celery-worker.service --no-pager -l | head -n 10
echo "----------------------------------------"
sudo systemctl status celery-beat.service --no-pager -l | head -n 10
echo "----------------------------------------"

echo ""
log_info "All services started successfully!"
log_info "Access the application at: https://speak.linapp.fun"
log_info ""
log_info "To view logs:"
log_info "  Backend:      sudo journalctl -u backend.service -f"
log_info "  Celery Worker: sudo journalctl -u celery-worker.service -f"
log_info "  Celery Beat:   sudo journalctl -u celery-beat.service -f"
echo ""
