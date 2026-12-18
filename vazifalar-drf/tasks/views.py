from django.contrib.auth import authenticate, login, logout
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Project, Task
from .pagination import TaskPagination
from .permissions import IsOwnerOrReadOnly
from .serializers import LoginSerializer, ProjectSerializer, TaskSerializer, UserSerializer


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    """Loyihalar ro'yxati. Yangilari admin panel orqali qo'shiladi."""

    queryset = Project.objects.annotate(tasks_count=Count("tasks"))
    serializer_class = ProjectSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class TaskViewSet(viewsets.ModelViewSet):
    """Vazifalar: ro'yxat, qidiruv, filtr, tartiblash va CRUD amallari."""

    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    pagination_class = TaskPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["project", "priority", "status"]
    search_fields = ["title", "project__name"]
    ordering_fields = ["priority", "due_date", "created"]
    ordering = ["-created"]

    def get_queryset(self):
        queryset = Task.objects.select_related("project", "owner")
        return queryset

    def perform_create(self, serializer):
        # Yangi yozuv egasi — so'rov yuborgan foydalanuvchi
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Holatni "Bajarildi" ga o'zgartiradi (POST /api/tasks/<id>/complete/)."""
        obj = self.get_object()
        obj.status = "done"
        obj.save(update_fields=["status"])
        return Response(self.get_serializer(obj).data)


class MeView(APIView):
    """Tizimga kirgan foydalanuvchi haqida ma'lumot."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=UserSerializer)
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class LoginView(APIView):
    """Session orqali tizimga kirish: brauzerga sessionid cookie beriladi."""

    permission_classes = [permissions.AllowAny]

    @extend_schema(request=LoginSerializer, responses=UserSerializer)
    def post(self, request):
        user = authenticate(request, username=request.data.get("username"), password=request.data.get("password"))
        if user is None:
            return Response({"detail": "Login yoki parol noto'g'ri."}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    """Sessiyani yakunlash."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)
