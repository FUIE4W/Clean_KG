from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from blogs.api import viewsets

app_name = "blogs"

router = SimpleRouter()
router.register("", viewsets.PostVieSet, "posts")

urlpatterns = [
    path('', include(router.urls)),
]
