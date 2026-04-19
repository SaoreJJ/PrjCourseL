from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from habits.models import Habit

User = get_user_model()

class HabitModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass')
        self.pleasant = Habit.objects.create(
            user=self.user, place='Home', time='19:00:00',
            action='Relax', is_pleasant=True, duration=30
        )

    def test_create_useful_with_reward(self):
        habit = Habit.objects.create(
            user=self.user, place='Gym', time='08:00:00',
            action='Exercise', duration=60, reward='Protein'
        )
        self.assertEqual(habit.action, 'Exercise')

    def test_pleasant_cannot_have_reward(self):
        habit = Habit(user=self.user, place='Home', time='20:00:00',
                      action='Read', is_pleasant=True, reward='Candy', duration=30)
        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_duration_exceeds_120(self):
        habit = Habit(user=self.user, place='Gym', time='08:00:00',
                      action='Run', duration=121, reward='Water')
        with self.assertRaises(ValidationError):
            habit.full_clean()
