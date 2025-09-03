import os
from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _
from django_fsm import FSMField, transition

from app import settings
from app.models import TimestampedModel
from companies.choices import UnitChoices
from notifications.choices import NotificationStatusChoices
from notifications.models import NotificationModel
from orders.models import OrderModel
from reservation.choices import (
    ReservationPaymentMethodChoices,
    ReservationRegularityChoices,
    ReservationStateChoices,
    ReservationStatusChoices,
)
from reservation.utils import escape_markdown
from users.models import User


class ReservationModel(TimestampedModel):
    user = models.ForeignKey(
        to="users.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="reservations",
        verbose_name=_("Пользователь"),
    )
    company = models.ForeignKey(
        to="companies.CompanyModel",
        on_delete=models.CASCADE,
        related_name="reservations",
        verbose_name=_("Компания"),
    )
    state = FSMField(
        choices=ReservationStateChoices.choices,
        default=ReservationStateChoices.SERVICE,
        verbose_name=_("Состояние"),
    )
    type_of_appeal = models.ForeignKey(
        to="directories.TypeOfAppealModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
        verbose_name=_("Тип обращения"),
    )
    order_type = models.ForeignKey(
        to="directories.OrderTypeModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
        verbose_name=_("Тип заказа"),
    )
    status = models.CharField(
        max_length=50,
        choices=ReservationStatusChoices.choices,
        default=ReservationStatusChoices.DRAFT,
        verbose_name=_("Статус"),
    )
    date_time_of_cleaning = models.DateTimeField(
        blank=True, null=True, verbose_name=_("Дата и время уборки")
    )
    regularity = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        choices=ReservationRegularityChoices.choices,
        verbose_name=_("Регулярность"),
    )
    contact_person = models.ForeignKey(
        to="users.ContactPersonModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
        verbose_name=_("Контактное лицо"),
    )
    address = models.ForeignKey(
        to="users.AddressModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
        verbose_name=_("Адрес"),
    )
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        choices=ReservationPaymentMethodChoices.choices,
        verbose_name=_("Способ оплаты"),
    )
    additional_information = models.TextField(
        blank=True, null=True, verbose_name=_("Дополнительная информация")
    )
    type_of_room = models.ForeignKey(
        to="directories.TypeOfRoomModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
        verbose_name=_("Тип помещения"),
    )
    additionally = models.ManyToManyField(
        to="directories.ServicesAdditionalDetailsSelectionModel",
        blank=True,
        related_name="reservations",
        verbose_name=_("Дополнительно"),
    )
    acceptance = models.BooleanField(blank=True, null=True, verbose_name=_("Принятие"))
    agreement = models.BooleanField(blank=True, null=True, verbose_name=_("Согласие"))
    first_name = models.CharField(_("first name"), max_length=150, blank=True)
    last_name = models.CharField(_("last name"), max_length=150, blank=True)
    patronymic = models.CharField(verbose_name=_("Отчество"), max_length=255, blank=True, null=True)
    email = models.EmailField(_("email address"), blank=True, null=True)
    phones = models.JSONField(
        verbose_name=_("phone numbers"), default=list, help_text=_("List of phone numbers")
    )
    manager = models.ForeignKey(
        to="employees.EmployeeModel",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="manager_reservations",
        verbose_name=_("Менеджер"),
    )
    closed_unsuccessfully_description = models.TextField(
        blank=True, null=True, verbose_name=_("Причина закрытия")
    )
    changes = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_("История изменений"),
    )

    class Meta:
        verbose_name = _("Бронирование")
        verbose_name_plural = _("Бронирования")
        db_table = "reservation"

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new:
            if self.user:
                self.first_name = self.user.first_name
                self.last_name = self.user.last_name
                self.patronymic = self.user.patronymic
                self.email = self.user.email
                self.phones = [
                    {
                        "phone": self.user.phone,
                        "is_whatsapp": self.user.is_whatsapp,
                    }
                ]
                self.save()
        if not is_new:
            if self.phones and self.user is not None:
                User.objects.create_user(
                    phone=self.phones[0]["phone"],
                    email=self.email,
                    first_name=self.first_name,
                    last_name=self.last_name,
                )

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

    @transition(field=state, source="*", target=ReservationStatusChoices.TRANSFERRED_TO_ORDER)
    def transferred_to_order(self):
        self.status = ReservationStatusChoices.TRANSFERRED_TO_ORDER
        OrderModel.objects.create(reservation=self)

    @property
    def price(self):
        return self.calculate_price()

    def calculate_price(self):
        total_sum = 0
        if self.reservation_services.exists():
            for reservation_service in self.reservation_services.all():
                total_price = reservation_service.price * reservation_service.cleaning_area
                total_sum += total_price
                if reservation_service.discount_currency > 0:
                    discount = reservation_service.discount_currency
                    total_sum -= discount
                if reservation_service.discount_percentage > 0:
                    discount = (total_price * reservation_service.discount_percentage) / 100
                    total_sum -= discount
                if reservation_service.complexity_factor:
                    complexity_factor = Decimal(reservation_service.complexity_factor)
                    total_sum *= complexity_factor
        return total_sum

    def notification_create(self):
        template_path = os.path.join(
            settings.BASE_DIR, "templates", "reservation", "notification_template.md"
        )

        with open(template_path, "r", encoding="utf-8") as file:
            template = file.read()

        address_contact_person = self.address.address_contact_persons.first()
        if self.address and self.address.address_contact_persons.exists():
            address_contact_person = self.address.address_contact_persons.first()

        cleaning_datetime = (
            self.date_time_of_cleaning.strftime("%d.%m.%Y %H:%M")
            if self.date_time_of_cleaning
            else "Не указано"
        )

        client_full_name = f"{self.first_name} {self.last_name}".strip()
        if not client_full_name and self.user:
            client_full_name = self.user.get_full_name()

        client_phone = ""
        if self.phones and len(self.phones) > 0:
            client_phone = f"{self.phones[0].get('phone', '')}"
        elif self.user and self.user.phone:
            client_phone = f"{self.user.phone}"

        services_list = ""
        total_sum = 0
        if self.reservation_services.exists():
            emoji_numbers = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

            for index, reservation_service in enumerate(self.reservation_services.all(), start=1):
                total_price = reservation_service.price * reservation_service.cleaning_area
                total_sum += total_price

                emoji = emoji_numbers[index - 1] if index <= len(emoji_numbers) else f"{index}️⃣"

                services_list += f"""{emoji} *Услуга-{index}*  
        - Услуга: {reservation_service.service_name}, {reservation_service.price:.2f} сом/{dict(UnitChoices.choices).get(reservation_service.unit, reservation_service.unit)}  
        - Кол-во: {reservation_service.cleaning_area} {dict(UnitChoices.choices).get(reservation_service.unit, reservation_service.unit)}  
        - Всего: {total_price:.2f} сом  
        """

        additional_info = ""
        if self.additionally.exists() or self.additional_information:
            if self.additionally.exists():
                for additional in self.additionally.all():
                    additional_name = additional.name.strip()
                    additional_info += f"- {additional_name}  \n"

            if self.additional_information:
                additional_info += f"- {self.additional_information}  \n"

        message = template.format(
            reservation_id=self.id,
            company_name=self.company.name,
            cleaning_datetime=cleaning_datetime,
            client_name=client_full_name,
            client_phone=client_phone,
            address_city=(
                getattr(self.address.city, "name", "") if self.address and self.address.city else ""
            ),
            address_street=getattr(self.address, "address", "") if self.address else "",
            address_house=getattr(self.address, "house_number", "") if self.address else "",
            address_apartment=(
                getattr(self.address, "number_of_apartments", "") if self.address else ""
            ),
            address_entrance=getattr(self.address, "entrance_number", "") if self.address else "",
            address_floor=getattr(self.address, "floor", "") if self.address else "",
            address_intercom_code=(
                getattr(self.address, "intercom_code", "") if self.address else ""
            ),
            contact_person_name=(
                address_contact_person.get_full_name() if address_contact_person else "Не указано"
            ),
            contact_person_phone=(
                address_contact_person.phone
                if address_contact_person and address_contact_person.phone
                else "Не указано"
            ),
            contact_person_status=(
                address_contact_person.contact_person if address_contact_person else "Не указано"
            ),
            room_type=self.type_of_room.name if self.type_of_room else "Не указано",
            services_list=services_list,
            additional_info=additional_info,
            total_amount=f"{total_sum:.2f}",
        )

        NotificationModel.objects.create(
            user=self.company.owner,
            content=escape_markdown(message),
            status=NotificationStatusChoices.PENDING,
        )


class ReservationServiceModel(TimestampedModel):
    reservation = models.ForeignKey(
        to="reservation.ReservationModel",
        on_delete=models.CASCADE,
        related_name="reservation_services",
        verbose_name=_("Бронирование"),
    )
    service = models.ForeignKey(
        to="companies.CompanyServiceModel",
        on_delete=models.CASCADE,
        related_name="reservation_services",
        verbose_name=_("Услуга компании"),
    )
    cleaning_area = models.IntegerField(default=0, verbose_name=_("площадь уборки"))
    discount_currency = models.PositiveIntegerField(default=0, verbose_name=_("Скидка в валюте"))
    discount_percentage = models.PositiveIntegerField(
        default=0, verbose_name=_("Скидка в проценте")
    )
    complexity_factor = models.FloatField(
        blank=True, null=True, verbose_name=_("коэффициент сложности")
    )

    class Meta:
        verbose_name = _("Услуга бронирование")
        verbose_name_plural = _("Услуги бронирования")
        db_table = "reservation_services"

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

    @property
    def service_slug(self):
        return self.service.service.slug
