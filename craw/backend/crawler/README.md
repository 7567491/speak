# 爬虫引擎模块

基于TDD方法开发的通用爬虫引擎,用于爬取友商的新闻和客户案例。

## 目录结构

```
crawler/
├── __init__.py                 # 模块初始化
├── base_crawler.py             # 通用爬虫基类
├── adapters/                   # 友商爬虫适配器
│   ├── __init__.py
│   ├── aws_crawler.py         # AWS爬虫
│   └── azure_crawler.py       # Azure爬虫
├── utils/                      # 工具模块
│   ├── __init__.py
│   └── data_cleaner.py        # 数据清洗工具
└── tests/                      # 测试用例
    ├── __init__.py
    ├── test_base_crawler.py   # 基类测试
    ├── test_adapters.py       # 适配器测试
    └── test_data_cleaner.py   # 数据清洗测试
```

## 核心功能

### 1. 通用爬虫基类 (BaseCrawler)

提供爬虫的基础功能:
- HTTP请求与重试机制
- 请求频率限制
- URL验证
- 错误处理
- 抽象接口定义

#### 关键特性

- **重试机制**: 失败自动重试,最多3次,采用指数退避策略
- **频率限制**: 请求之间延迟,避免被封IP
- **会话管理**: 使用requests.Session保持连接
- **日志记录**: 详细的操作日志

### 2. 数据清洗模块 (DataCleaner)

从原始HTML中提取结构化信息:

#### 支持的提取功能

- **客户名称**: 自动识别中英文公司名
- **人员信息**: 提取姓名和职位
- **技术主题**: 识别云计算、AI等技术关键词
- **日期信息**: 支持多种日期格式解析
- **文本标准化**: 去除多余空白,统一格式

#### 数据标准化

- 公司名称标准化 (去除"有限公司"等后缀)
- 人名标准化 (去除"先生"、"博士"等头衔)
- 列表去重

### 3. 友商适配器

#### AWS爬虫 (AWSCrawler)

- 新闻来源: https://aws.amazon.com/cn/about-aws/whats-new/
- 案例来源: https://aws.amazon.com/cn/solutions/case-studies/
- 特点: 自动提取标题、内容、日期

#### Azure爬虫 (AzureCrawler)

- 博客来源: https://azure.microsoft.com/zh-cn/blog/
- 案例来源: https://azure.microsoft.com/zh-cn/case-studies/
- 特点: 兼容中英文页面

## 使用方法

### 基本使用

```python
from crawler.adapters.aws_crawler import AWSCrawler
from crawler.utils.data_cleaner import DataCleaner

# 1. 创建爬虫实例
crawler = AWSCrawler()

# 2. 爬取新闻
news_articles = crawler.crawl_news(max_pages=1)

# 3. 爬取客户案例
case_studies = crawler.crawl_case_studies(max_pages=1)

# 4. 同时爬取两者
all_data = crawler.crawl_all(max_news_pages=1, max_case_pages=1)

# 5. 清洗数据
cleaner = DataCleaner()
for article in news_articles:
    cleaned = cleaner.clean_article_data(article)
    print(f"客户: {cleaned['customers']}")
    print(f"人员: {cleaned['participants']}")
    print(f"主题: {cleaned['topics']}")
```

### 添加新的友商适配器

按照TDD方法添加新友商:

#### 第1步: 编写测试用例

```python
# tests/test_new_competitor.py
import pytest
from crawler.adapters.new_competitor_crawler import NewCompetitorCrawler

class TestNewCompetitorCrawler:
    @pytest.fixture
    def crawler(self):
        return NewCompetitorCrawler()

    def test_get_news_urls(self, crawler):
        urls = crawler.get_news_urls(max_pages=1)
        assert len(urls) > 0
        assert all(url.startswith('http') for url in urls)

    def test_parse_article(self, crawler):
        # Mock HTML
        html = "<html>...</html>"
        article = crawler.parse_article("http://example.com", html)

        assert "title" in article
        assert "content" in article
        assert "date" in article
```

#### 第2步: 运行测试(确保失败)

```bash
cd /home/speak/craw/backend
python3 -m pytest crawler/tests/test_new_competitor.py -v
```

#### 第3步: 实现爬虫适配器

