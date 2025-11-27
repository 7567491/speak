"""
测试通用爬虫引擎基类
TDD: 先编写测试用例，定义期望的接口和行为
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from crawler.base_crawler import BaseCrawler


class TestBaseCrawler:
    """测试BaseCrawler基类的核心功能"""

    @pytest.fixture
    def mock_crawler(self):
        """创建一个具体的爬虫实例用于测试"""
        class MockCrawler(BaseCrawler):
            def get_news_urls(self, max_pages=1):
                return ["https://example.com/news/1", "https://example.com/news/2"]

            def get_case_study_urls(self, max_pages=1):
                return ["https://example.com/case/1"]

            def parse_article(self, url, html_content):
                return {
                    "title": "Test Article",
                    "content": "Test content",
                    "date": datetime(2024, 1, 1),
                    "url": url
                }

        return MockCrawler(name="TestCompetitor", base_url="https://example.com")

    def test_crawler_initialization(self, mock_crawler):
        """测试爬虫初始化"""
        assert mock_crawler.name == "TestCompetitor"
        assert mock_crawler.base_url == "https://example.com"
        assert mock_crawler.session is not None
        assert mock_crawler.max_retries == 3
        assert mock_crawler.timeout == 30

    def test_fetch_page_success(self, mock_crawler):
        """测试成功获取页面内容"""
        with patch.object(mock_crawler.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.text = "<html><body>Test</body></html>"
            mock_get.return_value = mock_response

            content = mock_crawler.fetch_page("https://example.com/test")

            assert content == "<html><body>Test</body></html>"
            mock_get.assert_called_once()

    def test_fetch_page_retry_on_failure(self, mock_crawler):
        """测试页面获取失败时的重试机制"""
        with patch.object(mock_crawler.session, 'get') as mock_get:
            # 前两次失败，第三次成功
            mock_get.side_effect = [
                Mock(status_code=500),
                Mock(status_code=503),
                Mock(status_code=200, text="<html>Success</html>")
            ]

            content = mock_crawler.fetch_page("https://example.com/test")

            assert content == "<html>Success</html>"
            assert mock_get.call_count == 3

    def test_fetch_page_max_retries_exceeded(self, mock_crawler):
        """测试超过最大重试次数返回None"""
        with patch.object(mock_crawler.session, 'get') as mock_get:
            mock_get.side_effect = [Mock(status_code=500)] * 4

            content = mock_crawler.fetch_page("https://example.com/test")

            assert content is None
            assert mock_get.call_count == 4  # 初次尝试 + 3次重试

    def test_crawl_news(self, mock_crawler):
        """测试爬取新闻"""
        with patch.object(mock_crawler, 'fetch_page') as mock_fetch:
            mock_fetch.return_value = "<html><body>News content</body></html>"

            articles = mock_crawler.crawl_news(max_pages=1)

            assert len(articles) == 2
            assert all(article["title"] == "Test Article" for article in articles)
            assert mock_fetch.call_count == 2

    def test_crawl_case_studies(self, mock_crawler):
        """测试爬取客户案例"""
        with patch.object(mock_crawler, 'fetch_page') as mock_fetch:
            mock_fetch.return_value = "<html><body>Case study content</body></html>"

            cases = mock_crawler.crawl_case_studies(max_pages=1)

            assert len(cases) == 1
            assert cases[0]["title"] == "Test Article"

    def test_crawl_all(self, mock_crawler):
        """测试同时爬取新闻和案例"""
        with patch.object(mock_crawler, 'fetch_page') as mock_fetch:
            mock_fetch.return_value = "<html><body>Content</body></html>"

            results = mock_crawler.crawl_all(max_news_pages=1, max_case_pages=1)

            assert "news" in results
            assert "case_studies" in results
            assert len(results["news"]) == 2
            assert len(results["case_studies"]) == 1

    def test_rate_limiting(self, mock_crawler):
        """测试请求频率限制"""
        mock_crawler.request_delay = 0.1

        with patch.object(mock_crawler.session, 'get') as mock_get:
            mock_get.return_value = Mock(status_code=200, text="<html>OK</html>")

            start_time = datetime.now()
            mock_crawler.fetch_page("https://example.com/1")
            mock_crawler.fetch_page("https://example.com/2")
            end_time = datetime.now()

            # 两次请求之间应该有延迟
            duration = (end_time - start_time).total_seconds()
            assert duration >= 0.1

    def test_abstract_methods_not_implemented(self):
        """测试抽象方法必须被子类实现"""
        with pytest.raises(TypeError):
            # 直接实例化BaseCrawler应该失败
            BaseCrawler(name="Test", base_url="https://example.com")

    def test_custom_headers(self, mock_crawler):
        """测试自定义请求头"""
        custom_headers = {
            "User-Agent": "Custom Bot",
            "Accept-Language": "zh-CN"
        }
        mock_crawler.headers = custom_headers

        with patch.object(mock_crawler.session, 'get') as mock_get:
            mock_get.return_value = Mock(status_code=200, text="<html>OK</html>")

            mock_crawler.fetch_page("https://example.com/test")

            # 验证请求使用了自定义headers
            call_kwargs = mock_get.call_args[1]
            assert call_kwargs.get('headers') == custom_headers

    def test_error_handling(self, mock_crawler):
        """测试错误处理机制"""
        with patch.object(mock_crawler.session, 'get') as mock_get:
            mock_get.side_effect = Exception("Network error")

            # 应该返回None而不是抛出异常
            content = mock_crawler.fetch_page("https://example.com/test")
            assert content is None

    def test_validate_url(self, mock_crawler):
        """测试URL验证"""
        assert mock_crawler.validate_url("https://example.com/page") is True
        assert mock_crawler.validate_url("http://example.com/page") is True
        assert mock_crawler.validate_url("invalid-url") is False
        assert mock_crawler.validate_url("") is False
        assert mock_crawler.validate_url(None) is False
