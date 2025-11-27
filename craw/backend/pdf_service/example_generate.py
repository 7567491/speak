"""
Example script to generate sample PDF reports and measure performance.
"""

import sys
import os
import time
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, '/home/speak/craw')

from backend.pdf_service import PDFGenerator


def create_sample_data():
    """Create rich sample data for PDF generation"""
    return {
        "customer_name": "华为技术有限公司",
        "generated_at": datetime.now(),
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 12, 31),
        "participants": [
            {"name": "张伟", "title": "高级副总裁", "activity": "AWS re:Invent 2024"},
            {"name": "李娜", "title": "云计算事业部总监", "activity": "Azure云峰会"},
            {"name": "王强", "title": "首席架构师", "activity": "Google Cloud Next"},
            {"name": "刘芳", "title": "技术总监", "activity": "AWS技术沙龙"},
            {"name": "陈军", "title": "产品经理", "activity": "阿里云栖大会"},
            {"name": "赵敏", "title": "安全专家", "activity": "腾讯云+未来峰会"},
            {"name": "孙杰", "title": "数据科学家", "activity": "AWS AI/ML Summit"},
            {"name": "周琳", "title": "DevOps工程师", "activity": "Azure DevOps Day"},
        ],
        "interests": [
            {"topic": "云原生技术", "weight": 9.2},
            {"topic": "AI与机器学习", "weight": 8.8},
            {"topic": "数据安全与合规", "weight": 8.5},
            {"topic": "边缘计算", "weight": 7.9},
            {"topic": "容器与Kubernetes", "weight": 7.6},
            {"topic": "DevOps实践", "weight": 7.3},
            {"topic": "混合云架构", "weight": 6.8},
            {"topic": "大数据分析", "weight": 6.5},
            {"topic": "物联网平台", "weight": 6.2},
            {"topic": "区块链应用", "weight": 5.8},
        ],
        "competitor_stats": {
            "AWS": {
                "count": 15,
                "activities": ["re:Invent 2024", "技术沙龙", "AI/ML Summit", "创新日"]
            },
            "Azure": {
                "count": 12,
                "activities": ["云峰会", "DevOps Day", "技术论坛"]
            },
            "Google Cloud": {
                "count": 8,
                "activities": ["Cloud Next", "开发者大会"]
            },
            "阿里云": {
                "count": 10,
                "activities": ["云栖大会", "技术沙龙", "开发者日"]
            },
            "腾讯云": {
                "count": 7,
                "activities": ["云+未来峰会", "技术开放日"]
            },
        },
        "activities": [
            {
                "title": "AWS re:Invent 2024 全球大会",
                "competitor": "AWS",
                "date": datetime(2024, 11, 15),
                "url": "https://reinvent.awsevents.com",
                "participants": ["张伟", "刘芳", "孙杰"],
            },
            {
                "title": "Azure 云计算峰会",
                "competitor": "Azure",
                "date": datetime(2024, 10, 20),
                "url": "https://azure.microsoft.com/events/",
                "participants": ["李娜", "周琳"],
            },
            {
                "title": "Google Cloud Next 2024",
                "competitor": "Google Cloud",
                "date": datetime(2024, 9, 10),
                "url": "https://cloud.withgoogle.com/next",
                "participants": ["王强"],
            },
            {
                "title": "AWS 技术沙龙 - AI专场",
                "competitor": "AWS",
                "date": datetime(2024, 8, 15),
                "url": "https://aws.amazon.com/cn/events/",
                "participants": ["刘芳", "孙杰"],
            },
            {
                "title": "阿里云栖大会 2024",
                "competitor": "阿里云",
                "date": datetime(2024, 7, 5),
                "url": "https://yunqi.aliyun.com",
                "participants": ["陈军"],
            },
            {
                "title": "腾讯云+未来峰会",
                "competitor": "腾讯云",
                "date": datetime(2024, 6, 20),
                "url": "https://cloud.tencent.com/developer/salon",
                "participants": ["赵敏"],
            },
            {
                "title": "AWS AI/ML Summit",
                "competitor": "AWS",
                "date": datetime(2024, 5, 8),
                "url": "https://aws.amazon.com/events/",
                "participants": ["孙杰"],
            },
            {
                "title": "Azure DevOps Day",
                "competitor": "Azure",
                "date": datetime(2024, 4, 12),
                "url": "https://azure.microsoft.com/events/",
                "participants": ["周琳"],
            },
            {
                "title": "AWS 创新日",
                "competitor": "AWS",
                "date": datetime(2024, 3, 18),
                "url": "https://aws.amazon.com/cn/events/",
                "participants": ["张伟", "王强"],
            },
            {
                "title": "Google Cloud 开发者大会",
                "competitor": "Google Cloud",
                "date": datetime(2024, 2, 25),
                "url": "https://cloud.google.com/events",
                "participants": ["王强"],
            },
        ],
    }


def main():
    """Generate sample PDF and measure performance"""
    print("=" * 60)
    print("PDF报告生成器 - 示例测试")
    print("=" * 60)

    # Create sample data
    print("\n1. 准备测试数据...")
    data = create_sample_data()
    print(f"   客户名称: {data['customer_name']}")
    print(f"   参与人员: {len(data['participants'])} 人")
    print(f"   兴趣主题: {len(data['interests'])} 个")
    print(f"   活动数量: {len(data['activities'])} 个")
    print(f"   友商数量: {len(data['competitor_stats'])} 家")

    # Initialize generator
    print("\n2. 初始化PDF生成器...")
    generator = PDFGenerator()

    # Generate PDF
    output_path = "/home/speak/craw/data/reports/sample_report.pdf"
    print(f"\n3. 生成PDF报告...")
    print(f"   输出路径: {output_path}")

    start_time = time.time()
    result_path = generator.generate_report(data, output_path)
    end_time = time.time()

    generation_time = end_time - start_time

    # Check file
    if os.path.exists(result_path):
        file_size = os.path.getsize(result_path)
        file_size_kb = file_size / 1024
        file_size_mb = file_size / (1024 * 1024)

        print("\n" + "=" * 60)
        print("生成成功!")
        print("=" * 60)
        print(f"\nPDF文件信息:")
        print(f"  路径: {result_path}")
        print(f"  大小: {file_size:,} bytes ({file_size_kb:.2f} KB / {file_size_mb:.2f} MB)")
        print(f"\n性能指标:")
        print(f"  生成时间: {generation_time:.2f} 秒")
        print(f"  平均速度: {file_size_kb/generation_time:.2f} KB/秒")

        # Verify PDF
        with open(result_path, 'rb') as f:
            header = f.read(4)
            if header == b'%PDF':
                print(f"\nPDF验证: ✓ 有效的PDF文件")
            else:
                print(f"\nPDF验证: ✗ 无效的PDF文件")

            # Count pages
            f.seek(0)
            content = f.read()
            page_count = content.count(b'/Type /Page')
            print(f"PDF页数: {page_count} 页")

            # Count images
            image_count = content.count(b'/Subtype /Image')
            print(f"嵌入图表: {image_count} 个")

        print("\n" + "=" * 60)
        print(f"可以使用PDF阅读器打开查看: {result_path}")
        print("=" * 60)

    else:
        print(f"\n错误: PDF生成失败!")


if __name__ == "__main__":
    main()
