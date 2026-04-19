from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from habits.models import Habit

User = get_user_model()

class HabitPermissionsTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        self.habit = Habit.objects.create(
            user=self.user1,
            place='Home',
            time='08:00:00',
            action='Exercise',
            duration=60
        )

    def test_user_can_view_own_habit(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 200)

    def test_user_cannot_view_other_habit(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 404)

    def test_user_can_update_own_habit(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.patch(f'/api/habits/{self.habit.id}/', {'action': 'New Action'})
        self.assertEqual(response.status_code, 200)

    def test_user_cannot_update_other_habit(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.patch(f'/api/habits/{self.habit.id}/', {'action': 'New Action'})
        self.assertEqual(response.status_code, 404)

    def test_user_can_delete_own_habit(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 204)

    def test_user_cannot_delete_other_habit(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 404)

class HabitViewDetailedTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass123')
        self.client.force_authenticate(user=self.user)
        self.habit = Habit.objects.create(
            user=self.user,
            place='Home',
            time='08:00:00',
            action='Exercise',
            duration=60,
            reward='Protein'
        )

    def test_retrieve_single_habit(self):
        response = self.client.get(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['action'], 'Exercise')

    def test_update_habit(self):
        data = {'action': 'Yoga', 'place': 'Gym'}
        response = self.client.patch(f'/api/habits/{self.habit.id}/', data)
        self.assertEqual(response.status_code, 200)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, 'Yoga')

    def test_delete_habit(self):
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Habit.objects.count(), 0)

    def test_create_habit_without_auth(self):
        self.client.force_authenticate(user=None)
        data = {'place': 'Home', 'time': '08:00:00', 'action': 'Run', 'duration': 60}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, 401)

    def test_create_habit_with_related_pleasant(self):
        pleasant = Habit.objects.create(
            user=self.user,
            place='Home',
            time='20:00:00',
            action='Relax',
            is_pleasant=True,
            duration=30
        )
        data = {
            'place': 'Gym',
            'time': '08:00:00',
            'action': 'Workout',
            'duration': 60,
            'related_habit': pleasant.id
        }
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, 201)

    def test_create_habit_with_invalid_related(self):
        useful = Habit.objects.create(
            user=self.user,
            place='Office',
            time='09:00:00',
            action='Work',
            duration=60
        )
        data = {
            'place': 'Gym',
            'time': '08:00:00',
            'action': 'Workout',
            'duration': 60,
            'related_habit': useful.id
        }
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, 400)

    def test_mark_complete_endpoint(self):
        response = self.client.post(f'/api/habits/{self.habit.id}/complete/')
        self.assertEqual(response.status_code, 200)
        self.habit.refresh_from_db()
        self.assertIsNotNone(self.habit.last_reminded)