import unittest
from app import create_app, db
from app.infrastructure.notification_service import EmailAdapter
from app.infrastructure.scheduler import DailyJobScheduler

class Phase5TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context
        # We don't push context globally here to test scheduler context handling

    def test_email_adapter(self):
        adapter = EmailAdapter()
        # Look for stdout in manual run
        sent = adapter.send('test@test.com', 'Test', 'Body')
        self.assertTrue(sent)

    def test_scheduler_init(self):
        scheduler = DailyJobScheduler(self.app_context)
        self.assertIsNotNone(scheduler)
        # We don't start the thread in unit test to avoid endless hanging
        # verify method directly
        try:
            scheduler.run_daily_tasks()
        except Exception as e:
            self.fail(f"Scheduler failed: {e}")

if __name__ == '__main__':
    unittest.main()
