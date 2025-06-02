from django.urls import include, path
from rest_framework.routers import SimpleRouter

from employees.api import viewsets

app_name = "employees"

router = SimpleRouter()
router.register("", viewsets.EmployeeViewSet, "employees")

urlpatterns = [
    path("", include(router.urls)),
]
