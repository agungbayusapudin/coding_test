import logging
from typing import List
from datetime import datetime

from core.models import Task
from core.executor import TaskExecutor
from managers.quota import UserQuotaManager

logger = logging.getLogger(__name__)


class Scheduler:
    def __init__(self, tasks: List[Task], quota_manager: UserQuotaManager):
        self.tasks = tasks
        self.quota_manager = quota_manager

    def run(self) -> None:
        current_time = self._get_current_time()
        for task in self.tasks:
            if self._is_task_scheduled_now(task, current_time):
                self._process_task(task)

    def _get_current_time(self) -> str:
        return datetime.now().strftime('%H:%M')

    def _is_task_scheduled_now(self, task: Task, current_time: str) -> bool:
        return task.time == current_time

    def _process_task(self, task: Task) -> None:
        if not self._validate_quota(task):
            return
        TaskExecutor.execute(task)
        self._record_completion(task)

    def _validate_quota(self, task: Task) -> bool:
        if not self.quota_manager.can_execute(task.user):
            executed, quota = self.quota_manager.get_usage(task.user)
            logger.error(f"{task.user} quota exceeded ({executed}/{quota})")
            return False
        return True

    def _record_completion(self, task: Task) -> None:
        self.quota_manager.record_execution(task.user)
        logger.info(f"Task completed for {task.user}")
