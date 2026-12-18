import shutil
import tempfile
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Project, Task

User = get_user_model()
MEDIA = tempfile.mkdtemp()


def D(days):
    return date.today() + timedelta(days=days)


@override_settings(MEDIA_ROOT=MEDIA)
class TaskApiTests(APITestCase):
    """API testlari:  python manage.py test"""

    list_url = "/api/tasks/"

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("ali", password="Parol12345!", is_staff=False)
        cls.other = User.objects.create_user("vali", password="Parol12345!")
        cls.parent = Project.objects.create(name="Sinov guruhi")
        cls.item = Task.objects.create(project=cls.parent, owner=cls.user, title='Bosh sahifa dizaynini chizish', description='"Bosh sahifa dizaynini chizish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.', priority="high", status="doing", due_date=D(3))

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()  # throttling hisoblagichlarini har testdan oldin tozalaymiz

    def detail_url(self, pk):
        return f"{self.list_url}{pk}/"

    def payload(self):
        return {
            "project": self.parent.id,
            "title": "Ro'yxatdan o'tish API'sini yozish",
            "description": '"Ro\'yxatdan o\'tish API\'sini yozish" vazifasi. Muddatgacha bajarib, holatini yangilab qo\'ying.',
            "priority": "high",
            "status": "todo",
            "due_date": D(6).isoformat(),
        }

    def test_list_is_public(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_create_requires_login(self):
        response = self.client.post(self.list_url, self.payload(), format="json")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_create(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(self.list_url, self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(Task.objects.count(), 2)
        self.assertEqual(response.data["owner"], "ali")

    def test_search(self):
        response = self.client.get(self.list_url, {"search": 'Bosh'})
        self.assertEqual(len(response.data["results"]), 1)
        response = self.client.get(self.list_url, {"search": "yo'q-bunday-soz"})
        self.assertEqual(len(response.data["results"]), 0)

    def test_filter_by_project(self):
        empty = Project.objects.create(name="Bo'sh guruh")
        response = self.client.get(self.list_url, {"project": empty.id})
        self.assertEqual(len(response.data["results"]), 0)
        response = self.client.get(self.list_url, {"project": self.parent.id})
        self.assertEqual(len(response.data["results"]), 1)

    def test_ordering(self):
        response = self.client.get(self.list_url, {"ordering": "-priority"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_user_cannot_delete(self):
        self.client.force_authenticate(self.other)
        response = self.client.delete(self.detail_url(self.item.id))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(self.user)
        response = self.client.delete(self.detail_url(self.item.id))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_partial_update(self):
        self.client.force_authenticate(self.user)
        response = self.client.patch(self.detail_url(self.item.id), {"title": "Yangilangan nom"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["title"], "Yangilangan nom")

    def test_complete_action(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(f"{self.detail_url(self.item.id)}complete/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "done")

    def test_validation_due_date(self):
        self.client.force_authenticate(self.user)
        data = self.payload()
        data["due_date"] = D(-3).isoformat()
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("due_date", response.data)

    def test_session_login(self):
        response = self.client.post("/api/auth/login/", {"username": "ali", "password": "Parol12345!"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/auth/me/").data["username"], "ali")
        wrong = self.client.post("/api/auth/login/", {"username": "ali", "password": "xato"}, format="json")
        self.assertEqual(wrong.status_code, status.HTTP_400_BAD_REQUEST)

    def test_docs_and_home_page(self):
        self.assertEqual(self.client.get("/api/schema/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/docs/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/redoc/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/").status_code, status.HTTP_200_OK)
