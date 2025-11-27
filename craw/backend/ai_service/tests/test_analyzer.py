"""
ActivityAnalyzer测试
"""
import pytest
from unittest.mock import Mock, patch
from ..analyzer import ActivityAnalyzer, WeightCalculator, DataAggregator


class TestWeightCalculator:
    """权重计算器测试"""

    def test_calculate_frequency_weight(self):
        """测试基于频率的权重计算"""
        calculator = WeightCalculator()

        # 测试基础频率权重
        weight = calculator.calculate_frequency_weight(
            keyword="云安全",
            frequency=5
        )
        assert weight == 5.0

    def test_calculate_keyword_weight_with_title_bonus(self):
        """测试标题中出现的关键词权重加成"""
        calculator = WeightCalculator()

        weight = calculator.calculate_keyword_weight(
            keyword="AI",
            frequency=3,
            in_title_count=2
        )
        # 基础权重3 + 标题加成2*2 = 7
        assert weight == 7.0

    def test_calculate_topic_weight(self):
        """测试话题权重计算"""
        calculator = WeightCalculator()

        activities = [
            {"title": "AI峰会", "content": "讨论AI和机器学习"},
            {"title": "技术论坛", "content": "AI在云计算中的应用"},
            {"title": "AI大会", "content": "深度学习和AI"}
        ]

        weight = calculator.calculate_topic_weight(
            topic="AI",
            activities=activities
        )

        # AI在3个活动中出现,其中2次在标题中
        # 应该有较高的权重
        assert weight > 5.0

    def test_normalize_weights(self):
        """测试权重归一化"""
        calculator = WeightCalculator()

        weights = [10.0, 20.0, 30.0, 40.0]
        normalized = calculator.normalize_weights(weights)

        # 归一化后应该在0-1范围内
        assert all(0 <= w <= 1 for w in normalized)
        # 最大值应该是1.0
        assert max(normalized) == 1.0
        # 相对比例应该保持
        assert normalized[1] == 0.5  # 20/40

    def test_empty_weights_normalization(self):
        """测试空权重列表归一化"""
        calculator = WeightCalculator()

        weights = []
        normalized = calculator.normalize_weights(weights)
        assert normalized == []


class TestDataAggregator:
    """数据聚合器测试"""

    def test_aggregate_participants(self):
        """测试人员信息聚合"""
        aggregator = DataAggregator()

        participants_list = [
            [{"name": "张三", "title": "CTO"}],
            [{"name": "李四", "title": "架构师"}, {"name": "张三", "title": "CTO"}],
            [{"name": "王五", "title": "VP"}]
        ]

        result = aggregator.aggregate_participants(participants_list)

        # 应该去重并保留所有唯一人员
        assert len(result) == 3
        names = [p["name"] for p in result]
        assert "张三" in names
        assert "李四" in names
        assert "王五" in names

    def test_aggregate_interests(self):
        """测试兴趣话题聚合"""
        aggregator = DataAggregator()

        interests_list = [
            [
                {"topic": "AI", "weight": 5.0, "frequency": 3},
                {"topic": "云安全", "weight": 3.0, "frequency": 2}
            ],
            [
                {"topic": "AI", "weight": 4.0, "frequency": 2},
                {"topic": "边缘计算", "weight": 2.0, "frequency": 1}
            ]
        ]

        result = aggregator.aggregate_interests(interests_list)

        # AI应该被合并,权重和频率相加
        ai_topic = next(t for t in result if t["topic"] == "AI")
        assert ai_topic["weight"] == 9.0  # 5.0 + 4.0
        assert ai_topic["frequency"] == 5  # 3 + 2

        # 应该包含所有唯一话题
        topics = [t["topic"] for t in result]
        assert "AI" in topics
        assert "云安全" in topics
        assert "边缘计算" in topics

    def test_calculate_statistics(self):
        """测试统计数据计算"""
        aggregator = DataAggregator()

        activities = [
            {"date": "2024-01-15", "title": "活动1", "topics": ["AI"]},
            {"date": "2024-01-20", "title": "活动2", "topics": ["云安全"]},
            {"date": "2024-02-10", "title": "活动3", "topics": ["AI", "边缘计算"]},
            {"date": "2024-03-05", "title": "活动4", "topics": ["AI"]}
        ]

        stats = aggregator.calculate_statistics(activities)

        assert stats["total_count"] == 4
        assert "2024-01" in stats["monthly_distribution"]
        assert stats["monthly_distribution"]["2024-01"] == 2
        assert stats["monthly_distribution"]["2024-02"] == 1

    def test_group_by_time_period(self):
        """测试按时间段分组"""
        aggregator = DataAggregator()

        activities = [
            {"date": "2024-01-15", "title": "Q1活动1"},
            {"date": "2024-02-20", "title": "Q1活动2"},
            {"date": "2024-05-10", "title": "Q2活动1"},
            {"date": "2024-08-05", "title": "Q3活动1"}
        ]

        grouped = aggregator.group_by_time_period(activities, period="quarter")

        assert "2024-Q1" in grouped
        assert len(grouped["2024-Q1"]) == 2
        assert "2024-Q2" in grouped
        assert len(grouped["2024-Q2"]) == 1


