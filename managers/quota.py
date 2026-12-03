import logging
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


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

    def get_usage(self, user: str) -> Tuple[int, int]:
        quota_info = self.quotas.get(user, {})
        return quota_info.get('executed', 0), quota_info.get('quota', 0)
