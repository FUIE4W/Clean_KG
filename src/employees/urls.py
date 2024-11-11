from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from employees.api import viewsets

app_name = "employees"

router = SimpleRouter()
router.register("", viewsets.EmployeeViewSet, "employees")

urlpatterns = [
    path('', include(router.urls)),
]
