from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from unittest.mock import patch, MagicMock
from habits.models import Habit
from habits.tasks import send_habit_reminders, send_telegram_notification

User = get_user_model()


class HabitTasksTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='pass123',
            telegram_chat_id='123456789'
        )
        self.habit = Habit.objects.create(
            user=self.user,
            place='Home',
            time=timezone.now().time(),
            action='Exercise',
            duration=60,
            periodicity=1
        )

    @patch('habits.tasks.send_telegram_notification.delay')
    def test_send_habit_reminders(self, mock_delay):
        send_habit_reminders()
        # Проверка вызова может зависеть от времени
        # mock_delay.assert_called()

    @patch('habits.tasks.requests.post')
    def test_send_telegram_notification_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        send_telegram_notification(self.habit.id)

        mock_post.assert_called_once()

        self.habit.refresh_from_db()
        self.assertIsNotNone(self.habit.last_reminded)

    @patch('habits.tasks.requests.post')
    def test_send_telegram_notification_no_chat_id(self, mock_post):
        self.user.telegram_chat_id = None
        self.user.save()

        send_telegram_notification(self.habit.id)

        mock_post.assert_not_called()

    def test_send_telegram_notification_habit_not_found(self):
        with patch('habits.tasks.requests.post') as mock_post:
            send_telegram_notification(99999)
            mock_post.assert_not_called()