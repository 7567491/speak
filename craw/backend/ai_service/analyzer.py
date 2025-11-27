"""
AI活动分析器
结合Kimi API和本地算法进行综合分析
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import defaultdict
import hashlib
import json

from .client import KimiClient
from .prompts import PromptTemplates

logger = logging.getLogger(__name__)


class WeightCalculator:
    """
    权重计算器
    实现多种权重计算算法
    """

    @staticmethod
    def calculate_frequency_weight(keyword: str, frequency: int) -> float:
        """
        基于频率计算权重

        Args:
            keyword: 关键词
            frequency: 出现次数

        Returns:
            权重值
        """
        return float(frequency)

    @staticmethod
    def calculate_keyword_weight(
        keyword: str,
        frequency: int,
        in_title_count: int = 0
    ) -> float:
        """
        计算关键词权重(包含标题加成)

        Args:
            keyword: 关键词
            frequency: 总出现次数
            in_title_count: 在标题中出现次数

        Returns:
            权重值
        """
        # 基础权重
        weight = float(frequency)

        # 标题中出现加权(每次+2)
        weight += in_title_count * 2

        return weight

    @staticmethod
    def calculate_topic_weight(
        topic: str,
        activities: List[Dict[str, Any]]
    ) -> float:
        """
        计算话题在多个活动中的权重

        Args:
            topic: 话题名称
            activities: 活动列表

        Returns:
            权重值
        """
        weight = 0.0
        topic_lower = topic.lower()

        for activity in activities:
            title = activity.get("title", "").lower()
            content = activity.get("content", "").lower()

            # 在内容中出现
            content_count = content.count(topic_lower)
            weight += content_count

            # 在标题中出现(加权)
            if topic_lower in title:
                weight += 2

        return weight

    @staticmethod
    def normalize_weights(weights: List[float]) -> List[float]:
        """
        归一化权重到0-1范围

        Args:
            weights: 权重列表

        Returns:
            归一化后的权重列表
        """
        if not weights:
            return []

        max_weight = max(weights)
        if max_weight == 0:
            return [0.0] * len(weights)

        return [w / max_weight for w in weights]


class DataAggregator:
    """
    数据聚合器
    用于合并和统计多个分析结果
    """

    @staticmethod
    def aggregate_participants(
        participants_list: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        聚合多个人员列表,去重

        Args:
            participants_list: 多个人员列表

        Returns:
            去重后的人员列表
        """
        seen = set()
        unique_participants = []

        for participants in participants_list:
            for person in participants:
                # 使用姓名作为唯一标识
                key = (person.get("name"), person.get("title"))
                if key not in seen:
                    seen.add(key)
                    unique_participants.append(person)

        return unique_participants

    @staticmethod
    def aggregate_interests(
        interests_list: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        聚合多个兴趣分析结果

        Args:
            interests_list: 多个兴趣列表

        Returns:
            聚合后的兴趣列表(按权重排序)
        """
        # 使用话题名称作为键进行聚合
        aggregated = defaultdict(lambda: {
            "topic": "",
            "weight": 0.0,
            "frequency": 0,
            "keywords": [],
            "mentioned_in": []
        })

        for interests in interests_list:
            for interest in interests:
                topic = interest["topic"]
                agg = aggregated[topic]

                # 累加权重和频率
                agg["topic"] = topic
                agg["weight"] += interest.get("weight", 0.0)
                agg["frequency"] += interest.get("frequency", 0)

                # 合并关键词
                keywords = interest.get("keywords", [])
                agg["keywords"].extend(
                    k for k in keywords if k not in agg["keywords"]
                )

                # 合并提及的活动
                mentioned = interest.get("mentioned_in", [])
                agg["mentioned_in"].extend(
                    m for m in mentioned if m not in agg["mentioned_in"]
                )

        # 转换为列表并按权重排序
        result = list(aggregated.values())
        result.sort(key=lambda x: x["weight"], reverse=True)

        return result

    @staticmethod
    def calculate_statistics(
        activities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        计算活动统计数据

        Args:
            activities: 活动列表

        Returns:
            统计数据
        """
        if not activities:
            return {
                "total_count": 0,
                "monthly_distribution": {},
                "time_span": ""
            }

        # 按月份统计
        monthly_dist = defaultdict(int)
        dates = []

        for activity in activities:
            date_str = activity.get("date", "")
            if date_str:
                try:
                    date = datetime.strptime(date_str, "%Y-%m-%d")
                    month_key = date.strftime("%Y-%m")
                    monthly_dist[month_key] += 1
                    dates.append(date)
                except ValueError:
                    pass

        # 时间范围
        time_span = ""
        if dates:
            min_date = min(dates).strftime("%Y-%m-%d")
            max_date = max(dates).strftime("%Y-%m-%d")
            time_span = f"{min_date} 至 {max_date}"

        return {
            "total_count": len(activities),
            "monthly_distribution": dict(monthly_dist),
            "time_span": time_span
        }

    @staticmethod
    def group_by_time_period(
        activities: List[Dict[str, Any]],
        period: str = "month"
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        按时间段分组活动

        Args:
            activities: 活动列表
            period: 时间段类型 ("month", "quarter", "year")

        Returns:
            分组后的活动字典
        """
        grouped = defaultdict(list)

        for activity in activities:
            date_str = activity.get("date", "")
            if not date_str:
                continue

            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")

                if period == "month":
                    key = date.strftime("%Y-%m")
                elif period == "quarter":
                    quarter = (date.month - 1) // 3 + 1
                    key = f"{date.year}-Q{quarter}"
                elif period == "year":
                    key = str(date.year)
                else:
                    key = date.strftime("%Y-%m")

                grouped[key].append(activity)
            except ValueError:
                continue

        return dict(grouped)


class ActivityAnalyzer:
    """
    活动分析器主类
    整合AI分析和本地算法
    """

    def __init__(self, client: Optional[KimiClient] = None):
        """
        初始化分析器

        Args:
            client: Kimi API客户端(如果不提供则创建新实例)
        """
        self.client = client or KimiClient()
        self.prompts = PromptTemplates()
        self.weight_calculator = WeightCalculator()
        self.aggregator = DataAggregator()

        # 简单的内存缓存
        self._cache = {}

    def _get_cache_key(self, method: str, data: Any) -> str:
        """生成缓存键"""
        key_data = {
            "method": method,
            "data": str(data)
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()

    def extract_participants(
        self,
        activities: List[Dict[str, Any]],
        use_cache: bool = True
    ) -> List[Dict[str, Any]]:
        """
        提取参与人员信息

        Args:
            activities: 活动列表
            use_cache: 是否使用缓存

        Returns:
            人员信息列表
        """
        if not activities:
            return []

        # 检查缓存
        cache_key = self._get_cache_key("participants", activities)
        if use_cache and cache_key in self._cache:
            logger.info("Using cached participants data")
            return self._cache[cache_key]

        all_participants = []

        for activity in activities:
            try:
                content = f"{activity.get('title', '')}\n{activity.get('content', '')}"
                prompt = self.prompts.participant_extraction(content)

                result = self.client.extract_structured_data(
                    content=content,
                    instruction=prompt
                )

                participants = result.get("participants", [])
                all_participants.append(participants)

            except Exception as e:
                logger.error(f"Failed to extract participants: {e}")
                continue

        # 聚合去重
        unique_participants = self.aggregator.aggregate_participants(all_participants)

        # 缓存结果
        if use_cache:
            self._cache[cache_key] = unique_participants

        logger.info(f"Extracted {len(unique_participants)} unique participants")
        return unique_participants

    def analyze_interests(
        self,
        activities: List[Dict[str, Any]],
        customer_name: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        分析客户兴趣

        Args:
            activities: 活动列表
            customer_name: 客户名称
            use_cache: 是否使用缓存

        Returns:
            兴趣分析结果
        """
        if not activities:
            return {
                "interests": [],
                "summary": "无活动数据"
            }

        # 检查缓存
        cache_key = self._get_cache_key(
            "interests",
            (activities, customer_name)
        )
        if use_cache and cache_key in self._cache:
            logger.info("Using cached interests data")
            return self._cache[cache_key]

        try:
            prompt = self.prompts.interest_analysis(
                activities=activities,
                customer_name=customer_name
            )

            # 构建分析内容
            content = "\n\n".join([
                f"{act.get('title', '')}\n{act.get('content', '')}"
                for act in activities
            ])

            result = self.client.extract_structured_data(
                content=content,
                instruction=prompt
            )

            # 按权重排序
            interests = result.get("interests", [])
            interests.sort(key=lambda x: x.get("weight", 0), reverse=True)

            result["interests"] = interests

            # 缓存结果
            if use_cache:
                self._cache[cache_key] = result

            logger.info(f"Analyzed {len(interests)} interest topics")
            return result

        except Exception as e:
            logger.error(f"Failed to analyze interests: {e}")
            raise

    def analyze_trends(
        self,
        activities: List[Dict[str, Any]],
        competitor_name: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        分析活动趋势

        Args:
            activities: 活动列表
            competitor_name: 友商名称
            use_cache: 是否使用缓存

        Returns:
            趋势分析结果
        """
        if not activities:
            return {
                "activity_frequency": {"total_count": 0},
                "topic_trends": [],
                "summary": "无活动数据"
            }

        # 检查缓存
        cache_key = self._get_cache_key(
            "trends",
            (activities, competitor_name)
        )
        if use_cache and cache_key in self._cache:
            logger.info("Using cached trends data")
            return self._cache[cache_key]

        try:
            prompt = self.prompts.trend_analysis(
                activities=activities,
                competitor_name=competitor_name
            )

            # 构建分析内容
            content = "\n\n".join([
                f"日期: {act.get('date', '')}\n标题: {act.get('title', '')}\n"
                f"内容: {act.get('content', '')}"
                for act in activities
            ])

            result = self.client.extract_structured_data(
                content=content,
                instruction=prompt
            )

            # 缓存结果
            if use_cache:
                self._cache[cache_key] = result

            logger.info("Trend analysis completed")
            return result

        except Exception as e:
            logger.error(f"Failed to analyze trends: {e}")
            raise

    def analyze_all(
        self,
        activities: List[Dict[str, Any]],
        customer_name: Optional[str] = None,
        competitor_name: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        执行完整分析(人员+兴趣+趋势)

        Args:
            activities: 活动列表
            customer_name: 客户名称
            competitor_name: 友商名称
            use_cache: 是否使用缓存

        Returns:
            完整的分析结果
        """
        logger.info(f"Starting full analysis for {len(activities)} activities")

        # 提取人员
        participants = self.extract_participants(activities, use_cache=use_cache)

        # 分析兴趣
        interests = self.analyze_interests(
            activities,
            customer_name=customer_name,
            use_cache=use_cache
        )

        # 分析趋势
        trends = self.analyze_trends(
            activities,
            competitor_name=competitor_name,
            use_cache=use_cache
        )

        # 计算统计数据
        statistics = self.aggregator.calculate_statistics(activities)

        # 组装结果
        result = {
            "participants": participants,
            "interests": interests,
            "trends": trends,
            "statistics": statistics,
            "metadata": {
                "activity_count": len(activities),
                "customer_name": customer_name,
                "competitor_name": competitor_name,
                "analysis_timestamp": datetime.now().isoformat()
            }
        }

        logger.info("Full analysis completed successfully")
        return result

    def get_analysis_cost(self) -> Dict[str, Any]:
        """
        获取分析成本估算

        Returns:
            成本信息
        """
        stats = self.client.get_stats()
        return {
            "total_tokens": stats["total_tokens"],
            "estimated_cost_cny": stats["estimated_cost"],
            "request_count": stats["request_count"],
            "cache_hit_rate": stats["cache_hit_rate"]
        }

    def clear_cache(self):
        """清空所有缓存"""
        self._cache.clear()
        self.client.clear_cache()
        logger.info("All caches cleared")
