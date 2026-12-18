from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """O'qish hammaga mumkin, o'zgartirish va o'chirish faqat egasiga."""

    message = "Bu yozuvni faqat uni qo'shgan foydalanuvchi o'zgartira oladi."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner == request.user
