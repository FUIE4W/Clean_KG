from django.urls import include, path
from rest_framework.routers import SimpleRouter

from companies.api import viewsets

app_name = "companies"

router = SimpleRouter()
router.register("", viewsets.CompanyViewSet, "companies")
router.register("(?P<company_id>[^/.]+)/faqs", viewsets.FaqViewSet, "faqs")
router.register(
    "(?P<company_id>[^/.]+)/social-networks", viewsets.SocialNetworkViewSet, "social_networks"
)
router.register("(?P<company_id>[^/.]+)/galleries", viewsets.GalleryViewSet, "galleries")
router.register(
    "(?P<company_id>[^/.]+)/company-services", viewsets.CompanyServiceViewSet, "company-services"
)
router.register(
    "(?P<company_id>[^/.]+)/working-hours", viewsets.WorkingHoursViewSet, "working_hours"
)
router.register("(?P<company_id>[^/.]+)/employees", viewsets.EmployeeViewSet, "employees")
router.register(
    r"(?P<company_id>[^/.]+)/counterparties", viewsets.CounterPartyViewSet, "counterparties"
)
router.register(
    r"(?P<company_id>[^/.]+)/categories",
    viewsets.CompanyCategoryViewSet,
    basename="company_categories",
)
router.register(
    r"(?P<company_id>[^/.]+)/company-numbers",
    viewsets.CompanyNumbersViewSet,
    basename="company_numbers",
)
router.register(
    r"(?P<company_id>[^/.]+)/competitors",
    viewsets.CompanyCompetitorsViewSet,
    basename="company_competitors",
)
router.register(
    "(?P<company_id>[^/.]+)/reservations", viewsets.CompanyReservationViewSet, "company_reservation"
)
router.register(
    "(?P<company_id>[^/.]+)/reservations/(?P<reservation_id>[^/.]+)/reservation-services",
    viewsets.CompanyReservationServiceViewSet,
    "company_reservation_services",
)
router.register(
    "(?P<company_id>[^/.]+)/reservations/(?P<reservation_id>[^/.]+)/address",
    viewsets.CompanyReservationAddressViewSet,
    "company_reservation_address",
)
router.register(
    "(?P<company_id>[^/.]+)/reservations/(?P<reservation_id>[^/.]+)/address/(?P<address_id>[^/.]+)/contact-person",
    viewsets.CompanyReservationContactPersonViewSet,
    "company_reservation_address_contact_person",
)
router.register("(?P<company_id>[^/.]+)/orders", viewsets.CompanyOrderViewSet, "company_order")
router.register(
    "(?P<company_id>[^/.]+)/chain-of-agreements",
    viewsets.CompanyChainOfAgreementViewSet,
    "chain_of_agreements",
)
router.register(
    "(?P<company_id>[^/.]+)/chain-of-agreements/(?P<chain_of_agreement_id>[^/.]+)/chain-of-agreement-stages",
    viewsets.ChainOfAgreementStageViewSet,
    "chain_of_agreement_stages",
)
urlpatterns = [
    path("", include(router.urls)),
]
