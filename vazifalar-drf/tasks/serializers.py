from datetime import date

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Project, Task


class ProjectSerializer(serializers.ModelSerializer):
    tasks_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Project
        fields = ["id", "name", "tasks_count"]


class TaskSerializer(serializers.ModelSerializer):
    """Vazifa uchun serializer: JSON <-> model."""

    project_name = serializers.CharField(source="project.name", read_only=True)
    owner = serializers.ReadOnlyField(source="owner.username")
    priority_label = serializers.CharField(source="get_priority_display", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Task
        fields = [
            "id", "project", "project_name", "title", "description", "priority", "status",
            "due_date", "priority_label", "status_label", "owner", "created",
        ]
        read_only_fields = ["created"]

    def validate_due_date(self, value):
        # Faqat yangi qiymat tekshiriladi: eski yozuvni tahrirlash xato bermasin
        changed = self.instance is None or value != getattr(self.instance, "due_date")
        if changed and value < date.today():
            raise serializers.ValidationError("O'tib ketgan sanani tanlab bo'lmaydi.")
        return value


class UserSerializer(serializers.ModelSerializer):
    """Joriy foydalanuvchi haqida ma'lumot."""

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "is_staff"]


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
