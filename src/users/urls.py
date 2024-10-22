from django.urls import path

from users.api import viewsets

app_name = "users"
urlpatterns = [
    path("me/", viewsets.SelfView.as_view()),
    path("me/update/", viewsets.SelfUpdateView.as_view()),
    path("registration/", viewsets.UserRegistrationView.as_view()),
    path("login/", viewsets.LoginView.as_view()),
    path("reset-otp/", viewsets.ResetOtpView.as_view()),
    path("activate/otp/", viewsets.ActivationOtpView.as_view()),
]
