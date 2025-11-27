# 友商市场活动竞争分析系统 - 部署文档

## 目录
- [系统要求](#系统要求)
- [SSL 证书申请](#ssl-证书申请)
- [首次部署](#首次部署)
- [日常部署](#日常部署)
- [服务管理](#服务管理)
- [故障排查](#故障排查)
- [备份与恢复](#备份与恢复)

---

## 系统要求

### 软件依赖
- **操作系统**: Ubuntu 20.04+ / Debian 11+
- **Python**: 3.10+
- **Node.js**: 16.x+ (前端构建)
- **Nginx**: 1.18+
- **Redis**: 7.0+
- **Certbot**: 最新版本

### 硬件建议
- **CPU**: 2核+
- **内存**: 4GB+
- **磁盘**: 20GB+

---

## SSL 证书申请

系统域名: `speak.linapp.fun`

### 步骤 1: 安装 Certbot

```bash
sudo apt update
sudo apt install certbot python3-certbot-nginx -y
```

### 步骤 2: 临时使用 HTTP-only 配置

在申请 SSL 证书前,先部署 HTTP-only 配置:

```bash
# 备份现有配置
sudo cp /etc/nginx/sites-available/speak.linapp.fun /etc/nginx/sites-available/speak.linapp.fun.backup

# 使用临时 HTTP 配置
sudo cp /home/speak/craw/nginx_config_http_only.conf /etc/nginx/sites-available/speak.linapp.fun

# 测试配置
sudo nginx -t

# 重载 Nginx
sudo systemctl reload nginx
```

### 步骤 3: 申请 SSL 证书

```bash
sudo certbot certonly --nginx -d speak.linapp.fun
```

按提示操作:
1. 输入邮箱地址(用于证书到期提醒)
2. 同意服务条款
3. 选择是否接收 EFF 新闻

### 步骤 4: 切换到完整 HTTPS 配置

证书申请成功后,恢复完整配置:

```bash
# 使用完整的 HTTPS 配置
sudo cp /home/speak/craw/nginx_config_temp.conf /etc/nginx/sites-available/speak.linapp.fun

# 测试配置
sudo nginx -t

# 重载 Nginx
sudo systemctl reload nginx
```

### 步骤 5: 验证 SSL 证书

```bash
# 检查证书
sudo ls -la /etc/letsencrypt/live/speak.linapp.fun/

# 查看证书到期时间
sudo openssl x509 -enddate -noout -in /etc/letsencrypt/live/speak.linapp.fun/fullchain.pem
```

### SSL 证书自动续期

Certbot 会自动配置定时任务续期证书:

```bash
# 测试自动续期
sudo certbot renew --dry-run

# 查看续期定时任务
sudo systemctl status certbot.timer
```

---

## 首次部署

### 步骤 1: 准备环境

```bash
# 安装系统依赖
sudo apt update
sudo apt install python3 python3-pip python3-venv nodejs npm nginx redis-server -y

# 启动 Redis
sudo systemctl start redis-server
sudo systemctl enable redis-server

# 验证 Redis
redis-cli ping  # 应返回 PONG
```

### 步骤 2: 配置环境变量

编辑后端配置文件:

```bash
cd /home/speak/craw/backend
nano .env
```

设置以下变量:

```env
DATABASE_URL=sqlite:///./data/competitor_analysis.db
REDIS_URL=redis://localhost:6379/0
KIMI_API_KEY=sk-your-actual-kimi-api-key-here
KIMI_API_BASE=https://api.moonshot.cn/v1
API_PORT=38888
```

保存并退出(Ctrl+X, Y, Enter)

### 步骤 3: 创建虚拟环境

```bash
cd /home/speak/craw
python3 -m venv venv
source venv/bin/activate
```

### 步骤 4: 安装 Python 依赖

```bash
cd backend
pip install --upgrade pip
pip install -r requirements.txt
```

### 步骤 5: 初始化数据库

```bash
# 确保 data 目录存在
mkdir -p /home/speak/craw/data

# 初始化数据库(如果有初始化脚本)
python -c "from database import init_db; init_db()"
```

### 步骤 6: 构建前端

```bash
cd /home/speak/craw/frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 验证构建结果
ls -la dist/
```

### 步骤 7: 安装 systemd 服务

```bash
# 复制服务文件
sudo cp /home/speak/craw/backend.service /etc/systemd/system/
sudo cp /home/speak/craw/celery-worker.service /etc/systemd/system/
sudo cp /home/speak/craw/celery-beat.service /etc/systemd/system/

# 重载 systemd
sudo systemctl daemon-reload

# 启用服务(开机自启)
sudo systemctl enable backend.service
sudo systemctl enable celery-worker.service
sudo systemctl enable celery-beat.service
```

### 步骤 8: 启动所有服务

```bash
cd /home/speak/craw
./start_services.sh
```

### 步骤 9: 验证部署

```bash
# 检查服务状态
./check_status.sh

# 测试 API
curl http://localhost:38888/health

# 访问网站
# 打开浏览器访问: https://speak.linapp.fun
```

---

## 日常部署

使用自动化部署脚本:

```bash
cd /home/speak/craw
./deploy.sh
```

该脚本会自动:
1. 拉取最新代码(如果是 git 仓库)
2. 安装/更新依赖
3. 构建前端
4. 重启所有服务
5. 重载 Nginx
6. 显示服务状态

---

## 服务管理

### 管理脚本

| 脚本 | 功能 |
|------|------|
| `./start_services.sh` | 启动所有服务 |
| `./stop_services.sh` | 停止所有服务 |
| `./restart_services.sh` | 重启所有服务 |
| `./check_status.sh` | 检查系统状态 |
| `./deploy.sh` | 自动化部署 |

### 单个服务管理

```bash
# 启动
sudo systemctl start backend.service
sudo systemctl start celery-worker.service
sudo systemctl start celery-beat.service

# 停止
sudo systemctl stop backend.service
sudo systemctl stop celery-worker.service
sudo systemctl stop celery-beat.service

# 重启
sudo systemctl restart backend.service
sudo systemctl restart celery-worker.service
sudo systemctl restart celery-beat.service

# 查看状态
sudo systemctl status backend.service
sudo systemctl status celery-worker.service
sudo systemctl status celery-beat.service

# 查看日志
sudo journalctl -u backend.service -f
sudo journalctl -u celery-worker.service -f
sudo journalctl -u celery-beat.service -f
```

### Nginx 管理

```bash
# 测试配置
sudo nginx -t

# 重载配置(不中断服务)
sudo systemctl reload nginx

# 重启 Nginx
sudo systemctl restart nginx

# 查看错误日志
sudo tail -f /var/log/nginx/speak.linapp.fun.error.log

# 查看访问日志
sudo tail -f /var/log/nginx/speak.linapp.fun.access.log
```

### Redis 管理

```bash
# 查看状态
sudo systemctl status redis-server

# 连接 Redis CLI
redis-cli

# 查看所有键
redis-cli KEYS '*'

# 清空缓存
redis-cli FLUSHALL
```

---

## 故障排查

### 问题 1: Backend 启动失败

**症状**: `sudo systemctl status backend.service` 显示 failed

**排查步骤**:

```bash
# 查看详细日志
sudo journalctl -u backend.service -n 50 --no-pager

# 常见原因:
# 1. 端口 38888 已被占用
sudo netstat -tulpn | grep 38888
sudo lsof -i :38888

# 2. 虚拟环境路径错误
ls -la /home/speak/craw/venv/bin/uvicorn

# 3. 依赖未安装
source /home/speak/craw/venv/bin/activate
pip list

# 4. 数据库文件权限问题
ls -la /home/speak/craw/data/
```

### 问题 2: Celery Worker 无法连接 Redis

**症状**: Celery 日志显示连接错误

**排查步骤**:

```bash
# 检查 Redis 是否运行
sudo systemctl status redis-server
redis-cli ping

# 检查 Redis 配置
redis-cli CONFIG GET bind
redis-cli CONFIG GET port

# 测试连接
redis-cli -h localhost -p 6379 ping
```

### 问题 3: Nginx 502 Bad Gateway

**症状**: 访问网站返回 502 错误

**排查步骤**:

```bash
# 检查 Backend 是否运行
sudo systemctl status backend.service
curl http://localhost:38888/health

# 检查 Nginx 错误日志
sudo tail -f /var/log/nginx/speak.linapp.fun.error.log

# 检查 SELinux (如果启用)
sudo getenforce
sudo setsebool -P httpd_can_network_connect 1
```

### 问题 4: 前端页面空白

**排查步骤**:

```bash
# 检查前端构建文件
ls -la /home/speak/craw/frontend/dist/

# 检查 Nginx 配置
sudo nginx -t
cat /etc/nginx/sites-available/speak.linapp.fun

# 查看浏览器控制台错误
# 按 F12 打开开发者工具,查看 Console 和 Network 标签
```

### 问题 5: SSL 证书错误

**排查步骤**:

```bash
# 检查证书文件
sudo ls -la /etc/letsencrypt/live/speak.linapp.fun/

# 测试 SSL 配置
sudo nginx -t

# 检查证书有效期
sudo openssl x509 -enddate -noout -in /etc/letsencrypt/live/speak.linapp.fun/fullchain.pem

# 手动续期证书
sudo certbot renew --force-renewal
```

---

## 备份与恢复

### 备份内容

1. **数据库**: `/home/speak/craw/data/competitor_analysis.db`
2. **配置文件**: `/home/speak/craw/backend/.env`
3. **Nginx 配置**: `/etc/nginx/sites-available/speak.linapp.fun`
4. **SSL 证书**: `/etc/letsencrypt/live/speak.linapp.fun/`

### 备份脚本

```bash
#!/bin/bash
BACKUP_DIR="/home/speak/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/craw_backup_$DATE.tar.gz"

mkdir -p "$BACKUP_DIR"

tar -czf "$BACKUP_FILE" \
    /home/speak/craw/data/ \
    /home/speak/craw/backend/.env \
    /etc/nginx/sites-available/speak.linapp.fun

echo "Backup created: $BACKUP_FILE"
```

### 恢复步骤

```bash
# 停止服务
./stop_services.sh

# 恢复数据库
cp /path/to/backup/competitor_analysis.db /home/speak/craw/data/

# 恢复配置
cp /path/to/backup/.env /home/speak/craw/backend/
cp /path/to/backup/speak.linapp.fun /etc/nginx/sites-available/

# 重载 Nginx
sudo nginx -t && sudo systemctl reload nginx

# 启动服务
./start_services.sh
```

---

## 性能优化

### Nginx 缓存配置

编辑 `/etc/nginx/sites-available/speak.linapp.fun`,添加:

```nginx
# 静态文件缓存
location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

### Uvicorn Workers

增加 Backend workers 数量(根据 CPU 核心数):

编辑 `/etc/systemd/system/backend.service`:

```ini
ExecStart=/home/speak/craw/venv/bin/uvicorn main:app --host 0.0.0.0 --port 38888 --workers 4
```

重启服务:

```bash
sudo systemctl daemon-reload
sudo systemctl restart backend.service
```

### Celery Concurrency

增加 Celery worker 并发数:

编辑 `/etc/systemd/system/celery-worker.service`:

```ini
ExecStart=/home/speak/craw/venv/bin/celery -A celery_app worker --loglevel=info --concurrency=4
```

---

## 监控与日志

### 日志位置

| 服务 | 日志位置 |
|------|----------|
| Backend | `journalctl -u backend.service` |
| Celery Worker | `journalctl -u celery-worker.service` |
| Celery Beat | `journalctl -u celery-beat.service` |
| Nginx Access | `/var/log/nginx/speak.linapp.fun.access.log` |
| Nginx Error | `/var/log/nginx/speak.linapp.fun.error.log` |

### 实时监控

```bash
# 查看实时日志
sudo journalctl -u backend.service -f

# 查看最近 100 行日志
sudo journalctl -u backend.service -n 100

# 查看特定时间范围日志
sudo journalctl -u backend.service --since "2025-11-20 10:00:00" --until "2025-11-20 11:00:00"
```

---

## 安全建议

1. **防火墙配置**:
   ```bash
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw enable
   ```

2. **定期更新系统**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

3. **API 密钥保护**:
   - 确保 `.env` 文件权限为 600
   - 不要将 API 密钥提交到版本控制

4. **SSL 证书监控**:
   - 设置证书到期提醒
   - 确保自动续期正常工作

---

## 常用命令速查

```bash
# 快速检查系统状态
./check_status.sh

# 重启所有服务
./restart_services.sh

# 查看 Backend 日志
sudo journalctl -u backend.service -f

# 重载 Nginx
sudo systemctl reload nginx

# 清空 Redis 缓存
redis-cli FLUSHALL

# 测试 API
curl http://localhost:38888/health
curl https://speak.linapp.fun/api/competitors
```

---

## 联系与支持

- **项目目录**: `/home/speak/craw/`
- **配置文件**: `/home/speak/craw/backend/.env`
- **Nginx 配置**: `/etc/nginx/sites-available/speak.linapp.fun`
- **SSL 证书**: `/etc/letsencrypt/live/speak.linapp.fun/`

---

**最后更新**: 2025-11-20
