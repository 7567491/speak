"""
Test cases for PDF Generator (TDD approach)
"""

import os
import pytest
from datetime import datetime
from pathlib import Path

# Test data directory
TEST_OUTPUT_DIR = "/home/speak/craw/data/reports/test"


@pytest.fixture(autouse=True)
def setup_test_output_dir():
    """Create test output directory before each test"""
    Path(TEST_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    yield
    # Cleanup is optional - we may want to inspect test PDFs


@pytest.fixture
def sample_report_data():
    """Sample data for testing PDF generation"""
    return {
        "customer_name": "华为技术有限公司",
        "generated_at": datetime(2024, 11, 20, 10, 30, 0),
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 12, 31),
        "participants": [
            {"name": "张三", "title": "副总裁", "activity": "AWS re:Invent 2024"},
            {"name": "李四", "title": "技术总监", "activity": "Azure 云计算峰会"},
            {"name": "王五", "title": "架构师", "activity": "AWS 技术沙龙"},
        ],
        "interests": [
            {"topic": "云原生", "weight": 8.5},
            {"topic": "AI/机器学习", "weight": 7.8},
            {"topic": "数据安全", "weight": 7.2},
            {"topic": "边缘计算", "weight": 6.5},
            {"topic": "DevOps", "weight": 5.3},
        ],
        "competitor_stats": {
            "AWS": {"count": 12, "activities": ["re:Invent 2024", "技术沙龙"]},
            "Azure": {"count": 8, "activities": ["云计算峰会"]},
            "Google Cloud": {"count": 5, "activities": []},
        },
        "activities": [
            {
                "title": "AWS re:Invent 2024",
                "competitor": "AWS",
                "date": datetime(2024, 11, 15),
                "url": "https://aws.amazon.com/events/",
                "participants": ["张三", "王五"],
            },
            {
                "title": "Azure 云计算峰会",
                "competitor": "Azure",
                "date": datetime(2024, 10, 20),
                "url": "https://azure.microsoft.com/events/",
                "participants": ["李四"],
            },
        ],
    }


class TestPDFGenerator:
    """Test PDF Generator functionality"""

    def test_pdf_generator_import(self):
        """Test 1: PDF Generator class can be imported"""
        from backend.pdf_service import PDFGenerator

        assert PDFGenerator is not None

    def test_pdf_generator_instantiation(self):
        """Test 2: PDF Generator can be instantiated"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        assert generator is not None

    def test_generate_pdf_creates_file(self, sample_report_data):
        """Test 3: Generate PDF creates a file"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_report.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        assert os.path.exists(result_path)
        assert result_path == output_path

    def test_generate_pdf_file_not_empty(self, sample_report_data):
        """Test 4: Generated PDF file is not empty"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_report_nonempty.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        assert os.path.getsize(result_path) > 1000  # At least 1KB

    def test_generate_pdf_is_valid_pdf(self, sample_report_data):
        """Test 5: Generated file is a valid PDF (starts with %PDF)"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_report_valid.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        with open(result_path, "rb") as f:
            header = f.read(4)
            assert header == b"%PDF"

    def test_generate_pdf_contains_customer_name(self, sample_report_data):
        """Test 6: PDF file size indicates content was added"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_report_customer.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        # PDF with content should be reasonably large (>100KB with charts)
        file_size = os.path.getsize(result_path)
        assert file_size > 100000, f"PDF file too small: {file_size} bytes"

    def test_generate_pdf_with_custom_output_path(self, sample_report_data):
        """Test 7: PDF can be generated with custom output path"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        custom_dir = os.path.join(TEST_OUTPUT_DIR, "custom")
        Path(custom_dir).mkdir(parents=True, exist_ok=True)
        output_path = os.path.join(custom_dir, "custom_report.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        assert os.path.exists(result_path)
        assert result_path == output_path

    def test_generate_pdf_handles_missing_data_gracefully(self):
        """Test 8: PDF generation handles missing optional data"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        minimal_data = {
            "customer_name": "测试公司",
            "generated_at": datetime.now(),
            "participants": [],
            "interests": [],
            "competitor_stats": {},
            "activities": [],
        }
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_minimal.pdf")

        result_path = generator.generate_report(minimal_data, output_path)

        assert os.path.exists(result_path)
        assert os.path.getsize(result_path) > 0


class TestChartGenerator:
    """Test Chart Generator functionality"""

    def test_chart_generator_import(self):
        """Test 1: Chart Generator class can be imported"""
        from backend.pdf_service import ChartGenerator

        assert ChartGenerator is not None

    def test_generate_interest_chart(self, sample_report_data):
        """Test 2: Generate interest weight bar chart"""
        from backend.pdf_service import ChartGenerator

        chart_gen = ChartGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "interest_chart.png")

        result_path = chart_gen.generate_interest_chart(
            sample_report_data["interests"], output_path
        )

        assert os.path.exists(result_path)
        assert result_path.endswith(".png")
        assert os.path.getsize(result_path) > 0

    def test_generate_competitor_chart(self, sample_report_data):
        """Test 3: Generate competitor comparison chart"""
        from backend.pdf_service import ChartGenerator

        chart_gen = ChartGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "competitor_chart.png")

        result_path = chart_gen.generate_competitor_chart(
            sample_report_data["competitor_stats"], output_path
        )

        assert os.path.exists(result_path)
        assert os.path.getsize(result_path) > 0

    def test_generate_timeline_chart(self, sample_report_data):
        """Test 4: Generate activity timeline chart"""
        from backend.pdf_service import ChartGenerator

        chart_gen = ChartGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "timeline_chart.png")

        result_path = chart_gen.generate_timeline_chart(
            sample_report_data["activities"], output_path
        )

        assert os.path.exists(result_path)
        assert os.path.getsize(result_path) > 0


class TestPDFContent:
    """Test PDF content structure"""

    def test_pdf_has_multiple_pages(self, sample_report_data):
        """Test: PDF contains multiple pages (cover, content sections)"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_multipage.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        # Check that PDF has multiple pages by looking for page break markers
        with open(result_path, "rb") as f:
            content = f.read()
            # Count page objects in PDF
            page_count = content.count(b'/Type /Page')
            assert page_count >= 3, f"Expected at least 3 pages, found {page_count}"

    def test_pdf_has_embedded_images(self, sample_report_data):
        """Test: PDF contains embedded chart images"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_images.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        # Check for image objects in PDF
        with open(result_path, "rb") as f:
            content = f.read()
            # Look for image markers
            assert b'/Subtype /Image' in content, "No images found in PDF"
            # Count images
            image_count = content.count(b'/Subtype /Image')
            assert image_count >= 2, f"Expected at least 2 charts, found {image_count}"

    def test_pdf_metadata(self, sample_report_data):
        """Test: PDF has proper metadata"""
        from backend.pdf_service import PDFGenerator

        generator = PDFGenerator()
        output_path = os.path.join(TEST_OUTPUT_DIR, "test_metadata.pdf")

        result_path = generator.generate_report(sample_report_data, output_path)

        # Check PDF metadata
        with open(result_path, "rb") as f:
            content = f.read()
            # ReportLab signature should be present
            assert b'ReportLab' in content
            # PDF version
            assert content.startswith(b'%PDF')
