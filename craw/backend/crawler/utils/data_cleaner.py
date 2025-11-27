"""
数据清洗模块
负责从爬取的数据中提取和标准化信息
"""

import re
from datetime import datetime
from typing import List, Dict, Optional, Any
from urllib.parse import urlparse


class DataCleaner:
    """数据清洗器，提供各种数据提取和标准化功能"""

    # 中文公司名称常见后缀 (按长度从长到短排序，避免误匹配)
    COMPANY_SUFFIXES_CN = [
        "技术有限公司", "科技有限公司", "股份有限公司", "集团有限公司",
        "有限公司", "（中国）", "(中国)",
        "（深圳）", "(深圳)", "（北京）", "(北京)", "（上海）", "(上海)",
        "集团", "技术", "科技", "公司"
    ]

    # 英文公司名称常见后缀
    COMPANY_SUFFIXES_EN = [
        ", Inc.", " Inc.", ", LLC", " LLC", ", Ltd.", " Ltd.",
        " Corporation", " Corp.", " Limited", " Co."
    ]

    # 常见职位头衔（用于提取人员信息）
    TITLES_CN = [
        "董事长", "总裁", "CEO", "CTO", "CIO", "CFO", "COO",
        "副总裁", "VP", "总经理", "副总经理", "总监", "副总监",
        "经理", "主管", "部长", "首席", "架构师", "专家", "顾问",
        "总工程师", "工程师"
    ]

    # 人名敬称
    NAME_PREFIXES = ["先生", "女士", "博士", "教授", "Mr.", "Ms.", "Dr.", "Prof."]

    # 常见技术主题关键词
    TECH_TOPICS = [
        # 中文
        "云计算", "人工智能", "机器学习", "深度学习", "大数据", "数据分析",
        "边缘计算", "5G", "物联网", "区块链", "容器", "微服务",
        "数据安全", "网络安全", "信息安全", "DevOps", "自动化",
        "数据库", "存储", "计算", "网络", "AI", "ML",
        # 英文
        "cloud computing", "artificial intelligence", "machine learning",
        "deep learning", "big data", "data analytics", "edge computing",
        "IoT", "blockchain", "containers", "microservices", "cybersecurity",
        "DevOps", "automation", "database", "storage", "networking"
    ]

    def __init__(self):
        """初始化数据清洗器"""
        # 编译正则表达式以提高性能
        self.date_patterns = [
            # 中文日期格式
            re.compile(r'(\d{4})年(\d{1,2})月(\d{1,2})日'),
            # ISO格式
            re.compile(r'(\d{4})-(\d{2})-(\d{2})'),
            re.compile(r'(\d{4})/(\d{2})/(\d{2})'),
            # 英文格式 January 15, 2024
            re.compile(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(\d{4})', re.IGNORECASE)
        ]

        # 月份名称映射
        self.month_map = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }

    def clean_text(self, text: Optional[str]) -> str:
        """
        清理文本，去除多余空白

        Args:
            text: 原始文本

        Returns:
            str: 清理后的文本
        """
        if not text:
            return ""

        # 去除制表符和回车
        text = text.replace('\t', ' ').replace('\r', ' ').replace('\n', ' ')

        # 去除多余空格
        text = re.sub(r'\s+', ' ', text)

        # 去除首尾空白
        return text.strip()

    def normalize_company_name(self, name: Optional[str]) -> str:
        """
        标准化公司名称

        Args:
            name: 原始公司名称

        Returns:
            str: 标准化后的公司名称
        """
        if not name:
            return ""

        # 去除首尾空白
        name = name.strip()

        # 去除中文后缀
        for suffix in self.COMPANY_SUFFIXES_CN:
            if name.endswith(suffix):
                name = name[:-len(suffix)]
                break

        # 去除英文后缀
        for suffix in self.COMPANY_SUFFIXES_EN:
            if name.endswith(suffix):
                name = name[:-len(suffix)]
                break

        return name.strip()

    def normalize_person_name(self, name: Optional[str]) -> str:
        """
        标准化人名

        Args:
            name: 原始人名

        Returns:
            str: 标准化后的人名
        """
        if not name:
            return ""

        name = name.strip()

        # 去除敬称
        for prefix in self.NAME_PREFIXES:
            if name.endswith(prefix):
                name = name[:-len(prefix)]
            if name.startswith(prefix):
                name = name[len(prefix):]

        return name.strip()

    def extract_customer_names(self, text: str) -> List[str]:
        """
        从文本中提取客户公司名称

        Args:
            text: 文本内容

        Returns:
            List[str]: 客户名称列表
        """
        if not text:
            return []

        customers = []

        # 方法: 先按标点符号和连接词分段,然后在每段中匹配
        # 这样可以避免跨句匹配
        segments = re.split(r'[，。、；,;.\s]+|(?:与|和|及)', text)

        for segment in segments:
            if not segment:
                continue

            # 匹配完整公司名
            # 技术/科技有限公司
            match = re.search(r'([\u4e00-\u9fa5]{2,8}(?:技术|科技)有限公司)', segment)
            if match:
                customers.append(match.group(1))
                continue

            # 有限公司
            match = re.search(r'([\u4e00-\u9fa5]{2,8}有限公司)', segment)
            if match:
                customers.append(match.group(1))
                continue

            # 集团
            match = re.search(r'([\u4e00-\u9fa5]{2,8}集团)', segment)
            if match:
                customers.append(match.group(1))
                continue

            # 银行、保险等
            match = re.search(r'([\u4e00-\u9fa5]{2,8}(?:银行|保险|证券|基金))', segment)
            if match:
                customers.append(match.group(1))

        # 英文公司名模式 (大写开头的连续单词)
        en_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})\b'
        en_matches = re.findall(en_pattern, text)
        # 过滤掉一些常见的非公司名词
        en_matches = [m for m in en_matches if len(m) > 3 and not m.startswith(('The ', 'And ', 'Or '))]
        customers.extend(en_matches)

        # 过滤掉常见的动词/介词开头的误匹配
        stopwords = ['帮助', '与', '和', '及', '的', '在', '为', '是', '有', '将', '可']
        customers = [c for c in customers if not any(c.startswith(sw) for sw in stopwords)]

        # 标准化并去重
        customers = [self.normalize_company_name(c) for c in customers]
        customers = [c for c in customers if c and len(c) > 1]  # 移除空字符串和过短的名称

        return list(set(customers))

    def extract_participants(self, text: str) -> List[Dict[str, str]]:
        """
        从文本中提取人员信息（姓名和职位）

        Args:
            text: 文本内容

        Returns:
            List[Dict]: 人员信息列表，每个字典包含name和title
        """
        if not text:
            return []

        participants = []

        # 中文人名+职位模式
        # 匹配: XX公司CTO张三、副总裁李四、总经理王五等
        for title in self.TITLES_CN:
            # 职位在前: "CTO张三" (确保姓名后面不是其他字符)
            pattern1 = rf'{title}([\u4e00-\u9fa5]{{2,4}})(?:表示|认为|指出|说|称|博士|先生|女士|\s|，|。|：|,|\.)'
            matches1 = re.findall(pattern1, text)
            for name in matches1:
                clean_name = self.normalize_person_name(name)
                if clean_name and len(clean_name) >= 2:
                    participants.append({
                        "name": clean_name,
                        "title": title
                    })

            # 职位在后: "张三CTO"、"李四博士"
            pattern2 = rf'(?:公司|企业|集团|组织|团队|部门)([\u4e00-\u9fa5]{{2,4}}){title}'
            matches2 = re.findall(pattern2, text)
            for name in matches2:
                clean_name = self.normalize_person_name(name)
                if clean_name and len(clean_name) >= 2:
                    participants.append({
                        "name": clean_name,
                        "title": title
                    })

        # 去重（基于姓名）
        seen_names = set()
        unique_participants = []
        for p in participants:
            if p["name"] not in seen_names and len(p["name"]) >= 2:
                seen_names.add(p["name"])
                unique_participants.append(p)

        return unique_participants

    def extract_topics(self, text: str) -> List[str]:
        """
        从文本中提取技术主题

        Args:
            text: 文本内容

        Returns:
            List[str]: 主题列表
        """
        if not text:
            return []

        topics = []

        # 将文本转换为小写以进行不区分大小写的匹配
        text_lower = text.lower()

        for topic in self.TECH_TOPICS:
            if topic.lower() in text_lower:
                topics.append(topic)

        return list(set(topics))

    def extract_date_from_text(self, text: str) -> Optional[datetime]:
        """
        从文本中提取日期

        Args:
            text: 文本内容

        Returns:
            datetime: 提取的日期，失败返回None
        """
        if not text:
            return None

        # 尝试各种日期格式
        for pattern in self.date_patterns:
            match = pattern.search(text)
            if match:
                try:
                    groups = match.groups()

                    # 中文日期格式: 2024年1月15日
                    if '年' in match.group(0):
                        year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                        return datetime(year, month, day)

                    # ISO格式: 2024-01-15
                    elif '-' in match.group(0) or '/' in match.group(0):
                        year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                        return datetime(year, month, day)

                    # 英文格式: January 15, 2024
                    elif groups[0].lower() in self.month_map:
                        month_name, day, year = groups[0], int(groups[1]), int(groups[2])
                        month = self.month_map[month_name.lower()]
                        return datetime(year, month, day)

                except (ValueError, IndexError):
                    continue

        return None

    def validate_date(self, date: datetime) -> bool:
        """
        验证日期是否合理

        Args:
            date: 日期对象

        Returns:
            bool: 日期是否合理
        """
        if not date:
            return False

        # 日期应该在2000年到当前之间
        now = datetime.now()
        start = datetime(2000, 1, 1)

        return start <= date <= now

    def validate_url(self, url: Optional[str]) -> bool:
        """
        验证URL是否有效

        Args:
            url: URL字符串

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

    def deduplicate(
        self,
        items: List[Any],
        key: Optional[str] = None
    ) -> List[Any]:
        """
        列表去重

        Args:
            items: 待去重的列表
            key: 如果是字典列表，指定用于去重的键

        Returns:
            List: 去重后的列表
        """
        if not items:
            return []

        if key is None:
            # 简单列表去重，保持顺序
            seen = set()
            result = []
            for item in items:
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            return result
        else:
            # 字典列表去重
            seen = set()
            result = []
            for item in items:
                value = item.get(key)
                if value not in seen:
                    seen.add(value)
                    result.append(item)
            return result

    def clean_article_data(self, raw_data: Dict) -> Dict:
        """
        清理文章数据，提取结构化信息

        Args:
            raw_data: 原始文章数据

        Returns:
            Dict: 清理后的数据，包含提取的客户、人员、主题等
        """
        # 清理标题
        title = self.clean_text(raw_data.get("title", ""))

        # 清理内容
        content = self.clean_text(raw_data.get("content", ""))

        # 合并标题和内容用于提取
        full_text = f"{title} {content}"

        # 提取结构化信息
        customers = self.extract_customer_names(full_text)
        participants = self.extract_participants(full_text)
        topics = self.extract_topics(full_text)

        # 去重
        customers = self.deduplicate(customers)
        participants = self.deduplicate(participants, key="name")
        topics = self.deduplicate(topics)

        return {
            "title": title,
            "content": content,
            "date": raw_data.get("date"),
            "url": raw_data.get("url"),
            "customers": customers,
            "participants": participants,
            "topics": topics
        }
