"""
Task Manager for tracking and managing Celery tasks
"""
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import redis
import json

# Add backend directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from scheduler.celery_app import app
from database import SessionLocal, AnalysisTask


class TaskManager:
    """Manager for tracking task status and queue management"""

    def __init__(self):
        self.redis_client = redis.Redis(
            host='localhost',
            port=6379,
            db=0,
            decode_responses=True
        )

    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        Get status of a Celery task

        Args:
            task_id: Celery task ID

        Returns:
            Dict with task status information
        """
        from celery.result import AsyncResult

        result = AsyncResult(task_id, app=app)

        status_info = {
            'task_id': task_id,
            'state': result.state,
            'successful': result.successful() if result.ready() else False,
            'ready': result.ready(),
        }

        if result.ready():
            if result.successful():
                status_info['result'] = result.result
            else:
                status_info['error'] = str(result.info)

        # Get additional info from Redis
        task_info = self.redis_client.get(f'task_info:{task_id}')
        if task_info:
            status_info['info'] = json.loads(task_info)

        return status_info

    def get_analysis_task_status(self, analysis_id: int) -> Dict[str, Any]:
        """
        Get status of an analysis task from database

        Args:
            analysis_id: Analysis task ID

        Returns:
            Dict with analysis task status
        """
        db = SessionLocal()
        try:
            analysis = db.query(AnalysisTask).filter(AnalysisTask.id == analysis_id).first()

            if not analysis:
                return {
                    'error': f'Analysis task {analysis_id} not found',
                    'status': 'not_found'
                }

            return {
                'id': analysis.id,
                'customer_name': analysis.customer_name,
                'competitor_names': analysis.competitor_names,
                'status': analysis.status,
                'report_path': analysis.report_path,
                'error_message': analysis.error_message,
                'created_at': analysis.created_at.isoformat() if analysis.created_at else None,
                'completed_at': analysis.completed_at.isoformat() if analysis.completed_at else None,
            }

        finally:
            db.close()

    def cancel_task(self, task_id: str) -> Dict[str, Any]:
        """
        Cancel a running Celery task

        Args:
            task_id: Celery task ID

        Returns:
            Dict with cancellation status
        """
        from celery.result import AsyncResult

        result = AsyncResult(task_id, app=app)
        result.revoke(terminate=True)

        return {
            'task_id': task_id,
            'cancelled': True,
            'message': 'Task cancellation requested'
        }

    def retry_task(self, task_id: str) -> Dict[str, Any]:
        """
        Retry a failed task

        Args:
            task_id: Celery task ID

        Returns:
            Dict with retry status
        """
        from celery.result import AsyncResult

        result = AsyncResult(task_id, app=app)

        if not result.failed():
            return {
                'error': 'Task has not failed, cannot retry',
                'task_id': task_id
            }

        # Get task info to retry with same arguments
        task_info = self.redis_client.get(f'task_info:{task_id}')
        if not task_info:
            return {
                'error': 'Task info not found',
                'task_id': task_id
            }

        info = json.loads(task_info)
        task_name = info.get('task_name')
        args = info.get('args', [])
        kwargs = info.get('kwargs', {})

        # Submit new task
        task = app.tasks.get(task_name)
        if task:
            new_result = task.apply_async(args=args, kwargs=kwargs)
            return {
                'task_id': task_id,
                'new_task_id': new_result.id,
                'retried': True
            }

        return {
            'error': f'Task {task_name} not found',
            'task_id': task_id
        }

    def get_queue_stats(self) -> Dict[str, Any]:
        """
        Get statistics about task queues

        Returns:
            Dict with queue statistics
        """
        from celery import current_app

        inspect = current_app.control.inspect()

        stats = {
            'active_tasks': inspect.active(),
            'scheduled_tasks': inspect.scheduled(),
            'reserved_tasks': inspect.reserved(),
            'stats': inspect.stats(),
        }

        return stats

    def purge_queue(self, queue_name: str = 'default') -> int:
        """
        Purge all tasks from a queue

        Args:
            queue_name: Name of queue to purge

        Returns:
            Number of tasks purged
        """
        from celery import current_app

        purged = current_app.control.purge()
        return purged

    def store_task_info(self, task_id: str, task_name: str, args: list, kwargs: dict, ttl: int = 86400):
        """
        Store task information in Redis for tracking

        Args:
            task_id: Celery task ID
            task_name: Task name
            args: Task arguments
            kwargs: Task keyword arguments
            ttl: Time to live in seconds (default 24 hours)
        """
        task_info = {
            'task_id': task_id,
            'task_name': task_name,
            'args': args,
            'kwargs': kwargs,
            'created_at': datetime.utcnow().isoformat()
        }

        self.redis_client.setex(
            f'task_info:{task_id}',
            ttl,
            json.dumps(task_info)
        )

    def get_active_tasks_count(self) -> int:
        """
        Get count of active tasks across all workers

        Returns:
            Number of active tasks
        """
        from celery import current_app

        inspect = current_app.control.inspect()
        active = inspect.active()

        if not active:
            return 0

        total = sum(len(tasks) for tasks in active.values())
        return total

    def get_failed_tasks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get list of failed tasks from database

        Args:
            limit: Maximum number of tasks to return

        Returns:
            List of failed task information
        """
        db = SessionLocal()
        try:
            failed_tasks = db.query(AnalysisTask).filter(
                AnalysisTask.status == 'failed'
            ).order_by(
                AnalysisTask.created_at.desc()
            ).limit(limit).all()

            return [
                {
                    'id': task.id,
                    'customer_name': task.customer_name,
                    'error_message': task.error_message,
                    'created_at': task.created_at.isoformat() if task.created_at else None,
                }
                for task in failed_tasks
            ]

        finally:
            db.close()


# Global instance
task_manager = TaskManager()
