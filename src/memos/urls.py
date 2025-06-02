from django.urls import include, path
from rest_framework.routers import SimpleRouter

from memos.api import viewsets

app_name = "memos"
router = SimpleRouter()
router.register("(?P<company_id>[^/.]+)", viewsets.MemosViewSet, "memos")
router.register(
    "(?P<company_id>[^/.]+)/(?P<memo_id>[^/.]+)/files", viewsets.MemoFileViewSet, "memo_files"
)

urlpatterns = [
    path("", include(router.urls)),
]
