from rest_framework import serializers


def validate_habit_rules(data):
    """
    Валидатор для проверки правил привычек
    """
    is_pleasant = data.get("is_pleasant", False)
    related_habit = data.get("related_habit")
    reward = data.get("reward")
    duration = data.get("duration", 0)

    # Приятная привычка не может иметь вознаграждения или связанной привычки
    if is_pleasant:
        if reward:
            raise serializers.ValidationError(
                {"reward": "Приятная привычка не может иметь вознаграждения"}
            )
        if related_habit:
            raise serializers.ValidationError(
                {"related_habit": "Приятная привычка не может иметь связанной привычки"}
            )

    # Нельзя одновременно выбирать связанную привычку и указывать вознаграждение
    if related_habit and reward:
        raise serializers.ValidationError(
            "Нельзя одновременно выбрать связанную привычку и указать вознаграждение"
        )

    # Время выполнения должно быть не больше 120 секунд
    if duration > 120:
        raise serializers.ValidationError(
            {"duration": "Время выполнения не должно превышать 120 секунд"}
        )

    return data
