#!/bin/bash

###############################################################################
# Competitor Analysis System - Deployment Script
# This script automates the deployment process
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project paths
PROJECT_DIR="/home/speak/craw"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
VENV_DIR="$PROJECT_DIR/venv"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Competitor Analysis System Deployment${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Function to print colored messages
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    log_error "Please do not run this script as root"
    exit 1
fi

# Step 1: Pull latest code (if git repo exists)
if [ -d "$PROJECT_DIR/.git" ]; then
    log_info "Pulling latest code from git..."
    cd "$PROJECT_DIR"
    git pull origin main || log_warn "Git pull failed or not configured"
else
    log_warn "Not a git repository, skipping git pull"
fi

# Step 2: Setup Python virtual environment
log_info "Setting up Python virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    log_info "Virtual environment created"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Step 3: Install/Update backend dependencies
log_info "Installing backend dependencies..."
cd "$BACKEND_DIR"
pip install --upgrade pip
pip install -r requirements.txt

# Step 4: Initialize database
log_info "Initializing database..."
mkdir -p "$PROJECT_DIR/data"
python -c "from database import init_db; init_db()" || log_warn "Database initialization skipped or failed"

# Step 5: Build frontend (if package.json exists)
if [ -f "$FRONTEND_DIR/package.json" ]; then
    log_info "Building frontend..."
    cd "$FRONTEND_DIR"

    # Install Node.js dependencies
    if command -v npm &> /dev/null; then
        npm install
        npm run build
        log_info "Frontend built successfully"
    else
        log_error "npm not found. Please install Node.js"
        exit 1
    fi
else
    log_warn "Frontend package.json not found, skipping frontend build"
fi

# Step 6: Install systemd service files
log_info "Installing systemd service files..."
sudo cp "$PROJECT_DIR/backend.service" /etc/systemd/system/
sudo cp "$PROJECT_DIR/celery-worker.service" /etc/systemd/system/
sudo cp "$PROJECT_DIR/celery-beat.service" /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Step 7: Restart services
log_info "Restarting services..."

# Backend service
if systemctl is-active --quiet backend.service; then
    sudo systemctl restart backend.service
    log_info "Backend service restarted"
else
    log_warn "Backend service not running, use 'sudo systemctl start backend.service' to start"
fi

# Celery worker
if systemctl is-active --quiet celery-worker.service; then
    sudo systemctl restart celery-worker.service
    log_info "Celery worker restarted"
else
    log_warn "Celery worker not running, use 'sudo systemctl start celery-worker.service' to start"
fi

# Celery beat
if systemctl is-active --quiet celery-beat.service; then
    sudo systemctl restart celery-beat.service
    log_info "Celery beat restarted"
else
    log_warn "Celery beat not running, use 'sudo systemctl start celery-beat.service' to start"
fi

# Step 8: Reload Nginx
log_info "Reloading Nginx configuration..."
sudo nginx -t && sudo systemctl reload nginx
log_info "Nginx reloaded"

# Step 9: Check service status
echo ""
log_info "Service Status:"
echo "----------------------------------------"
sudo systemctl status backend.service --no-pager -l || true
echo "----------------------------------------"
sudo systemctl status celery-worker.service --no-pager -l || true
echo "----------------------------------------"
sudo systemctl status celery-beat.service --no-pager -l || true
echo "----------------------------------------"

echo ""
log_info "Deployment completed successfully!"
log_info "Access the application at: https://speak.linapp.fun"
echo ""
