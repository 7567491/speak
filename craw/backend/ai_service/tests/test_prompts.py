"""
Prompt模板测试
"""
import pytest
from ..prompts import PromptTemplates


class TestPromptTemplates:
    """Prompt模板测试类"""

    @pytest.fixture
    def templates(self):
        """创建模板实例"""
        return PromptTemplates()

    def test_participant_extraction_prompt(self, templates):
        """测试人员信息提取Prompt"""
        content = """
        AWS中国区宣布与华为技术有限公司达成战略合作。华为公司CTO张明和云架构师李华
        参加了在深圳举办的"AWS云安全创新峰会2024"。
        """

        prompt = templates.participant_extraction(content)

        # 验证Prompt包含必要的指令
        assert "人员" in prompt or "参与者" in prompt or "姓名" in prompt
        assert "职位" in prompt or "title" in prompt or "职务" in prompt
        assert "JSON" in prompt
        assert content in prompt

    def test_interest_analysis_prompt(self, templates):
        """测试客户兴趣分析Prompt"""
        activities = [
            {
                "title": "AWS云安全创新峰会",
                "content": "讨论了云安全、零信任架构和数据加密方案"
            },
            {
                "title": "边缘计算研讨会",
                "content": "探讨了5G边缘计算和IoT设备管理"
            }
        ]

        prompt = templates.interest_analysis(activities, customer_name="华为")

        # 验证Prompt包含分析指令
        assert "兴趣" in prompt or "关注" in prompt
        assert "技术" in prompt or "话题" in prompt or "领域" in prompt
        assert "JSON" in prompt
        assert "华为" in prompt
        # 验证包含活动内容
        assert "云安全" in prompt
        assert "边缘计算" in prompt

    def test_trend_analysis_prompt(self, templates):
        """测试活动趋势分析Prompt"""
        activities = [
            {
                "date": "2024-01-15",
                "title": "Q1云安全峰会",
                "topics": ["云安全", "数据加密"]
            },
            {
                "date": "2024-06-20",
                "title": "Q2 AI创新大会",
                "topics": ["AI", "机器学习"]
            },
            {
                "date": "2024-09-10",
                "title": "Q3边缘计算论坛",
                "topics": ["边缘计算", "5G"]
            }
        ]

        prompt = templates.trend_analysis(activities, competitor_name="AWS")

        # 验证Prompt包含趋势分析指令
        assert "趋势" in prompt or "变化" in prompt
        assert "时间" in prompt or "日期" in prompt or "时序" in prompt
        assert "JSON" in prompt
        assert "AWS" in prompt
        # 验证包含时间信息
        assert "2024" in prompt

    def test_prompt_with_empty_content(self, templates):
        """测试空内容的Prompt生成"""
        prompt = templates.participant_extraction("")

        # 应该仍然生成有效的Prompt
        assert len(prompt) > 0
        assert "JSON" in prompt

    def test_prompt_with_special_characters(self, templates):
        """测试包含特殊字符的内容"""
        content = """
        测试内容包含特殊字符:
        - 引号: "hello" 'world'
        - 大括号: {key: value}
        - 反斜杠: C:\\path\\to\\file
        """

        prompt = templates.participant_extraction(content)

        # 应该正确处理特殊字符
        assert content in prompt
        assert len(prompt) > 0

    def test_all_prompts_return_strings(self, templates):
        """测试所有Prompt方法都返回字符串"""
        prompts = [
            templates.participant_extraction("test"),
            templates.interest_analysis([{"title": "test", "content": "test"}]),
            templates.trend_analysis([{"date": "2024-01-01", "title": "test"}])
        ]

        for prompt in prompts:
            assert isinstance(prompt, str)
            assert len(prompt) > 0

    def test_prompt_json_format_specification(self, templates):
        """测试Prompt是否明确指定了JSON输出格式"""
        content = "测试内容"

        prompts = [
            templates.participant_extraction(content),
            templates.interest_analysis([{"title": "test", "content": "test"}]),
            templates.trend_analysis([{"date": "2024-01-01", "title": "test"}])
        ]

        for prompt in prompts:
            # 应该包含JSON格式的示例或说明
            assert "JSON" in prompt or "json" in prompt
            # 应该要求只返回JSON
            assert "只返回" in prompt or "仅返回" in prompt or "only" in prompt.lower()

    def test_participant_extraction_output_schema(self, templates):
        """测试人员提取Prompt包含输出schema"""
        prompt = templates.participant_extraction("test")

        # 应该包含输出字段说明
        expected_fields = ["name", "title", "姓名", "职位"]
        assert any(field in prompt for field in expected_fields)

    def test_interest_analysis_with_weights(self, templates):
        """测试兴趣分析Prompt包含权重说明"""
        activities = [
            {"title": "test1", "content": "云安全 云安全 AI"},
            {"title": "test2", "content": "云安全 边缘计算"}
        ]

        prompt = templates.interest_analysis(activities)

        # 应该包含权重或频率相关说明
        weight_keywords = ["权重", "频率", "次数", "weight", "frequency"]
        assert any(keyword in prompt.lower() for keyword in weight_keywords)

    def test_trend_analysis_time_series(self, templates):
        """测试趋势分析Prompt包含时间序列分析指令"""
        activities = [
            {"date": "2024-01-01", "title": "Event 1", "topics": ["AI"]},
            {"date": "2024-06-01", "title": "Event 2", "topics": ["Cloud"]}
        ]

        prompt = templates.trend_analysis(activities)

        # 应该包含时间序列相关指令
        time_keywords = ["时间", "日期", "趋势", "变化", "time", "trend"]
        assert any(keyword in prompt.lower() for keyword in time_keywords)
