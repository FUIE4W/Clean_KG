from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel
from memos.choices import (
    MemoAgreementDecisionChoices,
    MemoAgreementStageChoices,
    MemosCurrencyChoices,
    MemosPaymentRegularityChoices,
    MemosStatusChoices,
    MemosTypeOfPaymentChoices,
)
from memos.media_path import memo_files_upload_path


class MemosModel(TimestampedModel):
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="memos",
        verbose_name=_("Компания"),
    )
    initiator = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="initiator_memos",
        verbose_name=_("Инициатор"),
    )
    chain_of_agreement = models.ForeignKey(
        to="chain_of_agreement.ChainOfAgreementModel",
        on_delete=models.CASCADE,
        related_name="memos",
        verbose_name=_("Цепочка согласования"),
    )
    amount = models.DecimalField(verbose_name=_("Сумма"), max_digits=10, decimal_places=2)
    currency = models.CharField(
        choices=MemosCurrencyChoices.choices,
        default=MemosCurrencyChoices.SOM,
        max_length=10,
        verbose_name=_("Валюта"),
    )
    type_of_payment = models.CharField(
        choices=MemosTypeOfPaymentChoices.choices,
        blank=True,
        null=True,
        verbose_name=_("Способ оплаты"),
    )
    counter_party = models.ForeignKey(
        to="companies.CounterPartyModel",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="memos",
        verbose_name=_("Контрагент"),
    )
    item_of_expenditure = models.ForeignKey(
        to="directories.ItemOfExpenditureModel",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="memos",
        verbose_name=_("Статья расходов"),
    )
    description = models.TextField(blank=True, null=True, verbose_name=_("Описание"))
    payment_regularity = models.CharField(
        choices=MemosPaymentRegularityChoices.choices,
        blank=True,
        null=True,
        verbose_name=_("Регулярность платежа"),
    )
    order = models.ForeignKey(
        to="orders.OrderModel",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="memos",
        verbose_name=_("Заказ"),
    )
    payment_term = models.DateField(blank=True, null=True, verbose_name=_("Срок оплаты"))
    status = models.CharField(
        choices=MemosStatusChoices.choices,
        default=MemosStatusChoices.CREATED,
        max_length=50,
        verbose_name=_("Статус"),
    )

    class Meta:
        verbose_name = _("Служебная записка")
        verbose_name_plural = _("Служебные записки")
        db_table = "memos"

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        old_status = None

        if not is_new:
            old_status = type(self).objects.get(pk=self.pk).status

        super().save(*args, **kwargs)  # сначала сохраняем, чтобы был pk

        # вызываем transition только если статус изменился
        if not is_new and old_status != self.status:
            from memos.services import MemoStateMachine

            MemoStateMachine(self).transition(self.status)


class MemoFileModel(TimestampedModel):
    memo = models.ForeignKey(
        to=MemosModel,
        on_delete=models.CASCADE,
        related_name="files",
        verbose_name=_("Служебная записка"),
    )
    file = models.FileField(upload_to=memo_files_upload_path, verbose_name=_("Файл"))

    class Meta:
        verbose_name = _("Файл служебной записки")
        verbose_name_plural = _("Файлы служебных записок")
        db_table = "memo_files"


class MemoAgreementModel(TimestampedModel):
    memo = models.ForeignKey(
        to=MemosModel,
        on_delete=models.CASCADE,
        related_name="agreements",
        verbose_name=_("Служебная записка"),
    )
    comment = models.TextField(blank=True, null=True, verbose_name=_("Комментарий"))
    stage = models.CharField(
        choices=MemoAgreementStageChoices.choices,
        blank=True,
        null=True,
        max_length=50,
        verbose_name=_("Этап согласования"),
    )
    decision = models.CharField(
        choices=MemoAgreementDecisionChoices.choices,
        blank=True,
        null=True,
        max_length=50,
        verbose_name=_("Решение по согласованию"),
    )
    employee = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.CASCADE,
        related_name="memo_agreements",
        verbose_name=_("Согласующий сотрудник"),
    )

    class Meta:
        verbose_name = _("Согласование служебной записки")
        verbose_name_plural = _("Согласования служебных записок")
        db_table = "memo_agreements"
        ordering = ("-created",)
