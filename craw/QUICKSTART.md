# 快速启动指南

## SSL 证书申请(首次部署必须)

```bash
# 1. 使用临时 HTTP 配置
sudo cp /home/speak/craw/nginx_config_http_only.conf /etc/nginx/sites-available/speak.linapp.fun
sudo nginx -t && sudo systemctl reload nginx

# 2. 申请 SSL 证书
sudo certbot certonly --nginx -d speak.linapp.fun

# 3. 切换到完整 HTTPS 配置
sudo cp /home/speak/craw/nginx_config_temp.conf /etc/nginx/sites-available/speak.linapp.fun
sudo nginx -t && sudo systemctl reload nginx
```

## 首次部署

```bash
# 1. 安装依赖
sudo apt update
sudo apt install python3 python3-pip python3-venv nodejs npm nginx redis-server -y

# 2. 启动 Redis
sudo systemctl start redis-server
sudo systemctl enable redis-server

# 3. 配置 API 密钥
nano /home/speak/craw/backend/.env
# 设置: KIMI_API_KEY=sk-your-actual-key

# 4. 创建虚拟环境
cd /home/speak/craw
python3 -m venv venv

# 5. 安装后端依赖
source venv/bin/activate
cd backend
pip install --upgrade pip
pip install -r requirements.txt

# 6. 初始化数据库
mkdir -p /home/speak/craw/data
python -c "from database import init_db; init_db()"

# 7. 构建前端(如果存在)
cd /home/speak/craw/frontend
npm install
npm run build

# 8. 安装服务
sudo cp /home/speak/craw/*.service /etc/systemd/system/
sudo systemctl daemon-reload

# 9. 启动所有服务
cd /home/speak/craw
./start_services.sh

# 10. 检查状态
./check_status.sh
```

## 日常使用

```bash
# 自动化部署(更新代码后)
cd /home/speak/craw
./deploy.sh

# 启动所有服务
./start_services.sh

# 停止所有服务
./stop_services.sh

# 重启所有服务
./restart_services.sh

# 检查系统状态
./check_status.sh
```

## 单个服务管理

```bash
# Backend
sudo systemctl start/stop/restart/status backend.service

# Celery Worker
sudo systemctl start/stop/restart/status celery-worker.service

# Celery Beat
sudo systemctl start/stop/restart/status celery-beat.service

# 查看日志
sudo journalctl -u backend.service -f
```

## 访问地址

- **网站**: https://speak.linapp.fun
- **API 文档**: https://speak.linapp.fun/docs
- **健康检查**: http://localhost:38888/health

## 常见问题

### Backend 无法启动
```bash
# 查看日志
sudo journalctl -u backend.service -n 50

# 检查端口
sudo netstat -tulpn | grep 38888
```

### Nginx 502 错误
```bash
# 检查 Backend
curl http://localhost:38888/health

# 查看 Nginx 日志
sudo tail -f /var/log/nginx/speak.linapp.fun.error.log
```

### Redis 连接失败
```bash
# 启动 Redis
sudo systemctl start redis-server

# 测试连接
redis-cli ping
```

## 文件位置

- **项目目录**: `/home/speak/craw/`
- **后端配置**: `/home/speak/craw/backend/.env`
- **前端构建**: `/home/speak/craw/frontend/dist/`
- **数据库**: `/home/speak/craw/data/competitor_analysis.db`
- **Nginx 配置**: `/etc/nginx/sites-available/speak.linapp.fun`
- **SSL 证书**: `/etc/letsencrypt/live/speak.linapp.fun/`
- **日志**: `journalctl -u <service-name>`

详细文档: 查看 `README_DEPLOY.md`
