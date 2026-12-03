import logging
from dataclasses import dataclass
from typing import Dict, List
from datetime import datetime
from abc import ABC, abstractmethod

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class Task:
    user: str
    time: str
    action: str
    target: str


class ActionStrategy(ABC):
    @abstractmethod
    def execute(self, target: str) -> None:
        pass


class SyncAction(ActionStrategy):
    def execute(self, target: str) -> None:
        logger.info(f"Syncing {target}")


class BackupAction(ActionStrategy):
    def execute(self, target: str) -> None:
        logger.info(f"Backing up {target}")


class DeleteAction(ActionStrategy):
    def execute(self, target: str) -> None:
        logger.info(f"Deleting {target}")


class TaskExecutor:
    _strategies = {
        'sync': SyncAction(),
        'backup': BackupAction(),
        'delete': DeleteAction(),
    }

    @classmethod
    def execute(cls, task: Task) -> None:
        strategy = cls._strategies.get(task.action)
        if strategy:
            strategy.execute(task.target)
        else:
            logger.warning(f"Unknown action: {task.action}")


class UserQuotaManager:
    def __init__(self, quota_config: Dict[str, int]):
        self.quotas = {user: {'quota': quota, 'executed': 0}
                       for user, quota in quota_config.items()}

    def can_execute(self, user: str) -> bool:
        if user not in self.quotas:
            logger.warning(f"Unknown user: {user}")
            return False
        return self.quotas[user]['executed'] < self.quotas[user]['quota']

    def record_execution(self, user: str) -> None:
        self.quotas[user]['executed'] += 1

    def get_usage(self, user: str) -> tuple:
        quota_info = self.quotas.get(user, {})
        return quota_info.get('executed', 0), quota_info.get('quota', 0)


class Scheduler:
    def __init__(self, tasks: List[Task], quota_manager: UserQuotaManager):
        self.tasks = tasks
        self.quota_manager = quota_manager

    def run(self) -> None:
        current_time = datetime.now().strftime('%H:%M')
        for task in self.tasks:
            if task.time == current_time:
                self._process_task(task)

    def _process_task(self, task: Task) -> None:
        if not self.quota_manager.can_execute(task.user):
            executed, quota = self.quota_manager.get_usage(task.user)
            logger.error(f"{task.user} quota exceeded ({executed}/{quota})")
            return

        TaskExecutor.execute(task)
        self.quota_manager.record_execution(task.user)
        logger.info(f"Task completed for {task.user}")


if __name__ == '__main__':
    quota_config = {'alice': 3, 'bob': 5}
    quota_manager = UserQuotaManager(quota_config)

    tasks = [
        Task('alice', '12:00', 'sync', '/data/x'),
        Task('bob', '12:00', 'backup', '/srv/y'),
        Task('alice', '12:00', 'delete', '/tmp/z'),
    ]

    scheduler = Scheduler(tasks, quota_manager)
    scheduler.run()