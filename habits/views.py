from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Habit
from .serializers import HabitSerializer, HabitListSerializer, PublicHabitSerializer
from .permissions import IsOwner
from .pagination import HabitPagination


class HabitViewSet(viewsets.ModelViewSet):
    """
    ViewSet для работы с привычками
    """

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    pagination_class = HabitPagination

    def get_queryset(self):
        """Возвращает привычки текущего пользователя"""
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Создание привычки с привязкой к текущему пользователю"""
        serializer.save(user=self.request.user)

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия"""
        if self.action == "list":
            return HabitListSerializer
        return HabitSerializer

    @action(detail=False, methods=["get"], url_path="public")
    def public(self, request):
        """
        Список публичных привычек
        """
        public_habits = Habit.objects.filter(is_public=True)
        page = self.paginate_queryset(public_habits)
        if page is not None:
            serializer = PublicHabitSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = PublicHabitSerializer(public_habits, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="complete")
    def mark_complete(self, request, pk=None):
        """
        Отметить привычку как выполненную
        """
        habit = self.get_object()
        from django.utils import timezone

        habit.last_reminded = timezone.now()
        habit.save()
        return Response({"status": "completed"})
