from celery import shared_task
from django.utils import timezone
from django.conf import settings
from .models import Habit
import requests


@shared_task
def send_habit_reminders():
    """
    Отправка напоминаний о привычках
    """
    current_time = timezone.localtime(timezone.now()).time()

    # Находим привычки, которые нужно напомнить в текущее время
    habits_to_remind = Habit.objects.filter(
        time__gte=current_time,
        time__lt=(
            current_time.replace(hour=current_time.hour + 1)
            if current_time.hour < 23
            else current_time
        ),
        is_pleasant=False,
    )

    for habit in habits_to_remind:
        if habit.is_due_for_reminder:
            send_telegram_notification.delay(habit.id)


@shared_task
def send_telegram_notification(habit_id):
    """
    Отправка Telegram-уведомления
    """
    try:
        habit = Habit.objects.get(id=habit_id)
    except Habit.DoesNotExist:
        return

    if not habit.user.telegram_chat_id:
        return

    message = f"""
🔔 Напоминание о привычке!

📍 Место: {habit.place}
⏰ Время: {habit.time}
🎯 Действие: {habit.action}
⏱ Время на выполнение: {habit.duration} секунд
    """

    if habit.reward:
        message += f"\n🎁 Вознаграждение: {habit.reward}"

    if habit.related_habit:
        message += f"\n✨ После выполнения вас ждет: {habit.related_habit.action}"

    url = f"{settings.TELEGRAM_API_URL}{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": habit.user.telegram_chat_id,
        "text": message,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            habit.last_reminded = timezone.now()
            habit.save()
    except requests.RequestException:
        pass
