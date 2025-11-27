#!/usr/bin/env python3
"""
AI分析服务基础使用示例
展示如何使用Kimi API进行友商活动分析
"""
import os
import sys
import json

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client import KimiClient
from analyzer import ActivityAnalyzer
from prompts import PromptTemplates


def example_1_basic_chat():
    """示例1: 基础对话"""
    print("=" * 60)
    print("示例1: 基础对话")
    print("=" * 60)

    # 创建客户端
    client = KimiClient()

    # 发送简单问题
    result = client.chat("请简单介绍一下云安全的核心概念")

    print(f"回复: {result['content'][:200]}...")
    print(f"Token使用: {result['usage']['total_tokens']}")
    print(f"估算成本: {client.get_estimated_cost():.4f}元\n")


def example_2_participant_extraction():
    """示例2: 提取参与人员信息"""
    print("=" * 60)
    print("示例2: 提取参与人员信息")
    print("=" * 60)

    client = KimiClient()

    # 模拟新闻内容
    news_content = """
    AWS中国区今日宣布与华为技术有限公司达成战略合作。
    华为公司CTO张明博士和云架构部总监李华女士参加了在深圳举办的
    "AWS云安全创新峰会2024"。会上,双方就云安全、边缘计算和
    AI赋能企业数字化转型等议题进行了深入探讨。
    华为方面表示对AWS的零信任架构和数据加密方案非常感兴趣。
    """

    # 使用Prompt模板
    prompts = PromptTemplates()
    prompt = prompts.participant_extraction(news_content)

    # 提取结构化数据
    result = client.extract_structured_data(
        content=news_content,
        instruction=prompt,
        temperature=0.1  # 低温度提高准确性
    )

    print("提取的参与人员:")
    for person in result.get("participants", []):
        print(f"  - {person.get('name')}, {person.get('title')}, {person.get('company', 'N/A')}")

    print(f"\nToken使用: {client.get_stats()['total_tokens']}")
    print(f"估算成本: {client.get_estimated_cost():.4f}元\n")


def example_3_interest_analysis():
    """示例3: 客户兴趣分析"""
    print("=" * 60)
    print("示例3: 客户兴趣分析")
    print("=" * 60)

    analyzer = ActivityAnalyzer()

    # 模拟活动数据
    activities = [
        {
            "title": "AWS云安全峰会2024",
            "content": "华为参与讨论了云安全、零信任架构、数据加密等话题",
            "date": "2024-01-15"
        },
        {
            "title": "边缘计算创新大会",
            "content": "华为分享了5G边缘计算和IoT设备管理的实践经验",
            "date": "2024-03-20"
        },
        {
            "title": "AI赋能企业数字化转型论坛",
            "content": "探讨了机器学习、大数据分析和AI在云平台的应用",
            "date": "2024-06-10"
        }
    ]

    # 分析客户兴趣
    result = analyzer.analyze_interests(
        activities=activities,
        customer_name="华为"
    )

    print(f"兴趣总结: {result['summary']}\n")
    print("兴趣话题(按权重排序):")
    for interest in result['interests'][:5]:  # 显示前5个
        print(f"  - {interest['topic']}: 权重={interest['weight']}, "
              f"频率={interest['frequency']}")

    # 显示成本
    cost_info = analyzer.get_analysis_cost()
    print(f"\n分析成本: {cost_info['estimated_cost_cny']:.4f}元")
    print(f"缓存命中率: {cost_info['cache_hit_rate']*100:.1f}%\n")


def example_4_trend_analysis():
    """示例4: 活动趋势分析"""
    print("=" * 60)
    print("示例4: 活动趋势分析")
    print("=" * 60)

    analyzer = ActivityAnalyzer()

    # 模拟一年的活动数据
    activities = [
        {"date": "2024-01-15", "title": "Q1云安全峰会", "topics": ["云安全", "加密"]},
        {"date": "2024-01-28", "title": "新年技术展望", "topics": ["AI", "云计算"]},
        {"date": "2024-03-10", "title": "边缘计算论坛", "topics": ["边缘计算", "5G"]},
        {"date": "2024-05-20", "title": "AI创新大会", "topics": ["AI", "机器学习"]},
        {"date": "2024-06-15", "title": "云原生技术峰会", "topics": ["容器", "K8s"]},
        {"date": "2024-09-01", "title": "AI+边缘计算研讨会", "topics": ["AI", "边缘计算"]},
        {"date": "2024-10-20", "title": "年度云安全大会", "topics": ["云安全", "零信任"]},
    ]

    # 趋势分析
    result = analyzer.analyze_trends(
        activities=activities,
        competitor_name="AWS"
    )

    print(f"活动总数: {result['activity_frequency']['total_count']}")
    print(f"时间跨度: {result['activity_frequency']['time_span']}\n")

    print("月度分布:")
    for month, count in sorted(result['activity_frequency']['monthly_distribution'].items()):
        print(f"  {month}: {count}场活动")

    print(f"\n趋势总结: {result['summary']}\n")


