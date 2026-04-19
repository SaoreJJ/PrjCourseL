from django.test import TestCase
from rest_framework import serializers
from habits.validators import validate_habit_rules

class ValidatorsTest(TestCase):
    def test_validate_habit_rules_pleasant_with_reward(self):
        data = {
            'is_pleasant': True,
            'reward': 'Что-то',
            'duration': 30
        }
        with self.assertRaises(serializers.ValidationError):
            validate_habit_rules(data)

    def test_validate_habit_rules_pleasant_with_related(self):
        data = {
            'is_pleasant': True,
            'related_habit': 1,
            'duration': 30
        }
        with self.assertRaises(serializers.ValidationError):
            validate_habit_rules(data)

    def test_validate_habit_rules_both_reward_and_related(self):
        data = {
            'related_habit': 1,
            'reward': 'Награда',
            'duration': 30
        }
        with self.assertRaises(serializers.ValidationError):
            validate_habit_rules(data)

    def test_validate_habit_rules_duration_exceeds(self):
        data = {
            'duration': 121,
            'reward': 'Награда'
        }
        with self.assertRaises(serializers.ValidationError):
            validate_habit_rules(data)

    def test_validate_habit_rules_valid(self):
        data = {
            'reward': 'Награда',
            'duration': 60
        }
        # Не должно быть исключения
        result = validate_habit_rules(data)
        self.assertEqual(result, data)
