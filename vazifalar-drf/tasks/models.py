from django.conf import settings
from django.db import models


class Project(models.Model):
    """Loyiha: vazifalarni guruhlash uchun."""

    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Loyiha"
        verbose_name_plural = "Loyihalar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Task(models.Model):
    """Vazifa — loyihaning asosiy modeli."""

    PRIORITY_CHOICES = [
        ("low", "Past"),
        ("medium", "O'rta"),
        ("high", "Yuqori"),
    ]
    STATUS_CHOICES = [
        ("todo", "Rejada"),
        ("doing", "Jarayonda"),
        ("done", "Bajarildi"),
    ]

    project = models.ForeignKey(
        Project, on_delete=models.PROTECT,
        related_name="tasks", verbose_name="Loyiha",
    )
    title = models.CharField("Vazifa", max_length=160)
    description = models.TextField("Izoh", blank=True)
    priority = models.CharField("Muhimlik", max_length=20, choices=PRIORITY_CHOICES, default="medium")
    status = models.CharField("Holat", max_length=20, choices=STATUS_CHOICES, default="todo")
    due_date = models.DateField("Muddat")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="tasks", verbose_name="Qo'shgan foydalanuvchi",
    )
    created = models.DateTimeField("Qo'shilgan vaqti", auto_now_add=True)

    class Meta:
        verbose_name = "Vazifa"
        verbose_name_plural = "Vazifalar"
        ordering = ["-created"]

    def __str__(self):
        return str(self.title)