```python
# adapters/new_competitor_crawler.py
from crawler.base_crawler import BaseCrawler
from bs4 import BeautifulSoup
from typing import List, Dict

class NewCompetitorCrawler(BaseCrawler):
    def __init__(self):
        super().__init__(
            name="新友商名称",
            base_url="https://competitor.com",
            request_delay=1.0
        )

        self.news_url = "https://competitor.com/news"
        self.case_studies_url = "https://competitor.com/cases"

    def get_news_urls(self, max_pages: int = 1) -> List[str]:
        urls = []
        html = self.fetch_page(self.news_url)
        if html:
            soup = BeautifulSoup(html, 'html.parser')
            # 根据实际页面结构提取链接
            links = soup.find_all('a', href=True)
            for link in links:
                # 过滤和处理URL
                pass
        return urls

    def get_case_study_urls(self, max_pages: int = 1) -> List[str]:
        # 类似实现
        pass

    def parse_article(self, url: str, html_content: str) -> Dict:
        soup = BeautifulSoup(html_content, 'html.parser')

        return {
            "title": soup.find('h1').get_text(strip=True),
            "content": soup.find('article').get_text(strip=True),
            "date": None,  # 解析日期
            "url": url
        }
```

#### 第4步: 运行测试(确保通过)

```bash
python3 -m pytest crawler/tests/test_new_competitor.py -v
```

#### 第5步: 重构和优化

- 添加错误处理
- 优化选择器
- 添加更多测试用例

## 测试

### 运行所有测试

```bash
cd /home/speak/craw/backend
python3 -m pytest crawler/tests/ -v
```

### 运行特定测试

```bash
# 测试基类
python3 -m pytest crawler/tests/test_base_crawler.py -v

# 测试适配器
python3 -m pytest crawler/tests/test_adapters.py -v

# 测试数据清洗
python3 -m pytest crawler/tests/test_data_cleaner.py -v
```

### 生成测试覆盖率报告

```bash
python3 -m pytest crawler/tests/ --cov=crawler --cov-report=html
# 查看报告: htmlcov/index.html
```

## 示例: 完整爬取流程

```python
#!/usr/bin/env python3
"""
完整示例: 爬取AWS和Azure的新闻和案例
"""

import sys
sys.path.append('/home/speak/craw/backend')

from crawler.adapters.aws_crawler import AWSCrawler
from crawler.adapters.azure_crawler import AzureCrawler
from crawler.utils.data_cleaner import DataCleaner

def main():
    # 创建爬虫实例
    aws = AWSCrawler()
    azure = AzureCrawler()
    cleaner = DataCleaner()

    print("=" * 60)
    print("开始爬取AWS数据...")
    print("=" * 60)

    # 爬取AWS数据
    aws_data = aws.crawl_all(max_news_pages=1, max_case_pages=1)

    print(f"\n爬取到 {len(aws_data['news'])} 条AWS新闻")
    print(f"爬取到 {len(aws_data['case_studies'])} 条AWS案例\n")

    # 清洗第一条新闻
    if aws_data['news']:
        first_news = aws_data['news'][0]
        cleaned = cleaner.clean_article_data(first_news)

        print(f"标题: {cleaned['title']}")
        print(f"日期: {cleaned['date']}")
        print(f"识别到的客户: {cleaned['customers']}")
        print(f"识别到的人员: {cleaned['participants']}")
        print(f"识别到的主题: {cleaned['topics']}")
        print(f"内容摘要: {cleaned['content'][:200]}...")

    print("\n" + "=" * 60)
    print("开始爬取Azure数据...")
    print("=" * 60)

    # 爬取Azure数据
    azure_data = azure.crawl_all(max_news_pages=1, max_case_pages=1)

    print(f"\n爬取到 {len(azure_data['news'])} 条Azure博客")
    print(f"爬取到 {len(azure_data['case_studies'])} 条Azure案例")

if __name__ == "__main__":
    main()
```

## 数据库集成

将爬取的数据保存到数据库:

