import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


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
