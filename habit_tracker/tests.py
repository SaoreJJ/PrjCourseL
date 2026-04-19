from django.test import TestCase
from habit_tracker.celery import app, debug_task

class CeleryTest(TestCase):
    def test_app_config(self):
        self.assertEqual(app.main, 'habit_tracker')
        self.assertIsNotNone(app.conf)

    def test_debug_task(self):
        # Просто проверяем, что задача существует
        self.assertIsNotNone(debug_task)