#!/bin/bash

###############################################################################
# Competitor Analysis System - Restart All Services
###############################################################################

set -e

# Colors
GREEN='\033[0;32m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Restarting All Services${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Restart services
log_info "Restarting Backend service..."
sudo systemctl restart backend.service

log_info "Restarting Celery Worker..."
sudo systemctl restart celery-worker.service

log_info "Restarting Celery Beat..."
sudo systemctl restart celery-beat.service

# Wait for services to stabilize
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
log_info "All services restarted successfully!"
echo ""
