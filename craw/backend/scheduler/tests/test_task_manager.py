"""
Test cases for TaskManager
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, patch


class TestTaskManager:
    """Test suite for TaskManager"""

    def test_task_manager_initialization(self):
        """Test TaskManager can be initialized"""
        from scheduler.task_manager import TaskManager

        manager = TaskManager()
        assert manager is not None
        assert manager.redis_client is not None

    @patch('celery.result.AsyncResult')
    def test_get_task_status(self, mock_async_result):
        """Test getting task status"""
        from scheduler.task_manager import TaskManager

        # Mock task result
        mock_result = Mock()
        mock_result.state = 'SUCCESS'
        mock_result.ready.return_value = True
        mock_result.successful.return_value = True
        mock_result.result = {'status': 'completed'}
        mock_async_result.return_value = mock_result

        manager = TaskManager()
        status = manager.get_task_status('test-task-id')

        assert status['task_id'] == 'test-task-id'
        assert status['state'] == 'SUCCESS'
        assert status['successful'] is True
        assert status['ready'] is True

    def test_get_analysis_task_status(self, db_session, mock_customer):
        """Test getting analysis task status from database"""
        from scheduler.task_manager import TaskManager
        from database import AnalysisTask

        # Create analysis task
        analysis = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='completed'
        )
        db_session.add(analysis)
        db_session.commit()
        db_session.refresh(analysis)

        manager = TaskManager()
        status = manager.get_analysis_task_status(analysis.id)

        assert status['id'] == analysis.id
        assert status['customer_name'] == mock_customer.name
        assert status['status'] == 'completed'

    def test_get_analysis_task_status_not_found(self, db_session):
        """Test getting status for non-existent task"""
        from scheduler.task_manager import TaskManager

        manager = TaskManager()
        status = manager.get_analysis_task_status(99999)

        assert status['status'] == 'not_found'
        assert 'error' in status

    @patch('celery.result.AsyncResult')
    def test_cancel_task(self, mock_async_result):
        """Test cancelling a task"""
        from scheduler.task_manager import TaskManager

        mock_result = Mock()
        mock_async_result.return_value = mock_result

        manager = TaskManager()
        result = manager.cancel_task('test-task-id')

        assert result['cancelled'] is True
        assert result['task_id'] == 'test-task-id'
        mock_result.revoke.assert_called_once_with(terminate=True)

    def test_store_task_info(self):
        """Test storing task information in Redis"""
        from scheduler.task_manager import TaskManager

        manager = TaskManager()
        manager.store_task_info(
            task_id='test-123',
            task_name='test_task',
            args=[1, 2, 3],
            kwargs={'key': 'value'},
            ttl=3600
        )

        # Verify stored in Redis
        info = manager.redis_client.get('task_info:test-123')
        assert info is not None

        # Cleanup
        manager.redis_client.delete('task_info:test-123')

    def test_get_failed_tasks(self, db_session, mock_customer):
        """Test getting failed tasks from database"""
        from scheduler.task_manager import TaskManager
        from database import AnalysisTask

        # Create failed task
        failed_task = AnalysisTask(
            customer_name=mock_customer.name,
            competitor_names='["AWS"]',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            status='failed',
            error_message='Test error'
        )
        db_session.add(failed_task)
        db_session.commit()

        manager = TaskManager()
        failed = manager.get_failed_tasks(limit=10)

        assert len(failed) > 0
        assert any(task['customer_name'] == mock_customer.name for task in failed)

    @patch('celery.current_app.control')
    def test_get_active_tasks_count(self, mock_control):
        """Test getting active tasks count"""
        from scheduler.task_manager import TaskManager

        # Mock inspect
        mock_inspect = Mock()
        mock_inspect.active.return_value = {
            'worker1': [{'id': '1'}, {'id': '2'}],
            'worker2': [{'id': '3'}]
        }
        mock_control.inspect.return_value = mock_inspect

        manager = TaskManager()
        count = manager.get_active_tasks_count()

        assert count == 3

    @patch('celery.current_app.control')
    def test_get_queue_stats(self, mock_control):
        """Test getting queue statistics"""
        from scheduler.task_manager import TaskManager

        # Mock inspect
        mock_inspect = Mock()
        mock_inspect.active.return_value = {}
        mock_inspect.scheduled.return_value = {}
        mock_inspect.reserved.return_value = {}
        mock_inspect.stats.return_value = {}
        mock_control.inspect.return_value = mock_inspect

        manager = TaskManager()
        stats = manager.get_queue_stats()

        assert 'active_tasks' in stats
        assert 'scheduled_tasks' in stats
        assert 'reserved_tasks' in stats
        assert 'stats' in stats


class TestTaskManagerGlobalInstance:
    """Test global task_manager instance"""

    def test_global_task_manager_exists(self):
        """Test that global task_manager instance exists"""
        from scheduler.task_manager import task_manager

        assert task_manager is not None
        assert hasattr(task_manager, 'get_task_status')
        assert hasattr(task_manager, 'get_analysis_task_status')
