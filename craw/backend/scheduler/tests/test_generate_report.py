"""
Test cases for generate_report_task
Following TDD: Write tests first, then implement
"""
import pytest
from datetime import datetime
from pathlib import Path


class TestGenerateReportTask:
    """Test suite for generate_report_task"""

    def test_generate_report_task_exists(self):
        """Test that generate_report_task is defined"""
        from scheduler.tasks import generate_report_task
        assert generate_report_task is not None

    def test_generate_report_task_is_celery_task(self):
        """Test that generate_report_task is a Celery task"""
        from scheduler.tasks import generate_report_task
        assert hasattr(generate_report_task, 'delay')
        assert hasattr(generate_report_task, 'apply_async')

    def test_generate_report_creates_pdf(self, db_session, mock_customer):
        """Test that generate_report_task creates a PDF file"""
        from scheduler.tasks import generate_report_task
        from database import AnalysisTask

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["AWS", "Azure"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='processing'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Generate report
        result = generate_report_task.delay(analysis.id)
        assert result.successful()

        task_result = result.result
        assert 'report_path' in task_result
        assert task_result['status'] == 'success'

        # Verify PDF file exists
        report_path = Path(task_result['report_path'])
        assert report_path.exists()
        assert report_path.suffix == '.pdf'

        # Cleanup
        report_path.unlink()

    def test_generate_report_updates_task_status(self, db_session, mock_customer):
        """Test that generate_report_task updates analysis task status"""
        from scheduler.tasks import generate_report_task
        from database import AnalysisTask

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='processing'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Generate report
        result = generate_report_task.delay(analysis.id)
        assert result.successful()

        # Verify task status updated
        db_session.refresh(analysis)
        assert analysis.status == 'completed'
        assert analysis.report_path is not None
        assert analysis.completed_at is not None

        # Cleanup
        if analysis.report_path:
            Path(analysis.report_path).unlink(missing_ok=True)

    def test_generate_report_with_participants(self, db_session, mock_customer, mock_competitor):
        """Test report generation with participant data"""
        from scheduler.tasks import generate_report_task
        from database import AnalysisTask, Activity, Participant

        # Create activity with participants
        activity = Activity(
            competitor_id=mock_competitor.id,
            customer_id=mock_customer.id,
            title="AWS Summit 2024",
            content="Test content",
            url="https://aws.amazon.com/summit",
            date=datetime(2024, 6, 1)
        )
        db_session.add(activity)
        db_session.commit()
        db_session.refresh(activity)

        # Add participants
        participant = Participant(
            activity_id=activity.id,
            name="John Doe",
            title="CTO"
        )
        db_session.add(participant)
        db_session.commit()

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["Test AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='processing'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Generate report
        result = generate_report_task.delay(analysis.id)
        assert result.successful()

        # Verify report path
        task_result = result.result
        assert task_result['status'] == 'success'
        report_path = Path(task_result['report_path'])
        assert report_path.exists()

        # Cleanup
        report_path.unlink()

    def test_generate_report_with_interests(self, db_session, mock_customer):
        """Test report generation with interest data"""
        from scheduler.tasks import generate_report_task
        from database import AnalysisTask, Interest

        # Create interests
        interests_data = [
            {"topic": "Cloud Computing", "weight": 5.0},
            {"topic": "AI/ML", "weight": 4.5},
            {"topic": "Security", "weight": 4.0},
        ]

        for interest_data in interests_data:
            interest = Interest(
                customer_id=mock_customer.id,
                **interest_data
            )
            db_session.add(interest)

        db_session.commit()

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='processing'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        # Generate report
        result = generate_report_task.delay(analysis.id)
        assert result.successful()

        # Verify report
        task_result = result.result
        assert task_result['status'] == 'success'
        report_path = Path(task_result['report_path'])
        assert report_path.exists()
        assert report_path.stat().st_size > 0  # File has content

        # Cleanup
        report_path.unlink()

    def test_generate_report_handles_missing_task(self):
        """Test generate_report_task handles missing analysis task"""
        from scheduler.tasks import generate_report_task

        # Try to generate report for non-existent task
        result = generate_report_task.delay(99999)

        # Should return error
        task_result = result.result
        assert task_result['status'] == 'error'
        assert 'error' in task_result

    def test_generate_report_respects_timeout(self):
        """Test generate_report_task respects timeout settings"""
        from scheduler.tasks import generate_report_task

        # Task should have timeout configured
        assert generate_report_task.soft_time_limit > 0 or hasattr(generate_report_task, 'time_limit')
