import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from habits.models import Habit

User = get_user_model()


class TelegramBot:
    """
    Класс для работы с Telegram Bot API
    """

    def __init__(self):
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.api_url = f"{settings.TELEGRAM_API_URL}{self.token}/"

    def send_message(self, chat_id, text):
        """Отправка сообщения"""
        url = f"{self.api_url}sendMessage"
        payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.json()
        except requests.RequestException as e:
            print(f"Error sending message: {e}")
            return None

    def handle_update(self, update):
        """Обработка входящих обновлений"""
        if "message" not in update:
            return

        message = update["message"]
        chat_id = message["chat"]["id"]
        text = message.get("text", "")

        if text == "/start":
            self.handle_start(chat_id, message)
        elif text == "/my_habits":
            self.handle_my_habits(chat_id, message)
        elif text == "/help":
            self.handle_help(chat_id)
        else:
            self.handle_unknown(chat_id)

    def handle_start(self, chat_id, message):
        """Обработка команды /start"""
        # Сохраняем chat_id для пользователя
        username = message["from"].get("username")
        if username:
            try:
                user = User.objects.get(telegram_username=username)
                user.telegram_chat_id = str(chat_id)
                user.save()

                self.send_message(
                    chat_id,
                    f"👋 Привет, {user.username}!\n\n"
                    "Я бот для напоминания о полезных привычках.\n"
                    "Я буду присылать тебе уведомления, когда нужно выполнить привычку.\n\n"
                    "Команды:\n"
                    "/my_habits - список моих привычек\n"
                    "/help - помощь",
                )
            except User.DoesNotExist:
                self.send_message(
                    chat_id,
                    "Привет! Для использования бота, пожалуйста, "
                    "укажите в настройках профиля ваш Telegram username.",
                )
        else:
            self.send_message(
                chat_id,
                "Привет! Пожалуйста, установите username в Telegram "
                "и укажите его в настройках профиля.",
            )

    def handle_my_habits(self, chat_id, message):
        """Показать список привычек пользователя"""
        username = message["from"].get("username")
        if username:
            try:
                user = User.objects.get(telegram_username=username)
                habits = Habit.objects.filter(user=user, is_pleasant=False)

                if not habits.exists():
                    self.send_message(chat_id, "У вас пока нет привычек.")
                    return

                text = "📋 <b>Ваши привычки:</b>\n\n"
                for i, habit in enumerate(habits, 1):
                    text += f"{i}. {habit.action}\n"
                    text += f"   📍 {habit.place} в {habit.time}\n"
                    text += f"   ⏱ {habit.duration} сек\n\n"

                self.send_message(chat_id, text)
            except User.DoesNotExist:
                self.send_message(chat_id, "Пользователь не найден.")

    def handle_help(self, chat_id):
        """Помощь"""
        help_text = """
<b>Помощь по боту</b>

🤖 Этот бот помогает следить за выполнением полезных привычек.

<b>Команды:</b>
/start - начать работу с ботом
/my_habits - показать мои привычки
/help - показать эту справку

<b>Как это работает:</b>
1. Зарегистрируйтесь в веб-приложении
2. Укажите ваш Telegram username в профиле
3. Создайте привычки в веб-приложении
4. Бот будет присылать напоминания в указанное время

<b>Привычки могут быть:</b>
• Полезные - то, что вы хотите внедрить
• Приятные - награда за выполнение полезных привычек
        """
        self.send_message(chat_id, help_text)

    def handle_unknown(self, chat_id):
        """Неизвестная команда"""
        self.send_message(
            chat_id, "Неизвестная команда. Используйте /help для списка команд."
        )
