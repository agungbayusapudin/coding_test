import unittest
from unittest.mock import patch, MagicMock

from core.models import Task
from core.executor import TaskExecutor
from core.actions import SyncAction, BackupAction, DeleteAction
from managers.quota import UserQuotaManager
from scheduling.scheduler import Scheduler


class TestUserQuotaManager(unittest.TestCase):
    def setUp(self):
        self.manager = UserQuotaManager({'alice': 3, 'bob': 5})

    def test_can_execute_within_quota(self):
        self.assertTrue(self.manager.can_execute('alice'))

    def test_can_execute_exceed_quota(self):
        for _ in range(3):
            self.manager.record_execution('alice')
        self.assertFalse(self.manager.can_execute('alice'))

    def test_record_execution(self):
        self.manager.record_execution('alice')
        executed, quota = self.manager.get_usage('alice')
        self.assertEqual(executed, 1)
        self.assertEqual(quota, 3)

    def test_get_usage(self):
        self.manager.record_execution('bob')
        self.manager.record_execution('bob')
        executed, quota = self.manager.get_usage('bob')
        self.assertEqual(executed, 2)
        self.assertEqual(quota, 5)

    def test_unknown_user(self):
        self.assertFalse(self.manager.can_execute('unknown'))


class TestActionStrategy(unittest.TestCase):
    @patch('core.actions.logger')
    def test_sync_action(self, mock_logger):
        action = SyncAction()
        action.execute('/data/x')
        mock_logger.info.assert_called_once()

    @patch('core.actions.logger')
    def test_backup_action(self, mock_logger):
        action = BackupAction()
        action.execute('/srv/y')
        mock_logger.info.assert_called_once()

    @patch('core.actions.logger')
    def test_delete_action(self, mock_logger):
        action = DeleteAction()
        action.execute('/tmp/z')
        mock_logger.info.assert_called_once()


class TestTaskExecutor(unittest.TestCase):
    @patch('core.actions.logger')
    def test_execute_valid_action(self, mock_logger):
        task = Task('alice', '12:00', 'sync', '/data/x')
        TaskExecutor.execute(task)
        mock_logger.info.assert_called()

    @patch('core.executor.logger')
    def test_execute_unknown_action(self, mock_logger):
        task = Task('alice', '12:00', 'unknown', '/data/x')
        TaskExecutor.execute(task)
        mock_logger.warning.assert_called_with('Unknown action: unknown')


class TestScheduler(unittest.TestCase):
    def setUp(self):
        self.quota_manager = UserQuotaManager({'alice': 3, 'bob': 5})
        self.tasks = [
            Task('alice', '12:00', 'sync', '/data/x'),
            Task('bob', '12:00', 'backup', '/srv/y'),
        ]

    @patch('scheduling.scheduler.datetime')
    @patch('core.executor.TaskExecutor.execute')
    def test_run_matching_time(self, mock_execute, mock_datetime):
        mock_datetime.now.return_value.strftime.return_value = '12:00'
        scheduler = Scheduler(self.tasks, self.quota_manager)
        scheduler.run()
        self.assertEqual(mock_execute.call_count, 2)

    @patch('scheduling.scheduler.datetime')
    @patch('core.executor.TaskExecutor.execute')
    def test_run_no_matching_time(self, mock_execute, mock_datetime):
        mock_datetime.now.return_value.strftime.return_value = '14:00'
        scheduler = Scheduler(self.tasks, self.quota_manager)
        scheduler.run()
        mock_execute.assert_not_called()

    @patch('scheduling.scheduler.datetime')
    @patch('scheduling.scheduler.logger')
    def test_run_quota_exceeded(self, mock_logger, mock_datetime):
        mock_datetime.now.return_value.strftime.return_value = '12:00'
        self.quota_manager.quotas['alice']['executed'] = 3
        scheduler = Scheduler(self.tasks, self.quota_manager)
        scheduler.run()
        mock_logger.error.assert_called()

    @patch('scheduling.scheduler.datetime')
    @patch('core.executor.TaskExecutor.execute')
    def test_quota_incremented_after_execution(self, mock_execute, mock_datetime):
        mock_datetime.now.return_value.strftime.return_value = '12:00'
        scheduler = Scheduler(self.tasks[:1], self.quota_manager)
        scheduler.run()
        executed, quota = self.quota_manager.get_usage('alice')
        self.assertEqual(executed, 1)


if __name__ == '__main__':
    unittest.main()
