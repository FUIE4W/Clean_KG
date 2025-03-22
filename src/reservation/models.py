from django.db import models
from django.utils.translation import gettext_lazy as _
from django_fsm import FSMField, transition
import re
from app.models import TimestampedModel
from companies.choices import UnitChoices
from notifications.choices import NotificationStatusChoices
from notifications.models import NotificationModel
from notifications.tasks import notification_task
from reservation.choices import (
    ReservationStateChoices,
    ReservationStatusChoices,
    ReservationRegularityChoices,
    ReservationPaymentMethodChoices,
)


class ReservationModel(TimestampedModel):
    user = models.ForeignKey(
        to='users.User',
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_("Пользователь")
    )
    company = models.ForeignKey(
        to='companies.CompanyModel',
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_("Компания")
    )
    state = FSMField(
        choices=ReservationStateChoices.choices,
        default=ReservationStateChoices.SERVICE,
        verbose_name=_("Состояние"))
    type_of_appeal = models.ForeignKey(
        to='directories.TypeOfAppealModel',
        blank=True, null=True,
        on_delete=models.SET_NULL,
        related_name='reservations',
        verbose_name=_("Тип обращения"))
    status = models.CharField(
        max_length=50,
        choices=ReservationStatusChoices.choices, default=ReservationStatusChoices.DRAFT, verbose_name=_("Статус"))
    date_time_of_cleaning = models.DateTimeField(blank=True, null=True, verbose_name=_("Дата и время уборки"))
    regularity = models.CharField(
        max_length=50,
        blank=True, null=True,
        choices=ReservationRegularityChoices.choices,
        verbose_name=_("Регулярность")
    )
    contact_person = models.ForeignKey(
        to='users.ContactPersonModel',
        blank=True, null=True,
        on_delete=models.SET_NULL,
        related_name='reservations',
        verbose_name=_("Контактное лицо"),
    )
    address = models.ForeignKey(
        to='users.AddressModel',
        blank=True, null=True,
        on_delete=models.SET_NULL,
        related_name='reservations',
        verbose_name=_("Адрес")
    )
    payment_method = models.CharField(
        max_length=50,
        blank=True, null=True,
        choices=ReservationPaymentMethodChoices.choices,
        verbose_name=_("Способ оплаты")
    )
    additional_information = models.TextField(blank=True, null=True, verbose_name=_("Дополнительная информация"))
    type_of_room = models.ForeignKey(
        to='directories.TypeOfRoomModel',
        blank=True, null=True,
        on_delete=models.SET_NULL,
        related_name='reservations',
        verbose_name=_("Тип помещения")
    )
    additionally = models.ManyToManyField(
        to='directories.ServicesAdditionalDetailsSelectionModel',
        blank=True,
        related_name='reservations',
        verbose_name=_("Дополнительно")
    )
    acceptance = models.BooleanField(blank=True, null=True, verbose_name=_("Принятие"))
    agreement = models.BooleanField(blank=True, null=True, verbose_name=_("Согласие"))

    class Meta:
        verbose_name = _("Бронирование")
        verbose_name_plural = _("Бронирования")
        db_table = 'reservation'

    @transition(
        field=state,
        source="*",
        target=ReservationStateChoices.SERVICE,
    )
    def service_send(self, **kwargs):
        pass

    @transition(
        field=state,
        source="*",
        target=ReservationStateChoices.ADDITIONALLY,
    )
    def additionally_send(self, **kwargs):
        self.status = ReservationStatusChoices.NEW_APPEAL
        self.notification_create()

    def notification_create(self):
        message = f"""
                Обращение №{self.id}

                Название компаний: {self.company.name}

                *Клиент*
                - Имя: _{self.user.get_full_name()}_
                - Телефон: _+{self.user.phone}_

                *Адрес*
                - _{self.address.full_address}_

                *Контактное лицо: {self.contact_person}*   
                - Имя: _{self.contact_person.first_name if self.contact_person else ''}_
                - Телефон: _{self.contact_person.phone if self.contact_person else ''}_

                *Объект уборки* 
                - {self.type_of_room.name}

                *Услуги*
                """
        total_sum = 0
        if self.reservation_services.exists():
            for index, reservation_service in enumerate(self.reservation_services.all(), start=1):
                total_price = reservation_service.price * reservation_service.cleaning_area
                total_sum += total_price

                message += f"""
                {index}. Услуга-{index}
                - Услуга: _{reservation_service.service_name}_, {reservation_service.price} сом/{dict(UnitChoices.choices).get(reservation_service.unit, reservation_service.unit)}
                - Кол-во: _{reservation_service.cleaning_area} {dict(UnitChoices.choices).get(reservation_service.unit, reservation_service.unit)}_
                - Всего: _{total_price}_ сом
                """

        if self.additionally.exists() or self.additional_information:
            message += f"""
                    _Дополнительно_
                    """

            if self.additionally.exists():
                for additional in self.additionally.all():
                    additional_name = additional.name.strip()
                    message += f"""
                    - {additional_name}
                    """


            if self.additional_information:
                message += f"""
                    - {self.additional_information}
                    """

        message += f"""
            - ВСЕГО: К оплате {total_sum} сом
                """


        NotificationModel.objects.create(
            user=self.company.owner,
            content=message,
            status=NotificationStatusChoices.PENDING
        )


class ReservationServiceModel(TimestampedModel):
    reservation = models.ForeignKey(
        to='reservation.ReservationModel',
        on_delete=models.CASCADE,
        related_name='reservation_services',
        verbose_name=_("Бронирование")
    )
    service = models.ForeignKey(
        to='companies.CompanyServiceModel',
        on_delete=models.CASCADE,
        related_name='reservation_services',
        verbose_name=_("Услуга компании")
    )
    cleaning_area = models.IntegerField(default=0, verbose_name=_("площадь уборки"))

    class Meta:
        verbose_name = _("Услуга бронирование")
        verbose_name_plural = _("Услуги бронирования")
        db_table = 'reservation_services'

    def __str__(self):
        return self.service.service.name

    @property
    def service_name(self):
        return self.service.service_name

    @property
    def unit(self):
        return self.service.unit

    @property
    def price(self):
        return self.service.price

    @property
    def category_id(self):
        return self.service.service.category_id