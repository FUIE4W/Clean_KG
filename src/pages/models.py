from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models

from app.models import TimestampedModel


class MainPageModel(TimestampedModel):
    companies = models.ManyToManyField(
        "companies.CompanyModel",
        related_name="main_page_companies",
        blank=True,
        verbose_name="Промо",
    )

    class Meta:
        verbose_name = "Главная страница"
        verbose_name_plural = "Главная страница"
        db_table = "main_page"


class SoglasieModel(TimestampedModel):
    text = RichTextUploadingField(
        verbose_name="Текст",
        help_text="Текст соглашения, который будет отображаться на странице",
    )

    class Meta:
        verbose_name = "Соглашение"
        verbose_name_plural = "Соглашение"
        db_table = "soglasie"

    def __str__(self):
        return self.text[:50]


class PrivacyPolicyModel(TimestampedModel):
    text = RichTextUploadingField(
        verbose_name="Текст",
        help_text="Текст политики конфиденциальности, который будет отображаться на странице",
    )

    class Meta:
        verbose_name = "Политика конфиденциальности"
        verbose_name_plural = "Политика конфиденциальности"
        db_table = "privacy_policy"

    def __str__(self):
        return self.text[:50]
