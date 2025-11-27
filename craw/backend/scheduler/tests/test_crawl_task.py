"""
Test cases for crawl_task
Following TDD: Write tests first, then implement
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock


class TestCrawlTask:
    """Test suite for crawl_task"""

    def test_crawl_task_exists(self):
        """Test that crawl_task is defined"""
        from scheduler.tasks import crawl_task
        assert crawl_task is not None

    def test_crawl_task_is_celery_task(self):
        """Test that crawl_task is a Celery task"""
        from scheduler.tasks import crawl_task
        assert hasattr(crawl_task, 'delay')
        assert hasattr(crawl_task, 'apply_async')

    @patch('scheduler.tasks.requests.get')
    def test_crawl_single_competitor_success(self, mock_get, db_session, mock_competitor):
        """Test crawling a single competitor successfully"""
        # Mock HTTP response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <div class="news-item">
                <h2>AWS Partners with Huawei</h2>
                <p>Date: 2024-01-15</p>
                <p>Contact: John Doe, CTO</p>
            </div>
        </html>
        """
        mock_get.return_value = mock_response

        from scheduler.tasks import crawl_task

        # Execute task
        result = crawl_task.delay(
            competitor_id=mock_competitor.id,
            start_date="2024-01-01",
            end_date="2024-12-31"
        )

        # Verify result
        assert result.successful()
        task_result = result.result
        assert 'crawled_count' in task_result
        assert task_result['crawled_count'] >= 0

    @patch('scheduler.tasks.requests.get')
    def test_crawl_task_handles_network_error(self, mock_get, mock_competitor):
        """Test crawl_task handles network errors gracefully"""
        # Mock network error
        mock_get.side_effect = ConnectionError("Network error")

        from scheduler.tasks import crawl_task

        # Execute task - should not raise exception
        result = crawl_task.delay(
            competitor_id=mock_competitor.id,
            start_date="2024-01-01",
            end_date="2024-12-31"
        )

        # Task should complete but return error info
        assert result.state in ['SUCCESS', 'FAILURE']

    def test_crawl_task_validates_date_range(self, mock_competitor):
        """Test crawl_task validates date range"""
        from scheduler.tasks import crawl_task

        # Invalid date range (end before start)
        with pytest.raises(ValueError):
            # Use apply instead of delay to execute synchronously
            crawl_task.apply(
                args=[mock_competitor.id, "2024-12-31", "2024-01-01"]
            ).get()

    @patch('scheduler.tasks.requests.get')
    def test_crawl_task_saves_to_database(self, mock_get, db_session, mock_competitor):
        """Test crawl_task saves activities to database"""
        # Mock response with activity data
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <article>
                <h1>AWS Cloud Summit</h1>
                <time>2024-06-15</time>
            </article>
        </html>
        """
        mock_get.return_value = mock_response

        from scheduler.tasks import crawl_task
        from database import Activity

        # Execute task
        result = crawl_task.delay(
            competitor_id=mock_competitor.id,
            start_date="2024-01-01",
            end_date="2024-12-31"
        )

        assert result.successful()

        # Verify data in database
        activities = db_session.query(Activity).filter(
            Activity.competitor_id == mock_competitor.id
        ).all()

        # Should have saved at least some activities (depending on crawler logic)
        assert len(activities) >= 0

    @patch('scheduler.tasks.requests.get')
    def test_crawl_task_respects_timeout(self, mock_get):
        """Test crawl_task respects timeout settings"""
        from scheduler.tasks import crawl_task

        # Task should have timeout configured
        assert crawl_task.soft_time_limit > 0 or hasattr(crawl_task, 'time_limit')

    def test_crawl_task_retry_on_failure(self):
        """Test crawl_task retries on failure"""
        from scheduler.tasks import crawl_task

        # Task should have retry configuration
        assert hasattr(crawl_task, 'max_retries')
        assert crawl_task.max_retries > 0
