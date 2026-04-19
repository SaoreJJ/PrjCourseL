from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock
from telegram_bot.bot import TelegramBot
import requests

User = get_user_model()


class TelegramBotRealTest(TestCase):
    def setUp(self):
        self.bot = TelegramBot()
        self.user = User.objects.create_user(
            username='testuser',
            telegram_username='testuser_tg',
            telegram_chat_id='123456789'
        )

    @patch('telegram_bot.bot.requests.post')
    def test_send_message_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'ok': True}
        mock_post.return_value = mock_response

        result = self.bot.send_message('123456', 'Test')
        self.assertIsNotNone(result)

    @patch('telegram_bot.bot.requests.post')
    def test_send_message_failure(self, mock_post):
        mock_post.side_effect = requests.exceptions.RequestException('Error')

        result = self.bot.send_message('123456', 'Test')
        self.assertIsNone(result)

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_start_command(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'testuser_tg'},
                'text': '/start'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_my_habits_empty(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'testuser_tg'},
                'text': '/my_habits'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_my_habits_with_habits(self, mock_send):
        mock_send.return_value = {'ok': True}

        from habits.models import Habit
        Habit.objects.create(
            user=self.user,
            place='Home',
            time='08:00:00',
            action='Exercise',
            duration=60
        )

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'testuser_tg'},
                'text': '/my_habits'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_help_command(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'testuser_tg'},
                'text': '/help'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_unknown_command(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'testuser_tg'},
                'text': '/unknown'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_start_no_username(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': None},
                'text': '/start'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    @patch('telegram_bot.bot.TelegramBot.send_message')
    def test_handle_start_user_not_found(self, mock_send):
        mock_send.return_value = {'ok': True}

        update = {
            'message': {
                'chat': {'id': '123456'},
                'from': {'username': 'nonexistent'},
                'text': '/start'
            }
        }
        self.bot.handle_update(update)
        mock_send.assert_called()

    def test_handle_update_no_message(self):
        # Должно работать без ошибок
        self.bot.handle_update({})
        self.assertTrue(True)