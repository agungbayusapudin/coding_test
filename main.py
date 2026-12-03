from utils.logger import setup_logging
from core.models import Task
from managers.quota import UserQuotaManager
from scheduling.scheduler import Scheduler

setup_logging()


def main():
    quota_config = {'alice': 3, 'bob': 5}
    quota_manager = UserQuotaManager(quota_config)

    tasks = [
        Task('alice', '12:00', 'sync', '/data/x'),
        Task('bob', '12:00', 'backup', '/srv/y'),
        Task('alice', '12:00', 'delete', '/tmp/z'),
    ]

    scheduler = Scheduler(tasks, quota_manager)
    scheduler.run()


if __name__ == '__main__':
    main()