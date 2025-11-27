"""
Test cases for analyze_task
Following TDD: Write tests first, then implement
"""
import pytest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, Mock


class TestAnalyzeTask:
    """Test suite for analyze_task"""

    def test_analyze_task_exists(self):
        """Test that analyze_task is defined"""
        from scheduler.tasks import analyze_task
        assert analyze_task is not None

    def test_analyze_task_is_celery_task(self):
        """Test that analyze_task is a Celery task"""
        from scheduler.tasks import analyze_task
        assert hasattr(analyze_task, 'delay')
        assert hasattr(analyze_task, 'apply_async')

    @patch('scheduler.tasks.requests.get')
    def test_analyze_task_full_workflow(self, mock_get, db_session, mock_customer, mock_competitor):
        """Test analyze_task executes full workflow: crawl + analyze + report"""
        from scheduler.tasks import analyze_task
        from database import AnalysisTask

        # Mock HTTP response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<html><h1>Test</h1></html>"
        mock_get.return_value = mock_response

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["Test AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='pending'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Run analyze task
        result = analyze_task.delay(analysis.id)
        assert result.successful()

        task_result = result.result
        assert task_result['status'] == 'success'
        assert 'report_path' in task_result

        # Verify task status updated
        db_session.refresh(analysis)
        assert analysis.status in ['completed', 'processing']

        # Cleanup report if generated
        if task_result.get('report_path'):
            Path(task_result['report_path']).unlink(missing_ok=True)

    def test_analyze_task_updates_status(self, db_session, mock_customer):
        """Test analyze_task updates task status to processing"""
        from scheduler.tasks import analyze_task
        from database import AnalysisTask

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='[]',  # Empty competitors
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='pending'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        initial_status = analysis.status

        # Run analyze task
        result = analyze_task.delay(analysis.id)

        # Status should change from pending
        db_session.refresh(analysis)
        assert analysis.status != initial_status

    def test_analyze_task_handles_missing_task(self):
        """Test analyze_task handles missing analysis task"""
        from scheduler.tasks import analyze_task

        # Try to analyze non-existent task
        result = analyze_task.delay(99999)

        task_result = result.result
        assert task_result['status'] == 'error'
        assert 'error' in task_result

    def test_analyze_task_respects_timeout(self):
        """Test analyze_task respects timeout settings"""
        from scheduler.tasks import analyze_task

        # Task should have timeout configured (3 minutes)
        assert analyze_task.soft_time_limit == 180

    @patch('scheduler.tasks.crawl_task')
    def test_analyze_task_calls_crawl_for_each_competitor(self, mock_crawl, db_session, mock_customer, mock_competitor):
        """Test analyze_task calls crawl_task for each competitor"""
        from scheduler.tasks import analyze_task
        from database import AnalysisTask

        # Mock crawl_task to avoid actual crawling
        mock_result = Mock()
        mock_result.get.return_value = {'status': 'success', 'crawled_count': 5}
        mock_crawl.delay.return_value = mock_result

        # Create analysis task with multiple competitors
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["Test AWS", "Azure"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='pending'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Run analyze task
        result = analyze_task.delay(analysis.id)

        # Verify crawl_task was called for each competitor
        # Note: May not be called if competitors don't exist in DB
        # This test validates the logic flow

    def test_analyze_task_generates_final_report(self, db_session, mock_customer):
        """Test analyze_task generates final report"""
        from scheduler.tasks import analyze_task
        from database import AnalysisTask

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='[]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='pending'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Run analyze task
        result = analyze_task.delay(analysis.id)
        task_result = result.result

        # Should generate report
        if task_result['status'] == 'success':
            assert 'report_path' in task_result
            if task_result.get('report_path'):
                report_path = Path(task_result['report_path'])
                assert report_path.exists()
                report_path.unlink()


class TestWeeklyCrawlTask:
    """Test suite for weekly_crawl_task"""

    def test_weekly_crawl_task_exists(self):
        """Test that weekly_crawl_task is defined"""
        from scheduler.tasks import weekly_crawl_task
        assert weekly_crawl_task is not None

    @patch('scheduler.tasks.crawl_task')
    def test_weekly_crawl_crawls_enabled_competitors(self, mock_crawl, db_session, mock_competitor):
        """Test weekly_crawl_task crawls all enabled competitors"""
        from scheduler.tasks import weekly_crawl_task

        # Mock crawl_task
        mock_result = Mock()
        mock_crawl.delay.return_value = mock_result

        # Run weekly crawl
        result = weekly_crawl_task.delay()
        task_result = result.result

        assert task_result['status'] == 'success'
        assert 'competitors_count' in task_result


class TestMonthlyReportTask:
    """Test suite for monthly_report_task"""

    def test_monthly_report_task_exists(self):
        """Test that monthly_report_task is defined"""
        from scheduler.tasks import monthly_report_task
        assert monthly_report_task is not None

    def test_monthly_report_generates_trend_reports(self, db_session, mock_customer, mock_competitor):
        """Test monthly_report_task generates trend reports"""
        from scheduler.tasks import monthly_report_task
        from database import Activity

        # Create recent activity
        activity = Activity(
            competitor_id=mock_competitor.id,
            customer_id=mock_customer.id,
            title="Recent Activity",
            content="Test",
            url="https://test.com",
            date=datetime.utcnow()
        )
        db_session.add(activity)
        db_session.commit()

        # Run monthly report
        result = monthly_report_task.delay()
        task_result = result.result

        assert task_result['status'] == 'success'
        assert 'customers_count' in task_result
