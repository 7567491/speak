#!/usr/bin/env python3
"""
爬虫引擎示例脚本
演示如何使用爬虫引擎爬取友商数据
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.adapters.aws_crawler import AWSCrawler
from crawler.adapters.azure_crawler import AzureCrawler
from crawler.utils.data_cleaner import DataCleaner


def example_1_basic_crawling():
    """示例1: 基本爬取"""
    print("\n" + "=" * 70)
    print("示例1: 基本爬取AWS新闻")
    print("=" * 70)

    crawler = AWSCrawler()

    # 爬取新闻列表URL
    print("\n正在获取新闻URL列表...")
    news_urls = crawler.get_news_urls(max_pages=1)
    print(f"找到 {len(news_urls)} 个新闻URL")

    # 显示前3个URL
    for i, url in enumerate(news_urls[:3], 1):
        print(f"  {i}. {url}")


def example_2_crawl_and_parse():
    """示例2: 爬取并解析文章"""
    print("\n" + "=" * 70)
    print("示例2: 爬取并解析AWS文章")
    print("=" * 70)

    crawler = AWSCrawler()

    # 爬取新闻
    print("\n正在爬取新闻文章...")
    articles = crawler.crawl_news(max_pages=1)

    if articles:
        article = articles[0]
        print(f"\n第一篇文章:")
        print(f"  标题: {article.get('title', 'N/A')[:80]}...")
        print(f"  日期: {article.get('date', 'N/A')}")
        print(f"  URL: {article.get('url', 'N/A')}")
        print(f"  内容长度: {len(article.get('content', ''))} 字符")
    else:
        print("未能爬取到文章")


def example_3_data_cleaning():
    """示例3: 数据清洗"""
    print("\n" + "=" * 70)
    print("示例3: 数据清洗和信息提取")
    print("=" * 70)

    # 模拟一篇文章
    mock_article = {
        "title": "华为技术有限公司与AWS合作推进云计算发展",
        "content": """
        华为技术有限公司CTO张三博士今日表示，将与AWS深度合作，
        共同推进云计算和人工智能技术的发展。华为副总裁李四认为，
        边缘计算和5G网络的结合将带来新的机遇。
        中国银行信息科技部总经理王五也出席了本次活动。
        """,
        "date": None,
        "url": "https://example.com/news/1"
    }

    cleaner = DataCleaner()

    print("\n原始文章:")
    print(f"  标题: {mock_article['title']}")

    # 清洗数据
    cleaned = cleaner.clean_article_data(mock_article)

    print("\n提取的结构化信息:")
    print(f"  识别到的客户: {cleaned['customers']}")
    print(f"  识别到的人员:")
    for person in cleaned['participants']:
        print(f"    - {person['name']} ({person['title']})")
    print(f"  识别到的主题: {cleaned['topics']}")


def example_4_multiple_competitors():
    """示例4: 爬取多个友商"""
    print("\n" + "=" * 70)
    print("示例4: 同时爬取多个友商数据")
    print("=" * 70)

    competitors = [
        ("AWS", AWSCrawler()),
        ("Azure", AzureCrawler()),
    ]

    results = {}

    for name, crawler in competitors:
        print(f"\n正在爬取 {name}...")
        try:
            data = crawler.crawl_all(max_news_pages=1, max_case_pages=1)
            results[name] = data

            news_count = len(data.get('news', []))
            case_count = len(data.get('case_studies', []))

            print(f"  ✓ {name}: {news_count} 条新闻, {case_count} 个案例")
        except Exception as e:
            print(f"  ✗ {name}: 爬取失败 - {str(e)}")

    # 汇总统计
    print("\n" + "-" * 70)
    print("汇总统计:")
    total_news = sum(len(data.get('news', [])) for data in results.values())
    total_cases = sum(len(data.get('case_studies', [])) for data in results.values())
    print(f"  总新闻数: {total_news}")
    print(f"  总案例数: {total_cases}")


def example_5_custom_crawler():
    """示例5: 自定义爬虫配置"""
    print("\n" + "=" * 70)
    print("示例5: 自定义爬虫配置")
    print("=" * 70)

    # 创建自定义配置的爬虫
    crawler = AWSCrawler()

    # 修改配置
    crawler.request_delay = 3.0  # 增加延迟到3秒
    crawler.max_retries = 5       # 增加重试次数到5次
    crawler.timeout = 60          # 增加超时时间到60秒

    # 自定义headers
    crawler.headers.update({
        'User-Agent': 'Custom Bot 1.0',
        'Accept-Language': 'zh-CN,zh;q=0.9'
    })

    print("\n自定义配置:")
    print(f"  请求延迟: {crawler.request_delay} 秒")
    print(f"  最大重试: {crawler.max_retries} 次")
    print(f"  请求超时: {crawler.timeout} 秒")
    print(f"  User-Agent: {crawler.headers.get('User-Agent')}")


def main():
    """运行所有示例"""
    print("\n" + "=" * 70)
    print("爬虫引擎使用示例")
    print("=" * 70)

    examples = [
        ("基本爬取", example_1_basic_crawling),
        ("爬取并解析", example_2_crawl_and_parse),
        ("数据清洗", example_3_data_cleaning),
        ("多友商爬取", example_4_multiple_competitors),
        ("自定义配置", example_5_custom_crawler),
    ]

    print("\n可用示例:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")

    choice = input("\n请选择要运行的示例 (1-5, 0=全部, q=退出): ").strip()

    if choice.lower() == 'q':
        print("再见!")
        return

    try:
        if choice == '0':
            # 运行所有示例
            for name, func in examples:
                func()
        else:
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                examples[idx][1]()
            else:
                print("无效的选择")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 70)
    print("示例运行完成")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
