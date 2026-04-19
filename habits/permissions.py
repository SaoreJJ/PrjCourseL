from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение: только владелец может редактировать/удалять привычку
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user


class IsOwner(permissions.BasePermission):
    """
    Разрешение: только владелец имеет доступ
    """

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class CanViewPublicHabits(permissions.BasePermission):
    """
    Разрешение на просмотр публичных привычек
    """

    def has_permission(self, request, view):
        if view.action == "public":
            return True
        return request.user and request.user.is_authenticated
