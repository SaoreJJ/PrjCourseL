from django.core.management.base import BaseCommand
from telegram_bot.bot import TelegramBot
import requests


class Command(BaseCommand):
    help = "Запуск Telegram бота"

    def handle(self, *args, **options):
        bot = TelegramBot()
        self.stdout.write(self.style.SUCCESS("Бот запущен..."))

        offset = 0
        while True:
            try:
                url = f"{bot.api_url}getUpdates?timeout=30&offset={offset}"
                response = requests.get(url, timeout=35)
                updates = response.json()

                if updates.get("ok") and updates.get("result"):
                    for update in updates["result"]:
                        bot.handle_update(update)
                        offset = update["update_id"] + 1
            except KeyboardInterrupt:
                self.stdout.write(self.style.SUCCESS("Бот остановлен"))
                break
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Ошибка: {e}"))
