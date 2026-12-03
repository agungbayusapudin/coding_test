import logging
from .models import Task
from .actions import SyncAction, BackupAction, DeleteAction

logger = logging.getLogger(__name__)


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

    @classmethod
    def register_strategy(cls, action_name: str, strategy) -> None:
        cls._strategies[action_name] = strategy
