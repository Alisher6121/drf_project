from rest_framework.pagination import PageNumberPagination


class TaskPagination(PageNumberPagination):
    """Sahifalash: ?page=2. Sahifa hajmini ?size=20 bilan o'zgartirish mumkin."""

    page_size = 30
    page_size_query_param = "size"
    max_page_size = 100
