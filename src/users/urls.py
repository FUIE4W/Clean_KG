from django.urls import include, path
from rest_framework.routers import SimpleRouter

from users.api import viewsets

app_name = "users"

router = SimpleRouter()
router.register("addresses", viewsets.AddressViewSet, "addresses")
router.register(
    "(?P<address_id>[^/.]+)/contact-persons", viewsets.ContactPersonViewSet, "contact-persons"
)
urlpatterns = [
    path("", include(router.urls)),
    path("me/", viewsets.SelfView.as_view()),
    path("me/update/", viewsets.SelfUpdateView.as_view()),
    path("registration/", viewsets.UserRegistrationView.as_view()),
    path("login/", viewsets.LoginView.as_view()),
    path("reset-otp/", viewsets.ResetOtpView.as_view()),
    path("reset-password/", viewsets.ResetPasswordView.as_view()),
    path("activate/otp/", viewsets.ActivationOtpView.as_view()),
    path("telegram-user/", viewsets.TelegramUserView.as_view()),
    path("change-password/", viewsets.PasswordChangeView.as_view()),
    path("current-password-change/", viewsets.CurrentPasswordChangeView.as_view()),
]
