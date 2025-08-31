from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel


class ReviewModel(TimestampedModel):
    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name=_("Пользователь"),
    )
    order = models.OneToOneField(
        "orders.OrderModel",
        on_delete=models.CASCADE,
        related_name="review",
        verbose_name=_("Заказ"),
    )
    rating = models.DecimalField(
        verbose_name="Рейтинг (звёзды)",
        max_digits=2,  # максимум "5.0"
        decimal_places=1,  # шаг 0.1 (можно хранить 3.5, 4.2 и т.д.)
        validators=[MinValueValidator(Decimal("0.0")), MaxValueValidator(Decimal("5.0"))],
        help_text="Оценка от 0.0 до 5.0",
    )
    comment = models.TextField(blank=True, null=True, verbose_name="Комментарий")

    class Meta:
        verbose_name = _("Отзыв")
        verbose_name_plural = _("Отзывы")
        db_table = "reviews"