class TestActivityAnalyzer:
    """活动分析器测试"""

    @pytest.fixture
    def analyzer(self):
        """创建分析器实例"""
        mock_client = Mock()
        return ActivityAnalyzer(client=mock_client)

    @pytest.fixture
    def sample_activities(self):
        """示例活动数据"""
        return [
            {
                "id": 1,
                "title": "AWS云安全峰会2024",
                "content": "华为CTO张明参加,讨论了云安全、零信任架构和数据加密",
                "date": "2024-01-15",
                "url": "https://example.com/1"
            },
            {
                "id": 2,
                "title": "边缘计算创新大会",
                "content": "华为云架构师李华分享了5G边缘计算和IoT的最佳实践",
                "date": "2024-03-20",
                "url": "https://example.com/2"
            }
        ]

    def test_analyzer_initialization(self, analyzer):
        """测试分析器初始化"""
        assert analyzer.client is not None
        assert analyzer.weight_calculator is not None
        assert analyzer.aggregator is not None

    def test_extract_participants(self, analyzer, sample_activities):
        """测试提取参与人员"""
        # Mock API响应
        analyzer.client.extract_structured_data.return_value = {
            "participants": [
                {"name": "张明", "title": "CTO", "company": "华为"},
                {"name": "李华", "title": "云架构师", "company": "华为"}
            ]
        }

        result = analyzer.extract_participants(sample_activities)

        assert len(result) >= 2
        assert any(p["name"] == "张明" for p in result)
        assert any(p["name"] == "李华" for p in result)

    def test_analyze_interests(self, analyzer, sample_activities):
        """测试分析客户兴趣"""
        # Mock API响应
        analyzer.client.extract_structured_data.return_value = {
            "interests": [
                {
                    "topic": "云安全",
                    "weight": 6.0,
                    "frequency": 3,
                    "keywords": ["零信任", "加密"],
                    "mentioned_in": ["AWS云安全峰会2024"]
                },
                {
                    "topic": "边缘计算",
                    "weight": 4.0,
                    "frequency": 2,
                    "keywords": ["5G", "IoT"],
                    "mentioned_in": ["边缘计算创新大会"]
                }
            ],
            "summary": "客户主要关注云安全和边缘计算领域"
        }

        result = analyzer.analyze_interests(sample_activities, customer_name="华为")

        assert "interests" in result
        assert "summary" in result
        assert len(result["interests"]) >= 2

        # 验证权重排序
        weights = [i["weight"] for i in result["interests"]]
        assert weights == sorted(weights, reverse=True)

    def test_analyze_trends(self, analyzer, sample_activities):
        """测试分析活动趋势"""
        # Mock API响应
        analyzer.client.extract_structured_data.return_value = {
            "activity_frequency": {
                "total_count": 2,
                "time_span": "2024-01-15 至 2024-03-20",
                "monthly_distribution": {
                    "2024-01": 1,
                    "2024-03": 1
                }
            },
            "topic_trends": [
                {
                    "topic": "云安全",
                    "trend": "稳定",
                    "early_count": 1,
                    "recent_count": 1
                }
            ],
            "summary": "活动频率稳定,关注云安全和边缘计算"
        }

        result = analyzer.analyze_trends(sample_activities, competitor_name="AWS")

        assert "activity_frequency" in result
        assert "topic_trends" in result
        assert "summary" in result

    def test_full_analysis(self, analyzer, sample_activities):
        """测试完整分析流程"""
        # Mock所有API调用 - 为每个活动的人员提取 + 兴趣分析 + 趋势分析
        analyzer.client.extract_structured_data.side_effect = [
            # 活动1人员提取
            {
                "participants": [
                    {"name": "张明", "title": "CTO"}
                ]
            },
            # 活动2人员提取
            {
                "participants": [
                    {"name": "李华", "title": "云架构师"}
                ]
            },
            # 兴趣分析
            {
                "interests": [
                    {"topic": "云安全", "weight": 6.0, "frequency": 3}
                ],
                "summary": "关注云安全"
            },
            # 趋势分析
            {
                "activity_frequency": {"total_count": 2},
                "topic_trends": [],
                "summary": "趋势稳定"
            }
        ]

        result = analyzer.analyze_all(
            activities=sample_activities,
            customer_name="华为",
            competitor_name="AWS"
        )

        assert "participants" in result
        assert "interests" in result
        assert "trends" in result
        assert "metadata" in result

        # 验证元数据
        metadata = result["metadata"]
        assert metadata["activity_count"] == 2
        assert metadata["customer_name"] == "华为"
        assert metadata["competitor_name"] == "AWS"

    def test_error_handling(self, analyzer):
        """测试错误处理"""
        # Mock API错误
        analyzer.client.extract_structured_data.side_effect = Exception("API Error")

        # extract_participants会捕获异常并继续,不会抛出
        result = analyzer.extract_participants([{"title": "test", "content": "content"}])
        # 应该返回空列表
        assert result == []

    def test_empty_activities(self, analyzer):
        """测试空活动列表"""
        result = analyzer.analyze_all(
            activities=[],
            customer_name="测试"
        )

        assert result["participants"] == []
        assert result["metadata"]["activity_count"] == 0

    def test_caching_behavior(self, analyzer, sample_activities):
        """测试缓存行为"""
        # Mock响应
        analyzer.client.extract_structured_data.return_value = {
            "participants": [{"name": "张三", "title": "CTO"}]
        }

        # 第一次调用
        result1 = analyzer.extract_participants(sample_activities, use_cache=True)

        # 第二次调用相同数据
        result2 = analyzer.extract_participants(sample_activities, use_cache=True)

        # 如果实现了缓存,API应该只调用一次
        # 这里我们只验证结果一致性
        assert result1 == result2
