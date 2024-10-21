from django.urls import path
from users.api import viewsets

app_name = "users"
urlpatterns = [
    path("me/", viewsets.SelfView.as_view()),
    path("registration/", viewsets.UserRegistrationView.as_view()),
    path('reset-activate/', viewsets.ResetActivateView.as_view()),
    path('activate/', viewsets.ActivationView.as_view()),
]
