from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from app.api.viewsets import DefaultModelViewSet
from users.api.permissions import IsContactPersonPermission, IsOwner
from users.api.serializers import (
    ActivationSerializer,
    AddressCreateSerializer,
    AddressListSerializer,
    AddressSerializer,
    AddressUpdateSerializer,
    ContactPersonSerializer,
    CurrentUserChangePasswordSerializer,
    LoginSerializer,
    PasswordChangeSerializer,
    ResetActivateSerializer,
    ResetPasswordSerializer,
    TelegramUserSerializer,
    UserPhoneSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from users.models import AddressModel, ContactPersonModel, User


class SelfView(GenericAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: UserSerializer})
    def get(self, request):
        user = self.get_object()
        serializer = self.get_serializer(user)
        return Response(serializer.data)

    def get_object(self) -> User:
        return self.get_queryset().get(pk=self.request.user.pk)

    def get_queryset(self):
        return User.objects.filter(is_active=True)


class SelfUpdateView(UpdateAPIView):
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserUpdateSerializer

    def get_object(self) -> User:
        return self.get_queryset().get(pk=self.request.user.pk)


class UserRegistrationView(GenericAPIView):
    serializer_class = UserPhoneSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({"detail": _("Код выслан на phone")})


class ResetOtpView(GenericAPIView):
    serializer_class = ResetActivateSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"detail": _("Код выслан на phone")})


class ResetPasswordView(GenericAPIView):
    serializer_class = ResetPasswordSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"detail": _("Код выслан на телефон")})


class ActivationOtpView(GenericAPIView):
    serializer_class = ActivationSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            data={"refresh": str(refresh), "access": str(refresh.access_token)},
            status=status.HTTP_200_OK,
        )


class LoginView(GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"detail": _("Код выслан на phone")})


class AddressViewSet(DefaultModelViewSet):
    queryset = AddressModel.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]
    serializer_action_classes = {
        "list": AddressListSerializer,
        "retrieve": AddressSerializer,
        "create": AddressCreateSerializer,
        "update": AddressUpdateSerializer,
        "partial_update": AddressUpdateSerializer,
    }

    def get_queryset(self):
        return AddressModel.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        return serializer.save(user=self.request.user)

    def get_permissions(self):
        if self.action in ("partial_update", "update", "retrieve"):
            self.permission_classes = [IsOwner]
        return super().get_permissions()


class ContactPersonViewSet(DefaultModelViewSet):
    queryset = ContactPersonModel.objects.all()
    serializer_class = ContactPersonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ContactPersonModel.objects.filter(address_id=self.kwargs["address_id"])

    def perform_create(self, serializer):
        return serializer.save(address_id=self.kwargs["address_id"])

    def get_permissions(self):
        if self.action in ("partial_update", "update", "retrieve", "destroy"):
            self.permission_classes = [IsContactPersonPermission]
        return super().get_permissions()


class TelegramUserView(GenericAPIView):
    serializer_class = TelegramUserSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            data={
                "success": True,
                "company_name": user.company_name,
                "employee_first_name": user.get_full_name(),
            }
        )


class PasswordChangeView(GenericAPIView):
    serializer_class = PasswordChangeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            data={"refresh": str(refresh), "access": str(refresh.access_token)},
            status=status.HTTP_200_OK,
        )


class CurrentPasswordChangeView(GenericAPIView):
    serializer_class = CurrentUserChangePasswordSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            data={"refresh": str(refresh), "access": str(refresh.access_token)},
            status=status.HTTP_200_OK,
        )