```python
import sys
sys.path.append('/home/speak/craw/backend')

from sqlalchemy.orm import Session
from database import SessionLocal, Competitor, Activity, Customer, Participant
from crawler.adapters.aws_crawler import AWSCrawler
from crawler.utils.data_cleaner import DataCleaner

def save_articles_to_db(competitor_name: str, articles: list):
    """保存文章到数据库"""
    db = SessionLocal()
    cleaner = DataCleaner()

    try:
        # 获取友商记录
        competitor = db.query(Competitor).filter(
            Competitor.name == competitor_name
        ).first()

        if not competitor:
            print(f"友商 {competitor_name} 不存在")
            return

        for article in articles:
            # 清洗数据
            cleaned = cleaner.clean_article_data(article)

            # 检查URL是否已存在
            existing = db.query(Activity).filter(
                Activity.url == cleaned['url']
            ).first()

            if existing:
                print(f"跳过重复URL: {cleaned['url']}")
                continue

            # 创建或获取客户记录
            customer = None
            if cleaned['customers']:
                customer_name = cleaned['customers'][0]
                customer = db.query(Customer).filter(
                    Customer.name == customer_name
                ).first()

                if not customer:
                    customer = Customer(name=customer_name)
                    db.add(customer)
                    db.flush()

            # 创建活动记录
            activity = Activity(
                competitor_id=competitor.id,
                customer_id=customer.id if customer else None,
                title=cleaned['title'],
                content=cleaned['content'],
                date=cleaned['date'],
                url=cleaned['url']
            )
            db.add(activity)
            db.flush()

            # 创建参与者记录
            for person in cleaned['participants']:
                participant = Participant(
                    activity_id=activity.id,
                    name=person['name'],
                    title=person['title']
                )
                db.add(participant)

            print(f"保存成功: {cleaned['title'][:50]}...")

        db.commit()
        print(f"\n成功保存 {len(articles)} 条记录")

    except Exception as e:
        db.rollback()
        print(f"保存失败: {e}")
    finally:
        db.close()

# 使用示例
crawler = AWSCrawler()
news = crawler.crawl_news(max_pages=1)
save_articles_to_db("AWS", news)
```

## 性能优化建议

### 1. 使用异步爬虫

对于大量URL,可以使用异步请求:

```python
import asyncio
import aiohttp

async def fetch_async(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()
```

### 2. 使用缓存

避免重复爬取相同内容:

```python
import hashlib
import redis

r = redis.Redis(host='localhost', port=6379, db=0)

def get_cached_page(url):
    key = hashlib.md5(url.encode()).hexdigest()
    cached = r.get(key)
    if cached:
        return cached.decode()

    content = fetch_page(url)
    r.setex(key, 3600, content)  # 缓存1小时
    return content
```

### 3. 分布式爬取

使用Celery进行任务分发:

```python
from celery import Celery

app = Celery('crawler', broker='redis://localhost:6379/0')

@app.task
def crawl_competitor_task(competitor_name):
    # 爬取逻辑
    pass
```

## 常见问题

### Q: 如何处理反爬虫?

A:
1. 增加请求延迟 (`request_delay`)
2. 使用代理IP池
3. 模拟真实浏览器headers
4. 使用Selenium/Playwright处理JS渲染

### Q: 如何提高数据提取准确率?

A:
1. 使用更精确的CSS选择器
2. 添加更多的数据验证规则
3. 使用AI模型(如Kimi API)辅助提取
4. 人工审核关键数据

### Q: 爬虫被封IP怎么办?

A:
1. 降低爬取频率
2. 使用代理IP轮换
3. 遵守robots.txt
4. 联系网站管理员申请API权限

## 技术栈

- **Python**: 3.10+
- **HTTP客户端**: requests
- **HTML解析**: BeautifulSoup4
- **测试框架**: pytest
- **代码覆盖率**: pytest-cov
- **数据库**: SQLAlchemy + SQLite

## 测试结果

```
测试总数: 36
通过: 36
失败: 0
代码覆盖率: 87%
```

### 模块覆盖率详情

| 模块 | 覆盖率 |
|------|--------|
| base_crawler.py | 83% |
| data_cleaner.py | 92% |
| aws_crawler.py | 76% |
| azure_crawler.py | 61% |

## 后续改进计划

1. 添加更多友商适配器 (Google Cloud, 阿里云, 腾讯云)
2. 实现增量爬取策略
3. 添加Crawl4AI集成
4. 实现智能去重算法
5. 添加数据质量评分
6. 支持自定义爬虫规则配置

## 贡献指南

1. 所有新功能必须先编写测试用例 (TDD)
2. 代码覆盖率不得低于80%
3. 遵循PEP 8编码规范
4. 提交前运行完整测试套件

## 许可证

内部项目,仅供AK公司内部使用。
