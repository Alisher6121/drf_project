"""
Demo ma'lumotlarni yaratadi:  python manage.py seed

Foydalanuvchilar: demo / demo12345 va ali / ali12345
"""
import os
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from tasks.models import Project, Task

PARENTS = ['Maktab sayti', "Robototexnika to'garagi", 'Bitiruv kechasi']


def D(days):
    """Bugundan necha kun keyin (manfiy bo'lsa — oldin)."""
    return date.today() + timedelta(days=days)


# (qaysi loyiha, maydonlar)
ROWS = [
    (0, {'title': 'Bosh sahifa dizaynini chizish', "description": '"Bosh sahifa dizaynini chizish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "high", "status": "doing", "due_date": D(3)}),
    (0, {'title': "Ro'yxatdan o'tish API'sini yozish", "description": '"Ro\'yxatdan o\'tish API\'sini yozish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "high", "status": "todo", "due_date": D(6)}),
    (0, {'title': 'Swagger hujjatini tekshirish', "description": '"Swagger hujjatini tekshirish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "medium", "status": "todo", "due_date": D(9)}),
    (0, {'title': 'Logotipni yangilash', "description": '"Logotipni yangilash" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "low", "status": "done", "due_date": D(-2)}),
    (1, {'title': 'Sensor detallarini buyurtma qilish', "description": '"Sensor detallarini buyurtma qilish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "medium", "status": "done", "due_date": D(-5)}),
    (1, {'title': 'Robot dasturini sinash', "description": '"Robot dasturini sinash" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "high", "status": "doing", "due_date": D(4)}),
    (1, {'title': 'Musobaqa arizasini topshirish', "description": '"Musobaqa arizasini topshirish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "high", "status": "todo", "due_date": D(12)}),
    (2, {'title': 'Zal ijarasini kelishish', "description": '"Zal ijarasini kelishish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "medium", "status": "todo", "due_date": D(15)}),
    (2, {'title': 'Taklifnomalarni chop etish', "description": '"Taklifnomalarni chop etish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "low", "status": "doing", "due_date": D(8)}),
    (2, {'title': "Musiqa ro'yxatini tuzish", "description": '"Musiqa ro\'yxatini tuzish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', "priority": "low", "status": "todo", "due_date": D(20)}),
]


def make_user(username, password, is_staff=False):
    user, _ = get_user_model().objects.get_or_create(username=username, defaults={"is_staff": is_staff})
    user.set_password(password)
    user.save()
    return user


class Command(BaseCommand):
    help = "Demo ma'lumotlarni bazaga qo'shadi"

    def handle(self, *args, **options):
        # Admin panel uchun superfoydalanuvchi: parol kodda emas, muhit o'zgaruvchisida
        admin_password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if admin_password and not get_user_model().objects.filter(username="admin").exists():
            get_user_model().objects.create_superuser("admin", password=admin_password)
            self.stdout.write("admin foydalanuvchisi yaratildi.")
        if Task.objects.exists():
            self.stdout.write("Ma'lumotlar allaqachon bor, hech narsa qo'shilmadi.")
            return
        demo = make_user("demo", "demo12345", is_staff=False)
        ali = make_user("ali", "ali12345")
        parents = [Project.objects.get_or_create(name=name)[0] for name in PARENTS]
        for i, (p, fields) in enumerate(ROWS):
            obj = Task(project=parents[p], owner=demo if i % 3 else ali, **fields)
            obj.save()
        self.stdout.write(self.style.SUCCESS(f"{len(ROWS)} ta yozuv qo'shildi."))
