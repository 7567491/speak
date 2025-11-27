"""
AWS爬虫适配器
爬取AWS新闻中心和客户案例
"""

import re
from datetime import datetime
from typing import List, Dict
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import logging

from crawler.base_crawler import BaseCrawler

logger = logging.getLogger(__name__)


class AWSCrawler(BaseCrawler):
    """AWS爬虫适配器"""

    def __init__(self):
        """初始化AWS爬虫"""
        super().__init__(
            name="AWS",
            base_url="https://aws.amazon.com/cn/",
            max_retries=3,
            timeout=30,
            request_delay=2.0  # AWS可能有较严格的限速
        )

        # AWS特定URL
        self.news_url = "https://aws.amazon.com/cn/about-aws/whats-new/"
        self.case_studies_url = "https://aws.amazon.com/cn/solutions/case-studies/"

    def get_news_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取AWS新闻列表的URL

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 新闻URL列表
        """
        urls = []

        try:
            # 获取新闻列表页
            html = self.fetch_page(self.news_url)
            if not html:
                logger.warning("Failed to fetch AWS news page")
                return urls

            soup = BeautifulSoup(html, 'html.parser')

            # AWS新闻页面结构 (这是简化版,实际可能需要调整)
            # 查找所有新闻链接
            links = soup.find_all('a', href=True)

            for link in links:
                href = link.get('href', '')

                # 过滤出新闻文章链接
                if '/about-aws/whats-new/' in href and href != self.news_url:
                    full_url = urljoin(self.base_url, href)

                    if self.validate_url(full_url) and full_url not in urls:
                        urls.append(full_url)

                        # 限制数量
                        if len(urls) >= max_pages * 10:  # 每页约10条
                            break

        except Exception as e:
            logger.error(f"Error getting AWS news URLs: {e}")

        return urls[:max_pages * 10]

    def get_case_study_urls(self, max_pages: int = 1) -> List[str]:
        """
        获取AWS客户案例的URL

        Args:
            max_pages: 最多爬取的页数

        Returns:
            List[str]: 案例URL列表
        """
        urls = []

        try:
            html = self.fetch_page(self.case_studies_url)
            if not html:
                logger.warning("Failed to fetch AWS case studies page")
                return urls

            soup = BeautifulSoup(html, 'html.parser')

            # 查找案例研究链接
            links = soup.find_all('a', href=True)

            for link in links:
                href = link.get('href', '')

                # 过滤出案例研究链接
                if '/solutions/case-studies/' in href or '/cn/case-studies/' in href:
                    full_url = urljoin(self.base_url, href)

                    if self.validate_url(full_url) and full_url not in urls:
                        # 排除列表页本身
                        if full_url != self.case_studies_url:
                            urls.append(full_url)

                            if len(urls) >= max_pages * 10:
                                break

        except Exception as e:
            logger.error(f"Error getting AWS case study URLs: {e}")

        return urls[:max_pages * 10]

    def parse_article(self, url: str, html_content: str) -> Dict:
        """
        解析AWS文章内容

        Args:
            url: 文章URL
            html_content: HTML内容

        Returns:
            Dict: 包含标题、内容、日期等信息的字典
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 初始化结果
        article = {
            "title": "",
            "content": "",
            "date": None,
            "url": url
        }

        try:
            # 提取标题
            # 尝试多种可能的标题选择器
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
            # 尝试多种日期选择器
            date_text = None
            for selector in ['time', 'meta[property="article:published_time"]', '.date', '.published']:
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

            # 解析日期
            if date_text:
                try:
                    # 尝试解析ISO格式
                    if 'T' in date_text:
                        article["date"] = datetime.fromisoformat(date_text.replace('Z', '+00:00'))
                    else:
                        # 尝试其他常见格式 (简化版)
                        from crawler.utils.data_cleaner import DataCleaner
                        cleaner = DataCleaner()
                        article["date"] = cleaner.extract_date_from_text(date_text)
                except Exception as e:
                    logger.warning(f"Failed to parse date '{date_text}': {e}")

            # 提取内容
            # 移除script和style标签
            for tag in soup(['script', 'style', 'nav', 'header', 'footer']):
                tag.decompose()

            # 尝试找到主要内容区域
            main_content = None
            for selector in ['article', 'main', '.content', '#content', 'body']:
                if selector.startswith('.') or selector.startswith('#'):
                    elem = soup.find(class_=selector[1:]) if selector.startswith('.') else soup.find(id=selector[1:])
                else:
                    elem = soup.find(selector)

                if elem:
                    main_content = elem
                    break

            if main_content:
                # 提取所有段落
                paragraphs = main_content.find_all(['p', 'div'])
                content_parts = []

                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if text and len(text) > 20:  # 过滤太短的文本
                        content_parts.append(text)

                article["content"] = ' '.join(content_parts)
            else:
                # 回退: 提取body中的所有文本
                article["content"] = soup.get_text(separator=' ', strip=True)

            # 限制内容长度
            if len(article["content"]) > 10000:
                article["content"] = article["content"][:10000] + "..."

        except Exception as e:
            logger.error(f"Error parsing article {url}: {e}")

        return article
