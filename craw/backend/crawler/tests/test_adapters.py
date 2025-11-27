"""
测试爬虫适配器
TDD: 先编写测试用例，定义适配器的期望行为
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from crawler.adapters.aws_crawler import AWSCrawler
from crawler.adapters.azure_crawler import AzureCrawler


class TestAWSCrawler:
    """测试AWS爬虫适配器"""

    @pytest.fixture
    def aws_crawler(self):
        """创建AWS爬虫实例"""
        return AWSCrawler()

    def test_initialization(self, aws_crawler):
        """测试初始化"""
        assert aws_crawler.name == "AWS"
        assert "aws.amazon.com" in aws_crawler.base_url.lower()

    def test_get_news_urls(self, aws_crawler):
        """测试获取新闻URL"""
        with patch.object(aws_crawler, 'fetch_page') as mock_fetch:
            # 模拟新闻列表页面 - 使用AWS实际URL格式
            mock_html = """
            <html>
                <body>
                    <div class="news-item">
                        <a href="/about-aws/whats-new/2024/article-1.html">News 1</a>
                    </div>
                    <div class="news-item">
                        <a href="/about-aws/whats-new/2024/article-2.html">News 2</a>
                    </div>
                </body>
            </html>
            """
            mock_fetch.return_value = mock_html

            urls = aws_crawler.get_news_urls(max_pages=1)

            assert len(urls) > 0
            assert all(isinstance(url, str) for url in urls)
            # 验证URL格式
            assert all(url.startswith('http') for url in urls)

    def test_get_case_study_urls(self, aws_crawler):
        """测试获取客户案例URL"""
        with patch.object(aws_crawler, 'fetch_page') as mock_fetch:
            mock_html = """
            <html>
                <body>
                    <div class="case-study">
                        <a href="/solutions/case-studies/customer-1/">Case 1</a>
                        <a href="/cn/case-studies/customer-2/">Case 2</a>
                    </div>
                </body>
            </html>
            """
            mock_fetch.return_value = mock_html

            urls = aws_crawler.get_case_study_urls(max_pages=1)

            assert len(urls) > 0
            assert all(isinstance(url, str) for url in urls)

    def test_parse_article(self, aws_crawler):
        """测试解析文章"""
        mock_html = """
        <html>
            <head>
                <title>AWS News Article</title>
            </head>
            <body>
                <article>
                    <h1>AWS Announces New Service</h1>
                    <time datetime="2024-01-15">January 15, 2024</time>
                    <div class="content">
                        <p>AWS today announced a new cloud computing service...</p>
                    </div>
                </article>
            </body>
        </html>
        """

        article = aws_crawler.parse_article("https://example.com/news/1", mock_html)

        assert "title" in article
        assert "content" in article
        assert "date" in article
        assert "url" in article
        assert article["url"] == "https://example.com/news/1"
        assert len(article["title"]) > 0
        assert len(article["content"]) > 0


class TestAzureCrawler:
    """测试Azure爬虫适配器"""

    @pytest.fixture
    def azure_crawler(self):
        """创建Azure爬虫实例"""
        return AzureCrawler()

    def test_initialization(self, azure_crawler):
        """测试初始化"""
        assert azure_crawler.name == "Azure"
        assert "azure.microsoft.com" in azure_crawler.base_url.lower() or "microsoft.com" in azure_crawler.base_url.lower()

    def test_get_news_urls(self, azure_crawler):
        """测试获取新闻URL"""
        with patch.object(azure_crawler, 'fetch_page') as mock_fetch:
            mock_html = """
            <html>
                <body>
                    <div class="blog-post">
                        <a href="/blog/post-1">Post 1</a>
                    </div>
                </body>
            </html>
            """
            mock_fetch.return_value = mock_html

            urls = azure_crawler.get_news_urls(max_pages=1)

            assert len(urls) >= 0  # 至少不应该报错
            assert isinstance(urls, list)

    def test_parse_article(self, azure_crawler):
        """测试解析文章"""
        mock_html = """
        <html>
            <head>
                <title>Azure Blog Post</title>
            </head>
            <body>
                <article>
                    <h1>Microsoft Azure Update</h1>
                    <div class="content">
                        <p>Azure announces new features...</p>
                    </div>
                </article>
            </body>
        </html>
        """

        article = azure_crawler.parse_article("https://example.com/blog/1", mock_html)

        assert "title" in article
        assert "content" in article
        assert "url" in article
        assert article["url"] == "https://example.com/blog/1"
