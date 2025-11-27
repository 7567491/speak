#!/bin/bash

###############################################################################
# Competitor Analysis System - Check Status
###############################################################################

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}System Status Check${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Function to check service status
check_service() {
    local service=$1
    local name=$2

    if systemctl is-active --quiet "$service"; then
        echo -e "${GREEN}✓${NC} $name: ${GREEN}Running${NC}"
    else
        echo -e "${RED}✗${NC} $name: ${RED}Stopped${NC}"
    fi
}

# Check Redis
echo "=== Dependencies ==="
check_service "redis-server" "Redis Server" || check_service "redis" "Redis"
echo ""

# Check application services
echo "=== Application Services ==="
check_service "backend.service" "FastAPI Backend"
check_service "celery-worker.service" "Celery Worker"
check_service "celery-beat.service" "Celery Beat"
check_service "nginx" "Nginx"
echo ""

# Check ports
echo "=== Port Usage ==="
if netstat -tuln 2>/dev/null | grep -q ":38888"; then
    echo -e "${GREEN}✓${NC} Port 38888 (Backend): In use"
else
    echo -e "${YELLOW}⚠${NC} Port 38888 (Backend): Not listening"
fi

if netstat -tuln 2>/dev/null | grep -q ":6379"; then
    echo -e "${GREEN}✓${NC} Port 6379 (Redis): In use"
else
    echo -e "${YELLOW}⚠${NC} Port 6379 (Redis): Not listening"
fi

if netstat -tuln 2>/dev/null | grep -q ":443"; then
    echo -e "${GREEN}✓${NC} Port 443 (HTTPS): In use"
else
    echo -e "${YELLOW}⚠${NC} Port 443 (HTTPS): Not listening"
fi
echo ""

# Check SSL certificate
echo "=== SSL Certificate ==="
if [ -f "/etc/letsencrypt/live/speak.linapp.fun/fullchain.pem" ]; then
    echo -e "${GREEN}✓${NC} SSL certificate exists"
    EXPIRY=$(sudo openssl x509 -enddate -noout -in /etc/letsencrypt/live/speak.linapp.fun/fullchain.pem 2>/dev/null | cut -d= -f2)
    echo "  Expires: $EXPIRY"
else
    echo -e "${RED}✗${NC} SSL certificate not found"
    echo "  Run: sudo certbot certonly --nginx -d speak.linapp.fun"
fi
echo ""

# Check logs
echo "=== Recent Logs (last 5 lines) ==="
echo "--- Backend ---"
sudo journalctl -u backend.service -n 5 --no-pager 2>/dev/null || echo "No logs available"
echo ""
echo "--- Celery Worker ---"
sudo journalctl -u celery-worker.service -n 5 --no-pager 2>/dev/null || echo "No logs available"
echo ""

# Health check
echo "=== Health Check ==="
if curl -sf http://localhost:38888/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Backend health check: OK"
else
    echo -e "${RED}✗${NC} Backend health check: Failed"
fi
echo ""

echo -e "${GREEN}========================================${NC}"
echo "Access: https://speak.linapp.fun"
echo "API Docs: https://speak.linapp.fun/docs"
echo -e "${GREEN}========================================${NC}"
