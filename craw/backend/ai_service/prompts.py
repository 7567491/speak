"""
AI Prompt模板
用于友商活动分析的结构化数据提取
"""
from typing import List, Dict, Any, Optional
import json


class PromptTemplates:
    """
    AI分析的Prompt模板集合

    包含三种主要分析类型:
    1. 人员信息提取
    2. 客户兴趣分析
    3. 活动趋势分析
    """

    @staticmethod
    def participant_extraction(content: str) -> str:
        """
        生成人员信息提取的Prompt

        从活动新闻中提取参与人员的姓名和职位

        Args:
            content: 活动新闻内容

        Returns:
            Prompt字符串
        """
        prompt = f"""请从以下活动新闻中提取参与人员信息,以JSON格式返回。

新闻内容:
{content}

请提取:
1. 参与人员的姓名(完整姓名)
2. 参与人员的职位/头衔
3. 所属公司(如果明确提到)

输出格式(JSON):
{{
    "participants": [
        {{
            "name": "姓名",
            "title": "职位",
            "company": "公司名称(可选)"
        }}
    ]
}}

注意事项:
- 只提取明确提到的人员信息,不要猜测
- 如果没有找到人员信息,返回空数组
- 只返回JSON格式,不要其他说明文字

"""
        return prompt

    @staticmethod
    def interest_analysis(
        activities: List[Dict[str, Any]],
        customer_name: Optional[str] = None
    ) -> str:
        """
        生成客户兴趣分析的Prompt

        分析客户在多个活动中感兴趣的技术话题,并计算权重

        Args:
            activities: 活动列表,每个活动包含title和content
            customer_name: 客户名称(可选)

        Returns:
            Prompt字符串
        """
        customer_info = f"客户: {customer_name}\n" if customer_name else ""

        activities_text = "\n\n".join([
            f"活动{i+1}: {act.get('title', '未知标题')}\n内容: {act.get('content', '')}"
            for i, act in enumerate(activities)
        ])

        prompt = f"""请分析{customer_info}在以下友商活动中感兴趣的技术话题和领域。

{activities_text}

请执行以下分析:
1. 识别客户感兴趣的技术话题(如: 云安全、AI、边缘计算、大数据等)
2. 根据话题在不同活动中出现的频率计算权重
3. 识别关键词并统计出现次数
4. 按权重排序,权重计算规则:
   - 基础权重 = 出现次数
   - 如果在标题中出现,权重 +2
   - 如果重复提及,每次额外 +1

输出格式(JSON):
{{
    "interests": [
        {{
            "topic": "技术话题",
            "weight": 5.0,
            "frequency": 3,
            "keywords": ["关键词1", "关键词2"],
            "mentioned_in": ["活动1标题", "活动2标题"]
        }}
    ],
    "summary": "客户兴趣的简短总结(1-2句话)"
}}

只返回JSON格式,不要其他说明文字。
"""
        return prompt

    @staticmethod
    def trend_analysis(
        activities: List[Dict[str, Any]],
        competitor_name: Optional[str] = None
    ) -> str:
        """
        生成活动趋势分析的Prompt

        分析友商活动随时间的变化趋势

        Args:
            activities: 活动列表,包含date、title、topics等信息
            competitor_name: 友商名称(可选)

        Returns:
            Prompt字符串
        """
        competitor_info = f"友商: {competitor_name}\n" if competitor_name else "友商"

        # 按时间排序活动
        sorted_activities = sorted(
            activities,
            key=lambda x: x.get('date', '1900-01-01')
        )

        activities_text = "\n".join([
            f"- {act.get('date', '未知日期')}: {act.get('title', '未知标题')} "
            f"(话题: {', '.join(act.get('topics', []))})"
            for act in sorted_activities
        ])

        prompt = f"""请分析{competitor_info}市场活动的时间趋势。

活动列表(按时间排序):
{activities_text}

请执行以下分析:
1. 识别活动频率的变化趋势(月度/季度)
2. 分析技术话题的演变(哪些话题热度上升/下降)
3. 识别关键时间节点(活动密集期、主题转变期)
4. 预测未来可能的关注方向

输出格式(JSON):
{{
    "activity_frequency": {{
        "total_count": 10,
        "time_span": "2024-01-01 至 2024-12-31",
        "monthly_distribution": {{
            "2024-01": 2,
            "2024-02": 1
        }}
    }},
    "topic_trends": [
        {{
            "topic": "AI",
            "trend": "上升",
            "early_count": 2,
            "recent_count": 5,
            "change_percentage": 150.0
        }}
    ],
    "key_periods": [
        {{
            "period": "2024-Q2",
            "event_count": 4,
            "focus": "云安全",
            "significance": "活动密集期"
        }}
    ],
    "predictions": [
        "基于趋势,预计Q4将重点关注...",
        "某某技术话题热度持续上升"
    ],
    "summary": "整体趋势的简短总结(2-3句话)"
}}

只返回JSON格式,不要其他说明文字。
"""
        return prompt

    @staticmethod
    def activity_summary(activity_data: Dict[str, Any]) -> str:
        """
        生成单个活动摘要的Prompt

        Args:
            activity_data: 活动数据,包含title、content等

        Returns:
            Prompt字符串
        """
        prompt = f"""请为以下活动生成简洁的摘要。

活动标题: {activity_data.get('title', '未知')}
活动内容:
{activity_data.get('content', '')}

请提取:
1. 活动的主要目的
2. 涉及的关键技术或产品
3. 目标受众或参与方
4. 核心价值主张

输出格式(JSON):
{{
    "summary": "活动摘要(50-100字)",
    "key_technologies": ["技术1", "技术2"],
    "target_audience": "目标受众",
    "value_proposition": "核心价值"
}}

只返回JSON格式,不要其他说明文字。
"""
        return prompt

    @staticmethod
    def competitor_comparison(
        competitor_activities: Dict[str, List[Dict[str, Any]]]
    ) -> str:
        """
        生成多友商对比分析的Prompt

        Args:
            competitor_activities: 友商名称到活动列表的映射

        Returns:
            Prompt字符串
        """
        competitors_text = ""
        for competitor, activities in competitor_activities.items():
            competitors_text += f"\n{competitor}:\n"
            for act in activities[:5]:  # 只显示前5个活动
                competitors_text += f"  - {act.get('title', '未知')}\n"

        prompt = f"""请对比分析以下友商的市场活动策略。

{competitors_text}

请分析:
1. 各友商的活动频率和规模对比
2. 技术重点和战略方向的差异
3. 目标客户群体的差异
4. 各友商的优势和特色

输出格式(JSON):
{{
    "comparison": [
        {{
            "competitor": "友商名称",
            "activity_count": 10,
            "focus_areas": ["领域1", "领域2"],
            "target_customers": "客户群体",
            "strengths": ["优势1", "优势2"]
        }}
    ],
    "market_insights": [
        "洞察1",
        "洞察2"
    ],
    "recommendations": [
        "建议1",
        "建议2"
    ]
}}

只返回JSON格式,不要其他说明文字。
"""
        return prompt

    @staticmethod
    def validate_prompt_output(prompt_type: str, output: str) -> bool:
        """
        验证Prompt输出是否符合预期格式

        Args:
            prompt_type: Prompt类型
            output: AI返回的输出

        Returns:
            是否有效
        """
        try:
            data = json.loads(output)

            # 根据类型验证必需字段
            if prompt_type == "participant_extraction":
                return "participants" in data
            elif prompt_type == "interest_analysis":
                return "interests" in data and "summary" in data
            elif prompt_type == "trend_analysis":
                return all(k in data for k in [
                    "activity_frequency", "topic_trends", "summary"
                ])
            elif prompt_type == "activity_summary":
                return "summary" in data and "key_technologies" in data

            return True
        except (json.JSONDecodeError, KeyError):
            return False
