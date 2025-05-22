from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel


class ChainOfAgreementModel(TimestampedModel):
    company = models.ForeignKey(
        to='companies.CompanyModel',
        on_delete=models.CASCADE,
        related_name='chain_of_agreements',
        verbose_name=_('Компания'))
    name = models.CharField(max_length=255, verbose_name=_("Название"))
    initiator = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.CASCADE,
        related_name="initiator_chain_of_agreements",
        verbose_name=_("Инициатор"),
    )
    familiarizer = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.SET_NULL,
        blank=True, null=True,
        related_name="familiarizer_chain_of_agreements",
        verbose_name=_("Ознакомитель"),
    )
    accountant = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.CASCADE,
        related_name="accountant_chain_of_agreements",
        verbose_name=_("Бухгалтер"),
    )
    closed_by = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.SET_NULL,
        blank=True, null=True,
        related_name="closed_chain_of_agreements",
        verbose_name=_("Закрывающие документы"),
    )

    class Meta:
        verbose_name = _("Цепочка согласования")
        verbose_name_plural = _("Цепочки согласования")
        db_table = "chain_of_agreements"

    def __str__(self):
        return self.name


class ChainOfAgreementStageModel(TimestampedModel):
    chain_of_agreement = models.ForeignKey(
        to=ChainOfAgreementModel,
        on_delete=models.CASCADE,
        related_name="chain_of_agreement_stages",
        verbose_name=_("Цепочка согласования"))
    agreement_by = models.ForeignKey(
        to="employees.EmployeeModel",
        on_delete=models.CASCADE,
        related_name="agreement_chain_of_agreements",
        verbose_name=_("Согласующий")
    )
    order = models.PositiveIntegerField(verbose_name=_("Порядок"), default=0)
    amount = models.DecimalField(verbose_name=_("Сумма"), max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        verbose_name = _("Этап цепочки согласования")
        verbose_name_plural = _("Этап цепочки согласования")
        db_table = "chain_of_agreement_stages"
