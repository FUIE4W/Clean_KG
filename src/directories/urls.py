from django.urls import include, path
from rest_framework.routers import SimpleRouter

from directories.api import viewsets

router = SimpleRouter()
router.register("cities", viewsets.CityViewSet, "cities")
router.register("categories", viewsets.CategoryViewSet, "categories")
router.register("categories-all", viewsets.CategoriesAllViewSet, "categories_all")
router.register("services", viewsets.ServiceViewSet, "services")
router.register("services-all", viewsets.ServiceAllViewSet, "services_all")
router.register("tags", viewsets.TagViewSet, "tags")
router.register('translate', viewsets.TranslateVieSet, 'translate')
router.register("typs-of-rooms", viewsets.TypeOfRoomViewSet, "typs-of-rooms")
router.register("services-additional-details", viewsets.ServicesAdditionalDetailsListView,
                "services-additional-details")
router.register("types-of-appeals", viewsets.TypeOfAppealViewSet, "types-of-appeals")
router.register("order-types", viewsets.OrderTypeViewSet, "order_types")
router.register("items-of-expenditure", viewsets.ItemOfExpenditureViewSet, "items_of_expenditure")

app_name = "directories"
urlpatterns = [
    path("", include(router.urls)),
]
