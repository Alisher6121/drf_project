from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    # API hujjatlari: Swagger va Redoc
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/", include("tasks.urls")),
    # Frontend: bitta sahifa, ma'lumotlarni API'dan JavaScript orqali oladi (CSR)
    path("", ensure_csrf_cookie(TemplateView.as_view(template_name="index.html")), name="home"),
    # Yuklangan fayllar. O'quv loyihasi uchun soddalashtirilgan: katta saytlarda
    # media fayllarni Nginx yoki bulutli xotira beradi.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
