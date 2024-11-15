from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from pages.api import viewsets

router = SimpleRouter()
router.register('main', viewsets.MainPageViewSet, 'main_page')

urlpatterns = [
    path('', include(router.urls)),
]
