# 技术设计文档

## 基本信息
- **项目**: 友商市场活动竞争分析系统
- **架构师**: Jack | **版本**: 1.0 | **日期**: 2025-11-20

## 技术栈
- **前端**: Vue 3 + Vite + Element Plus + TypeScript
- **后端**: Python 3.10 + FastAPI 0.109+ (端口38888)
- **数据**: SQLite 3 + Redis 6 + SQLAlchemy 2.0
- **爬虫**: BeautifulSoup4 + requests (AWS/Azure适配器)
- **AI**: Kimi API (moonshot-v1-8k, 0.01元/1K tokens)
- **任务**: Celery 5.3 + Beat + Flower监控
- **PDF**: ReportLab 4.0 + Matplotlib 3.8 + SimHei中文字体

## 系统架构
```
浏览器 → Nginx(HTTPS) → Vue前端 ↔ FastAPI:38888
                           ↓
         爬虫 + Kimi AI + SQLite + PDF生成
```

## 数据库设计 (6表)
- **competitors**: 友商信息 (id, name, website, enabled)
- **customers**: 客户信息 (id, name, industry)
- **activities**: 市场活动 (id, competitor_id, customer_id, title, content, date, url)
- **participants**: 参与人员 (id, activity_id, name, title)
- **interests**: 兴趣分析 (id, customer_id, topic, weight)
- **analysis_tasks**: 分析任务 (id, customer_name, status, report_path)

## API接口 (7个)
- `GET /api/health` - 健康检查
- `GET /api/competitors` - 获取友商列表
- `POST /api/competitors` - 添加新友商
- `POST /api/analyze` - 提交分析任务
- `GET /api/tasks/{id}` - 查询任务状态
- `GET /api/reports` - 获取报告列表
- `GET /api/reports/{id}` - 下载PDF报告

**API文档**: http://localhost:38888/docs

## 部署架构
- **域名**: speak.linapp.fun (HTTPS + SSL)
- **前端**: Nginx静态托管 + 反向代理
- **后端**: FastAPI (systemd服务)
- **数据库**: `/home/speak/craw/data/competitor_analysis.db`
- **任务队列**: Redis + Celery Worker + Beat

## 安全设计
- API密钥环境变量存储 + 内网访问 + HTTPS加密
