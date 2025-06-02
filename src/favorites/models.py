from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel


class FavoriteModel(TimestampedModel):
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="favorites")
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="favorited_by",
    )
    employee = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="favorited_by",
    )

    class Meta:
        unique_together = ("user", "company", "employee")
        verbose_name = _("Избранное")
        verbose_name_plural = _("Избранное")

    def __str__(self):
        if self.company:
            return f"{self.user} -> Company: {self.company.name}"
        elif self.employee:
            return f"{self.user} -> Employee: {self.employee}"
        return f"{self.user} -> Empty favorite"
