from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import UserManager
from django.db import transaction
from django.db.models import F, QuerySet
from django.utils import timezone


class CustomUserManager(UserManager):
    def _create_user(self, phone, password, **extra_fields):
        """
        Create and save a user with the given email, password, and optional username.
        """
        if not phone:
            raise ValueError("The given phone must be set")
        # email = self.normalize_email(email)
        username = None
        if not username:
            username = phone
            # Ensure the username is unique
            while self.model.objects.filter(username=username).exists():
                username = f"{username}{self.model.objects.count() + 1}"

        user = self.model(phone=phone, username=username, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, phone=None, password=None, department=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        user = self._create_user(phone, password, **extra_fields)
        return user

    def create(self, **kwargs):
        with transaction.atomic():
            return self.create_user(**kwargs)

    def create_superuser(self, phone=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(phone, password, **extra_fields)


class ActivationCodeQueryset(QuerySet):
    def active(self, phone=None):
        created_min = timezone.now() - timedelta(
            seconds=int(settings.ACTIVATION_CODE_VALIDITY_PERIOD)
        )
        active_otps = self.filter(created__gte=created_min, verified=False, tries__lte=3)

        if phone:
            active_otps = active_otps.filter(phone=phone)
            active_otps.update(tries=F("tries") + 1)

        return active_otps

    def timeout(self, code):
        created_min = timezone.now() - timedelta(
            seconds=int(settings.ACTIVATION_CODE_REPEAT_TIMEOUT)
        )
        return self.filter(created__gte=created_min, verified=False, code=code)
