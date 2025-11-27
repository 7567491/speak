"""
Azure爬虫适配器
爬取Azure新闻中心和客户案例
"""

from datetime import datetime
from typing import List, Dict
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import logging

from crawler.base_crawler import BaseCrawler

logger = logging.getLogger(__name__)


class AzureCrawler(BaseCrawler):
    """Azure爬虫适配器"""

    def __init__(self):
        """初始化Azure爬虫"""
        super().__init__(
            name="Azure",
            base_url="https://azure.microsoft.com/zh-cn/",
            max_retries=3,
            timeout=30,
            request_delay=2.0
        )

        # Azure特定URL
        self.blog_url = "https://azure.microsoft.com/zh-cn/blog/"
        self.case_studies_url = "https://azure.microsoft.com/zh-cn/case-studies/"

    def get_news_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取Azure新闻/博客列表的URL

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 新闻URL列表
        """
        urls = []

        try:
            html = self.fetch_page(self.blog_url)
            if not html:
                logger.warning("Failed to fetch Azure blog page")
                return urls

            soup = BeautifulSoup(html, 'html.parser')

            # 查找博客文章链接
            links = soup.find_all('a', href=True)

            for link in links:
                href = link.get('href', '')

                # Azure博客链接模式
                if '/blog/' in href or '/zh-cn/blog/' in href:
                    full_url = urljoin(self.base_url, href)

                    if self.validate_url(full_url) and full_url not in urls:
                        if full_url != self.blog_url:  # 排除列表页
                            urls.append(full_url)

                            if len(urls) >= max_pages * 10:
                                break

        except Exception as e:
            logger.error(f"Error getting Azure news URLs: {e}")

        return urls[:max_pages * 10]

    def get_case_study_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取Azure客户案例的URL

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 案例URL列表
        """
        urls = []

        try:
            html = self.fetch_page(self.case_studies_url)
            if not html:
                logger.warning("Failed to fetch Azure case studies page")
                return urls

            soup = BeautifulSoup(html, 'html.parser')

            links = soup.find_all('a', href=True)

            for link in links:
                href = link.get('href', '')

                if '/case-studies/' in href or '/zh-cn/case-studies/' in href:
                    full_url = urljoin(self.base_url, href)

                    if self.validate_url(full_url) and full_url not in urls:
                        if full_url != self.case_studies_url:
                            urls.append(full_url)

                            if len(urls) >= max_pages * 10:
                                break

        except Exception as e:
            logger.error(f"Error getting Azure case study URLs: {e}")

        return urls[:max_pages * 10]

    def parse_article(self, url: str, html_content: str) -> Dict:
        """
        解析Azure文章内容

        Args:
            url: 文章URL
            html_content: HTML内容

        Returns:
            Dict: 包含标题、内容、日期等信息的字典
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        article = {
            "title": "",
            "content": "",
            "date": None,
            "url": url
        }

        try:
            # 提取标题
            title = None
            for selector in ['h1', 'title', 'meta[property="og:title"]']:
                if selector.startswith('meta'):
                    meta = soup.find('meta', {'property': 'og:title'})
                    if meta:
                        title = meta.get('content')
                else:
                    elem = soup.find(selector)
                    if elem:
                        title = elem.get_text(strip=True)

                if title:
                    break

            article["title"] = title or "Untitled"

            # 提取日期
            date_text = None
            for selector in ['time', 'meta[property="article:published_time"]', '.date']:
                if selector.startswith('meta'):
                    meta = soup.find('meta', {'property': 'article:published_time'})
                    if meta:
                        date_text = meta.get('content')
                elif selector.startswith('.'):
                    elem = soup.find(class_=selector[1:])
                    if elem:
                        date_text = elem.get_text(strip=True)
                else:
                    elem = soup.find(selector)
                    if elem:
                        date_text = elem.get('datetime') or elem.get_text(strip=True)

                if date_text:
                    break

            if date_text:
                try:
                    if 'T' in date_text:
                        article["date"] = datetime.fromisoformat(date_text.replace('Z', '+00:00'))
                    else:
                        from crawler.utils.data_cleaner import DataCleaner
                        cleaner = DataCleaner()
                        article["date"] = cleaner.extract_date_from_text(date_text)
                except Exception as e:
                    logger.warning(f"Failed to parse date '{date_text}': {e}")

            # 提取内容
            for tag in soup(['script', 'style', 'nav', 'header', 'footer']):
                tag.decompose()

            main_content = None
            for selector in ['article', 'main', '.content', 'body']:
                if selector.startswith('.'):
                    elem = soup.find(class_=selector[1:])
                else:
                    elem = soup.find(selector)

                if elem:
                    main_content = elem
                    break

            if main_content:
                paragraphs = main_content.find_all(['p', 'div'])
                content_parts = []

                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20:
                        content_parts.append(text)

                article["content"] = ' '.join(content_parts)
            else:
                article["content"] = soup.get_text(separator=' ', strip=True)

            if len(article["content"]) > 10000:
                article["content"] = article["content"][:10000] + "..."

        except Exception as e:
            logger.error(f"Error parsing article {url}: {e}")

        return article
