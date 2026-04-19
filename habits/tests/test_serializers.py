from django.test import TestCase
from django.contrib.auth import get_user_model
from habits.serializers import HabitSerializer
from habits.models import Habit

User = get_user_model()

class HabitSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='pass')
        self.pleasant = Habit.objects.create(
            user=self.user, place='Home', time='20:00:00',
            action='Nap', is_pleasant=True, duration=30
        )

    def test_valid_reward(self):
        data = {'place': 'Gym', 'time': '08:00:00', 'action': 'Pushups', 'duration': 60, 'reward': 'Juice'}
        serializer = HabitSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_invalid_both_reward_and_related(self):
        data = {'place': 'Gym', 'time': '08:00:00', 'action': 'Pushups', 'duration': 60,
                'reward': 'Juice', 'related_habit': self.pleasant.id}
        serializer = HabitSerializer(data=data)
        self.assertFalse(serializer.is_valid())
