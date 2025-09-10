from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

app_name = "api_v1"
urlpatterns = [
    path("auth/", include("a12n.urls")),
    path("users/", include("users.urls")),
    path("directories/", include("directories.urls", namespace="directories")),
    path("companies/", include("companies.urls")),
    path("employees/", include("employees.urls")),
    path("pages/", include("pages.urls")),
    path("favorites/", include("favorites.urls")),
    path("reservation/", include("reservation.urls")),
    path("orders/", include("orders.urls")),
    path("memos", include("memos.urls")),
    path("blogs/", include("blogs.urls", namespace="blogs")),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("schema/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("healthchecks/", include("django_healthchecks.urls")),
]
