from rest_framework import serializers
from .models import Habit
from .validators import validate_habit_rules


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = [
            "id",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, data):
        return validate_habit_rules(data)

    def validate_related_habit(self, value):
        if value and not value.is_pleasant:
            raise serializers.ValidationError(
                "Связанная привычка может быть только приятной"
            )
        return value


class HabitListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка привычек"""

    class Meta:
        model = Habit
        fields = [
            "id",
            "action",
            "place",
            "time",
            "is_pleasant",
            "periodicity",
            "duration",
            "is_public",
        ]


class PublicHabitSerializer(serializers.ModelSerializer):
    """Сериализатор для публичных привычек"""

    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Habit
        fields = [
            "id",
            "user_name",
            "action",
            "place",
            "time",
            "periodicity",
            "duration",
            "is_public",
        ]
