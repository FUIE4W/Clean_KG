from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

api = [
    path("v1/", include("app.urls.v1", namespace="v1")),
]

urlpatterns = [
    path("jet/", include("jet.urls", "jet")),
    path("select2/", include("django_select2.urls")),
    path("admin/", admin.site.urls),
    path("ckeditor/", include("ckeditor_uploader.urls")),
    path("api/", include(api)),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_rrot=settings.STATIC_ROOT)