def example_5_full_analysis():
    """示例5: 完整分析流程"""
    print("=" * 60)
    print("示例5: 完整分析流程")
    print("=" * 60)

    analyzer = ActivityAnalyzer()

    # 完整的活动数据
    activities = [
        {
            "id": 1,
            "title": "AWS云安全峰会2024",
            "content": "华为CTO张明参加,讨论云安全、零信任架构和数据加密",
            "date": "2024-01-15",
            "url": "https://example.com/1"
        },
        {
            "id": 2,
            "title": "边缘计算创新大会",
            "content": "华为云架构师李华分享5G边缘计算和IoT最佳实践",
            "date": "2024-03-20",
            "url": "https://example.com/2"
        }
    ]

    # 执行完整分析
    print("开始分析...")
    result = analyzer.analyze_all(
        activities=activities,
        customer_name="华为",
        competitor_name="AWS"
    )

    # 显示结果
    print(f"\n参与人员({len(result['participants'])}人):")
    for person in result['participants']:
        print(f"  - {person['name']}, {person['title']}")

    print(f"\n兴趣话题:")
    for interest in result['interests']['interests'][:3]:
        print(f"  - {interest['topic']} (权重: {interest['weight']})")

    print(f"\n活动统计:")
    stats = result['statistics']
    print(f"  总活动数: {stats['total_count']}")
    print(f"  时间范围: {stats['time_span']}")

    # 成本信息
    cost_info = analyzer.get_analysis_cost()
    print(f"\n成本信息:")
    print(f"  总Token数: {cost_info['total_tokens']}")
    print(f"  估算成本: {cost_info['estimated_cost_cny']:.4f}元")
    print(f"  请求次数: {cost_info['request_count']}")
    print(f"  缓存命中率: {cost_info['cache_hit_rate']*100:.1f}%\n")


def example_6_caching():
    """示例6: 缓存机制演示"""
    print("=" * 60)
    print("示例6: 缓存机制演示")
    print("=" * 60)

    client = KimiClient(cache_enabled=True)

    # 第一次查询
    print("第一次查询...")
    result1 = client.chat("什么是云原生?")
    stats1 = client.get_stats()
    print(f"Token使用: {stats1['total_tokens']}")
    print(f"缓存命中: {stats1['cache_hits']}")

    # 第二次相同查询(应该使用缓存)
    print("\n第二次相同查询...")
    result2 = client.chat("什么是云原生?")
    stats2 = client.get_stats()
    print(f"Token使用: {stats2['total_tokens']}")
    print(f"缓存命中: {stats2['cache_hits']}")
    print(f"缓存命中率: {stats2['cache_hit_rate']*100:.1f}%")

    print(f"\n节省的成本: {(stats1['total_tokens'] / 1000) * 0.01:.4f}元\n")


def main():
    """运行所有示例"""
    print("\n" + "=" * 60)
    print("AI分析服务使用示例")
    print("=" * 60 + "\n")

    # 检查API Key
    api_key = os.getenv('MOONSHOT_API_KEY')
    if not api_key:
        print("警告: 未设置MOONSHOT_API_KEY环境变量")
        print("这些示例将使用mock数据运行\n")

    examples = [
        ("基础对话", example_1_basic_chat),
        ("人员信息提取", example_2_participant_extraction),
        ("客户兴趣分析", example_3_interest_analysis),
        ("活动趋势分析", example_4_trend_analysis),
        ("完整分析流程", example_5_full_analysis),
        ("缓存机制", example_6_caching),
    ]

    for i, (name, func) in enumerate(examples, 1):
        try:
            func()
        except Exception as e:
            print(f"示例{i}执行出错: {e}\n")

    print("=" * 60)
    print("所有示例执行完毕")
    print("=" * 60)


if __name__ == "__main__":
    # 设置测试用的API Key(如果没有)
    if not os.getenv('MOONSHOT_API_KEY'):
        print("提示: 请设置环境变量 MOONSHOT_API_KEY 以运行实际API调用")
        print("示例: export MOONSHOT_API_KEY='your_api_key'\n")

    # 注释掉main()以避免实际API调用
    # main()

    print("示例代码已准备就绪")
    print("要运行示例,请取消注释 main() 调用并设置API Key")
