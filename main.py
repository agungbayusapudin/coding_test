import logging
from datetime import datetime
from utils.logger import setup_logging
from core.models import Task
from managers.quota import UserQuotaManager
from scheduling.scheduler import Scheduler

setup_logging()
logger = logging.getLogger(__name__)


def main():
    quota_config = {'alice': 3, 'bob': 5}
    quota_manager = UserQuotaManager(quota_config)

    current_time = datetime.now().strftime('%H:%M')
    logger.info(f"Current time: {current_time}")

    tasks = [
        Task('alice', current_time, 'sync', '/data/x'),
        Task('bob', current_time, 'backup', '/srv/y'),
        Task('alice', current_time, 'delete', '/tmp/z'),
    ]

    logger.info(f"Scheduling {len(tasks)} tasks")
    scheduler = Scheduler(tasks, quota_manager)
    scheduler.run()
    
    logger.info("Execution complete")


if __name__ == '__main__':
    main()