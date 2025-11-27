"""
通用爬虫引擎基类
提供爬虫的基础功能，包括请求、重试、限速等
"""

from abc import ABC, abstractmethod
import time
import logging
from typing import List, Dict, Optional
from urllib.parse import urlparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    """
    通用爬虫基类，定义爬虫的基本接口和通用功能

    子类必须实现:
    - get_news_urls(): 获取新闻列表URL
    - get_case_study_urls(): 获取客户案例URL
    - parse_article(): 解析文章内容
    """

    def __init__(
        self,
        name: str,
        base_url: str,
        max_retries: int = 3,
        timeout: int = 30,
        request_delay: float = 1.0
    ):
        """
        初始化爬虫

        Args:
            name: 友商名称
            base_url: 基础URL
            max_retries: 最大重试次数
            timeout: 请求超时时间（秒）
            request_delay: 请求之间的延迟（秒）
        """
        self.name = name
        self.base_url = base_url
        self.max_retries = max_retries
        self.timeout = timeout
        self.request_delay = request_delay
        self.last_request_time = 0

        # 设置默认请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }

        # 创建会话并配置重试策略
        self.session = requests.Session()
        retry_strategy = Retry(
            total=0,  # 我们手动处理重试
            status_forcelist=[429, 500, 502, 503, 504],
            backoff_factor=1
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def validate_url(self, url: Optional[str]) -> bool:
        """
        验证URL是否有效

        Args:
            url: 待验证的URL

        Returns:
            bool: URL是否有效
        """
        if not url:
            return False

        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    def _apply_rate_limit(self):
        """应用请求频率限制"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time

        if time_since_last_request < self.request_delay:
            sleep_time = self.request_delay - time_since_last_request
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    def fetch_page(self, url: str) -> Optional[str]:
        """
        获取页面内容，带重试机制

        Args:
            url: 页面URL

        Returns:
            str: 页面HTML内容，失败返回None
        """
        if not self.validate_url(url):
            logger.error(f"Invalid URL: {url}")
            return None

        for attempt in range(self.max_retries + 1):
            try:
                self._apply_rate_limit()

                logger.info(f"Fetching {url} (attempt {attempt + 1}/{self.max_retries + 1})")

                response = self.session.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True
                )

                if response.status_code == 200:
                    return response.text
                else:
                    logger.warning(f"HTTP {response.status_code} for {url}")

                    # 如果还有重试机会，继续尝试
                    if attempt < self.max_retries:
                        time.sleep(2 ** attempt)  # 指数退避
                        continue
                    else:
                        return None

            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed for {url}: {e}")

                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                    continue
                else:
                    return None

            except Exception as e:
                logger.error(f"Unexpected error fetching {url}: {e}")
                return None

        return None

    @abstractmethod
    def get_news_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取新闻列表的URL（子类必须实现）

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 新闻URL列表
        """
        pass

    @abstractmethod
    def get_case_study_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取客户案例的URL（子类必须实现）

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 案例URL列表
        """
        pass

    @abstractmethod
    def parse_article(self, url: str, html_content: str) -> Dict:
        """
        解析文章内容（子类必须实现）

        Args:
            url: 文章URL
            html_content: HTML内容

        Returns:
            Dict: 包含标题、内容、日期等信息的字典
        """
        pass

    def crawl_news(self, max_pages: int = 1) -> List[Dict]:
        """
        爬取新闻

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[Dict]: 新闻列表
        """
        logger.info(f"Crawling news for {self.name}")

        news_urls = self.get_news_urls(max_pages)
        articles = []

        for url in news_urls:
            html_content = self.fetch_page(url)

            if html_content:
                try:
                    article = self.parse_article(url, html_content)
                    articles.append(article)
                    logger.info(f"Successfully parsed: {url}")
                except Exception as e:
                    logger.error(f"Failed to parse {url}: {e}")
            else:
                logger.warning(f"Failed to fetch {url}")

        logger.info(f"Crawled {len(articles)} news articles")
        return articles

    def crawl_case_studies(self, max_pages: int = 1) -> List[Dict]:
        """
        爬取客户案例

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[Dict]: 案例列表
        """
        logger.info(f"Crawling case studies for {self.name}")

        case_urls = self.get_case_study_urls(max_pages)
        cases = []

        for url in case_urls:
            html_content = self.fetch_page(url)

            if html_content:
                try:
                    case = self.parse_article(url, html_content)
                    cases.append(case)
                    logger.info(f"Successfully parsed: {url}")
                except Exception as e:
                    logger.error(f"Failed to parse {url}: {e}")
            else:
                logger.warning(f"Failed to fetch {url}")

        logger.info(f"Crawled {len(cases)} case studies")
        return cases

    def crawl_all(
        self,
        max_news_pages: int = 1,
        max_case_pages: int = 1
    ) -> Dict[str, List[Dict]]:
        """
        同时爬取新闻和客户案例

        Args:
            max_news_pages: 最多爬取的新闻页数
            max_case_pages: 最多爬取的案例页数

        Returns:
            Dict: 包含news和case_studies两个键的字典
        """
        logger.info(f"Starting full crawl for {self.name}")

        return {
            "news": self.crawl_news(max_news_pages),
            "case_studies": self.crawl_case_studies(max_case_pages)
        }
