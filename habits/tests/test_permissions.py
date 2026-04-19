from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from habits.models import Habit
from habits.permissions import IsOwner

User = get_user_model()

class IsOwnerPermissionTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='pass')
        self.user2 = User.objects.create_user(username='user2', password='pass')
        self.habit = Habit.objects.create(
            user=self.user1,
            place='Home',
            time='08:00:00',
            action='Exercise',
            duration=60
        )
        self.permission = IsOwner()

    def test_owner_has_permission(self):
        self.client.force_authenticate(user=self.user1)
        request = self.client.get(f'/api/habits/{self.habit.id}/').wsgi_request
        request.user = self.user1
        result = self.permission.has_object_permission(request, None, self.habit)
        self.assertTrue(result)

    def test_non_owner_has_no_permission(self):
        self.client.force_authenticate(user=self.user2)
        request = self.client.get(f'/api/habits/{self.habit.id}/').wsgi_request
        request.user = self.user2
        result = self.permission.has_object_permission(request, None, self.habit)
        self.assertFalse(result)