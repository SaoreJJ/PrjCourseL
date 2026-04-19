from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Habit(models.Model):
    """
    Модель привычки
    """

    PERIOD_CHOICES = [
        (1, "Ежедневно"),
        (2, "Каждые 2 дня"),
        (3, "Каждые 3 дня"),
        (4, "Каждые 4 дня"),
        (5, "Каждые 5 дней"),
        (6, "Каждые 6 дней"),
        (7, "Еженедельно"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=200, verbose_name="Место выполнения")
    time = models.TimeField(verbose_name="Время выполнения")
    action = models.CharField(max_length=200, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки"
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_habits",
        verbose_name="Связанная привычка",
        help_text="Может быть указана только для полезной привычки",
    )
    periodicity = models.IntegerField(
        choices=PERIOD_CHOICES,
        default=1,
        verbose_name="Периодичность (дни)",
        validators=[MinValueValidator(1), MaxValueValidator(7)],
    )
    reward = models.CharField(
        max_length=200, blank=True, null=True, verbose_name="Вознаграждение"
    )
    duration = models.IntegerField(
        verbose_name="Время на выполнение (сек)",
        validators=[MinValueValidator(1), MaxValueValidator(120)],
        help_text="Не более 120 секунд",
    )
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    last_reminded = models.DateTimeField(
        null=True, blank=True, verbose_name="Последнее напоминание"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.action} в {self.time}"

    def clean(self):
        from django.core.exceptions import ValidationError

        # Приятная привычка не может иметь вознаграждения или связанной привычки
        if self.is_pleasant:
            if self.reward:
                raise ValidationError("Приятная привычка не может иметь вознаграждения")
            if self.related_habit:
                raise ValidationError(
                    "Приятная привычка не может иметь связанной привычки"
                )

        # Нельзя одновременно заполнять связанную привычку и вознаграждение
        if self.related_habit and self.reward:
            raise ValidationError(
                "Нельзя одновременно выбрать связанную привычку и указать вознаграждение"
            )

        # Связанная привычка может быть только приятной
        if self.related_habit and not self.related_habit.is_pleasant:
            raise ValidationError("Связанная привычка может быть только приятной")

        # Время выполнения не более 120 секунд
        if self.duration > 120:
            raise ValidationError("Время выполнения не должно превышать 120 секунд")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_due_for_reminder(self):
        """Проверка, пора ли отправить напоминание"""
        if not self.last_reminded:
            return True

        days_since_last = (timezone.now() - self.last_reminded).days
        return days_since_last >= self.periodicity
