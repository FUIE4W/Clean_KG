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
