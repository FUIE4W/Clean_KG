from rest_framework.routers import SimpleRouter

from django.urls import include
from django.urls import path

from companies.api import viewsets

app_name = "companies"

router = SimpleRouter()
router.register("", viewsets.CompanyViewSet, "companies")
router.register("(?P<company_id>[^/.]+)/faqs", viewsets.FaqViewSet, "faqs")
router.register("(?P<company_id>[^/.]+)/social-networks", viewsets.SocialNetworkViewSet, "social_networks")
router.register("(?P<company_id>[^/.]+)/galleries", viewsets.GalleryViewSet, "galleries")
router.register("(?P<company_id>[^/.]+)/company-services", viewsets.CompanyServiceViewSet, "company-services")
router.register("(?P<company_id>[^/.]+)/working-hours", viewsets.WorkingHoursViewSet, "working_hours")
router.register("(?P<company_id>[^/.]+)/employees", viewsets.EmployeeViewSet, "employees")
router.register(r"(?P<company_id>[^/.]+)/counterparties", viewsets.CounterPartyViewSet, basename="counterparties")
router.register(r"(?P<company_id>[^/.]+)/categories", viewsets.CompanyCategoryViewSet, basename="company_categories")
router.register(r"(?P<company_id>[^/.]+)/company-numbers", viewsets.CompanyNumbersViewSet, basename="company_numbers")
router.register(r"(?P<company_id>[^/.]+)/competitors", viewsets.CompanyCompetitorsViewSet,
                basename="company_competitors")
router.register(r"(?P<company_id>[^/.]+)/company-category-filter", viewsets.CompanyCategoryFilterViewSet,
                basename="company_category_filter")

urlpatterns = [
    path('', include(router.urls)),
]
