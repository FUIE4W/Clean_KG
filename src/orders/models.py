from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel
from orders.choices import OrderStatusChoices


class OrderModel(TimestampedModel):
    reservation = models.ForeignKey(
        to='reservation.ReservationModel',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name=_("Бронирование")
    )
    status = models.CharField(choices=OrderStatusChoices.choices,
                              max_length=50,
                              default=OrderStatusChoices.IN_PROCESSING,
                              verbose_name=_("Статус"))
    foreman = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='foreman_orders',
        verbose_name=_("Бригадир")
    )
    performers = models.ManyToManyField(
        to="employees.EmployeeModel",
        blank=True,
        related_name='order_performers',
        verbose_name=_("Исполнители")
    )
    closed_unsuccessfully_description = models.TextField(blank=True, null=True, verbose_name=_("Причина закрытия"))

    class Meta:
        verbose_name = _("Заказ")
        verbose_name_plural = _("Заказы")
        db_table = "orders"
