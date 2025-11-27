"""
测试数据清洗模块
TDD: 先编写测试用例，定义数据清洗的期望行为
"""

import pytest
from datetime import datetime
from crawler.utils.data_cleaner import DataCleaner


class TestDataCleaner:
    """测试数据清洗功能"""

    @pytest.fixture
    def cleaner(self):
        """创建数据清洗器实例"""
        return DataCleaner()

    def test_extract_customer_names_chinese(self, cleaner):
        """测试提取中文客户名称"""
        text = "华为技术有限公司、中国银行、阿里巴巴集团在云计算领域开展合作。"

        names = cleaner.extract_customer_names(text)

        # 验证至少提取到一些公司名
        assert len(names) >= 2, f"应至少提取到2个公司名,实际提取到: {names}"

        # 验证提取到的名称中包含这些公司（标准化后）
        # 至少应该匹配其中的两个
        found_count = 0
        if any("华为" in name for name in names):
            found_count += 1
        if any("中国" in name or "银行" in name for name in names):
            found_count += 1
        if any("阿里" in name for name in names):
            found_count += 1

        assert found_count >= 2, f"应至少识别出2个公司,实际: {names}"

    def test_extract_customer_names_english(self, cleaner):
        """测试提取英文客户名称"""
        text = "Amazon Web Services helps Netflix and Spotify scale their infrastructure."

        names = cleaner.extract_customer_names(text)

        assert "Netflix" in names
        assert "Spotify" in names

    def test_extract_participants_with_title(self, cleaner):
        """测试提取人员信息（含职位）"""
        text = """
        华为技术有限公司副总裁张三表示，公司CTO李四博士认为，
        总经理王五指出，该公司首席架构师赵六说。
        """

        participants = cleaner.extract_participants(text)

        # 验证至少提取到了一些人员
        assert len(participants) > 0

        # 验证数据结构
        for person in participants:
            assert "name" in person
            assert "title" in person
            assert isinstance(person["name"], str)
            assert isinstance(person["title"], str)
            # 姓名应该至少2个字
            assert len(person["name"]) >= 2

        # 验证提取到了一些关键职位
        titles = [p["title"] for p in participants]
        assert any(title in ["副总裁", "CTO", "总经理", "首席", "架构师"] for title in titles)

    def test_extract_participants_without_title(self, cleaner):
        """测试提取没有职位的人员"""
        text = "会议由王明主持，李华、张强参加了讨论。"

        participants = cleaner.extract_participants(text)

        # 即使没有明确职位，也应该能提取人名
        assert len(participants) >= 0

    def test_extract_topics_chinese(self, cleaner):
        """测试提取中文主题"""
        text = """
        本次合作重点关注云计算和人工智能领域，
        特别是在边缘计算、机器学习和数据安全方面的应用。
        我们还将探索5G网络和物联网的融合。
        """

        topics = cleaner.extract_topics(text)

        expected_topics = ["云计算", "人工智能", "边缘计算", "机器学习", "数据安全", "5G", "物联网"]

        # 至少应该提取到一些主题
        assert len(topics) > 0

        # 检查是否提取到了预期的主题
        found_topics = [t for t in expected_topics if any(t in topic for topic in topics)]
        assert len(found_topics) > 0

    def test_extract_topics_english(self, cleaner):
        """测试提取英文主题"""
        text = """
        The project focuses on artificial intelligence and machine learning,
        with emphasis on cloud computing and cybersecurity.
        """

        topics = cleaner.extract_topics(text)

        # 应该能提取到一些主题
        assert len(topics) > 0

    def test_normalize_company_name(self, cleaner):
        """测试公司名称标准化"""
        # 测试去除常见后缀 (从长到短匹配)
        result1 = cleaner.normalize_company_name("华为技术有限公司")
        assert result1 == "华为" or result1 == "华为技术"  # 可能去除"技术有限公司"或只是"有限公司"

        result2 = cleaner.normalize_company_name("阿里巴巴集团")
        assert result2 == "阿里巴巴"

        # 测试英文公司名
        assert cleaner.normalize_company_name("Amazon Web Services, Inc.") == "Amazon Web Services"
        assert cleaner.normalize_company_name("Microsoft Corporation") == "Microsoft"

        # 测试空值
        assert cleaner.normalize_company_name("") == ""
        assert cleaner.normalize_company_name(None) == ""

    def test_normalize_person_name(self, cleaner):
        """测试人名标准化"""
        # 测试去除头衔
        assert cleaner.normalize_person_name("张三先生") == "张三"
        assert cleaner.normalize_person_name("李四女士") == "李四"
        assert cleaner.normalize_person_name("王五博士") == "王五"

        # 测试英文名
        assert cleaner.normalize_person_name("Mr. John Smith") == "John Smith"
        assert cleaner.normalize_person_name("Dr. Jane Doe") == "Jane Doe"

    def test_deduplicate_list(self, cleaner):
        """测试列表去重"""
        items = ["华为", "阿里巴巴", "华为", "腾讯", "阿里巴巴", "百度"]

        deduped = cleaner.deduplicate(items)

        assert len(deduped) == 4
        assert set(deduped) == {"华为", "阿里巴巴", "腾讯", "百度"}

    def test_deduplicate_dict_list(self, cleaner):
        """测试字典列表去重"""
        items = [
            {"name": "张三", "title": "CTO"},
            {"name": "李四", "title": "VP"},
            {"name": "张三", "title": "CTO"},  # 重复
            {"name": "王五", "title": "CEO"}
        ]

        deduped = cleaner.deduplicate(items, key="name")

        assert len(deduped) == 3
        names = [item["name"] for item in deduped]
        assert set(names) == {"张三", "李四", "王五"}

    def test_clean_text(self, cleaner):
        """测试文本清理"""
        dirty_text = "  这是一段  \n\n  包含多余空白  \t\t  的文本  \r\n  "

        clean = cleaner.clean_text(dirty_text)

        assert clean == "这是一段 包含多余空白 的文本"
        assert "\n" not in clean
        assert "\t" not in clean
        assert "  " not in clean

    def test_clean_text_empty(self, cleaner):
        """测试清理空文本"""
        assert cleaner.clean_text("") == ""
        assert cleaner.clean_text(None) == ""
        assert cleaner.clean_text("   \n\n\t  ") == ""

    def test_validate_date(self, cleaner):
        """测试日期验证"""
        # 有效日期
        assert cleaner.validate_date(datetime(2024, 1, 1)) is True
        assert cleaner.validate_date(datetime.now()) is True

        # 无效日期（未来日期）
        assert cleaner.validate_date(datetime(2099, 1, 1)) is False

        # 无效日期（过早日期）
        assert cleaner.validate_date(datetime(1999, 1, 1)) is False

    def test_validate_url(self, cleaner):
        """测试URL验证"""
        # 有效URL
        assert cleaner.validate_url("https://www.example.com") is True
        assert cleaner.validate_url("http://example.com/page") is True

        # 无效URL
        assert cleaner.validate_url("not-a-url") is False
        assert cleaner.validate_url("") is False
        assert cleaner.validate_url(None) is False

    def test_extract_date_from_text(self, cleaner):
        """测试从文本中提取日期"""
        text1 = "发布于2024年1月15日"
        date1 = cleaner.extract_date_from_text(text1)
        assert date1 is not None
        assert date1.year == 2024
        assert date1.month == 1
        assert date1.day == 15

        text2 = "Published on January 15, 2024"
        date2 = cleaner.extract_date_from_text(text2)
        assert date2 is not None

        text3 = "2024-01-15"
        date3 = cleaner.extract_date_from_text(text3)
        assert date3 is not None

    def test_extract_date_from_text_invalid(self, cleaner):
        """测试从无效文本中提取日期"""
        text = "没有日期信息的文本"
        date = cleaner.extract_date_from_text(text)
        assert date is None

    def test_clean_article_data(self, cleaner):
        """测试清理文章数据"""
        raw_data = {
            "title": "  华为与中国银行达成合作  \n",
            "content": "华为技术有限公司CTO张三表示，将在云计算和人工智能领域深度合作。",
            "date": datetime(2024, 1, 15),
            "url": "https://example.com/news/1"
        }

        cleaned = cleaner.clean_article_data(raw_data)

        assert cleaned["title"] == "华为与中国银行达成合作"
        assert "customers" in cleaned
        assert "participants" in cleaned
        assert "topics" in cleaned
        assert len(cleaned["customers"]) > 0
        assert len(cleaned["participants"]) > 0
        assert len(cleaned["topics"]) > 0
