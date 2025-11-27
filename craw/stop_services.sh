#!/bin/bash

###############################################################################
# Competitor Analysis System - Stop All Services
###############################################################################

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Stopping All Services${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Stop Celery Beat
log_info "Stopping Celery Beat..."
if systemctl is-active --quiet celery-beat.service; then
    sudo systemctl stop celery-beat.service
    log_info "Celery Beat stopped"
else
    log_warn "Celery Beat is not running"
fi

# Stop Celery Worker
log_info "Stopping Celery Worker..."
if systemctl is-active --quiet celery-worker.service; then
    sudo systemctl stop celery-worker.service
    log_info "Celery Worker stopped"
else
    log_warn "Celery Worker is not running"
fi

# Stop Backend
log_info "Stopping Backend service..."
if systemctl is-active --quiet backend.service; then
    sudo systemctl stop backend.service
    log_info "Backend service stopped"
else
    log_warn "Backend service is not running"
fi

# Check status
echo ""
log_info "Service Status:"
echo "----------------------------------------"
systemctl is-active backend.service || echo "Backend: inactive"
systemctl is-active celery-worker.service || echo "Celery Worker: inactive"
systemctl is-active celery-beat.service || echo "Celery Beat: inactive"
echo "----------------------------------------"

echo ""
log_info "All services stopped successfully!"
echo ""
