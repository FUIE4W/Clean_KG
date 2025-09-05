from django.db import IntegrityError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from taggit.serializers import TaggitSerializer, TagListSerializerField

from chain_of_agreement.models import ChainOfAgreementModel, ChainOfAgreementStageModel
from companies.models import (
    CompanyModel,
    CompanyNumbersModel,
    CompanyServiceModel,
    CompanySettingModel,
    CounterPartyModel,
    FaqModel,
    GalleryModel,
    SocialNetworkModel,
    WorkingHoursModel,
)
from directories.api.serializers import CitySerializer, ServiceSerializer, TypeOfRoomSerializer
from directories.models import CategoryModel
from employees.choices import EmployeeRoleChoices
from employees.models import EmployeeModel
from orders.choices import OrderStatusChoices
from orders.models import OrderModel
from reservation.choices import ReservationStatusChoices
from reservation.models import ReservationModel, ReservationServiceModel
from reviews.models import ReviewModel
from users.api.serializers import AddressSerializer
from users.models import AddressModel, ContactPersonModel, User


class CompanyNumbersSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNumbersModel
        fields = ("id", "phone_number")

    def create(self, validated_data):
        try:
            return CompanyNumbersModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(_("Номер компании уже существует."))


class CompanySettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanySettingModel
        fields = (
            "is_leads",
            "is_orders",
            "is_employees",
            "is_company",
            "is_widgets",
            "is_counterparties",
            "is_memos",
            "is_tasks",
            "is_settings",
        )


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()
    services = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()
    company_numbers = serializers.SerializerMethodField()
    city = CitySerializer()
    settings = CompanySettingSerializer()
    avg_rating = serializers.FloatField(read_only=True)
    reviews_count = serializers.IntegerField(read_only=True)
    orders_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = CompanyModel
        fields = "__all__"

    def get_services(self, obj):
        service = obj.services.all().order_by("-id")[:6]
        service_instances = [cs.service for cs in service if cs.service is not None]
        return ServiceSerializer(service_instances, many=True).data

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False

    def get_company_numbers(self, obj):
        if obj.certified_company:
            return CompanyNumbersSerializer(instance=obj.company_numbers, many=True).data
        return []


class CompanyUpdateSerializer(TaggitSerializer, serializers.ModelSerializer):
    equipment = TagListSerializerField()

    class Meta:
        model = CompanyModel
        fields = (
            "description_ru",
            "description_ky",
            "description_en",
            "website",
            "phone",
            "address",
            "email",
            "logo",
            "background_photo",
            "latitude",
            "longitude",
            "equipment",
            "city",
        )


class SocialNetworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialNetworkModel
        fields = ("id", "social_network", "link")


class GallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryModel
        fields = ("id", "before_photo", "after_photo")


class CompanyCreateServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyServiceModel
        fields = ("id", "service", "price", "typeof_rooms")

        def create(self, validated_data):
            try:
                return CompanyServiceModel.objects.create(**validated_data)
            except IntegrityError:
                raise serializers.ValidationError(
                    _("Услуга компании с такими значениями полей Компания и Услуга уже существует.")
                )


class CompanyUpdateServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyServiceModel
        fields = ("id", "unit", "price", "typeof_rooms")


class CompanyListServiceSerializer(serializers.ModelSerializer):
    service = ServiceSerializer()
    icon = serializers.ImageField(source="service.icon")
    typeof_rooms = TypeOfRoomSerializer(many=True)

    class Meta:
        model = CompanyServiceModel
        fields = ("id", "company", "service", "unit", "price", "typeof_rooms", "icon")


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")


class WorkingHoursCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")

    def validate(self, data):
        if data["end_time"] <= data["start_time"]:
            raise serializers.ValidationError(_("Укажите время окончания больше чем время начала"))
        return data

    def create(self, validated_data):
        try:
            return WorkingHoursModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(
                _("Рабочее время с таким значениями День уже существует.")
            )


class WorkingHoursUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "start_time", "end_time", "is_closed")

    def validate(self, data):
        if data["end_time"] <= data["start_time"]:
            raise serializers.ValidationError(_("Укажите время окончания больше чем время начала"))
        return data


class EmployeeSerializer(serializers.ModelSerializer):
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeModel
        fields = ("id", "first_name", "last_name", "avatar", "is_favorite")

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False


class CounterPartySerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description",
            "is_blacklisted",
            "blacklist_reason",
            "contact_person",
            "category",
            "first_name",
            "last_name",
            "patronymic",
            "work",
            "position",
            "main_area_activity",
        )


class CounterPartyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description",
            "contact_person",
            "category",
            "first_name",
            "last_name",
            "patronymic",
            "work",
            "position",
            "main_area_activity",
        )

    def create(self, validated_data):
        try:
            return CounterPartyModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(
                _("Контрагент с таким ИНН уже существует в этой компании.")
            )


class CounterPartyUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "type_counterparty",
            "inn",
            "organization_name",
            "phone",
            "field_activity",
            "description",
            "is_blacklisted",
            "blacklist_reason",
            "contact_person",
            "category",
            "first_name",
            "last_name",
            "patronymic",
            "work",
            "position",
            "main_area_activity",
        )

    def validate(self, data):
        if data.get("is_blacklisted") and not data.get("blacklist_reason"):
            raise serializers.ValidationError(
                {"blacklist_reason": "Необходимо указать причину для добавления в черный список."}
            )
        return data

    def validate_inn(self, value):
        request = self.context.get("request")
        company = self.instance.company if self.instance else None

        if not company and request:
            company = CompanyModel.objects.filter(owner=request.user).first()
            if not company:
                raise serializers.ValidationError("Компания не найдена для текущего пользователя.")

        if value and company:
            qs = CounterPartyModel.objects.filter(company=company, inn=value)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)

            if qs.exists():
                raise serializers.ValidationError(
                    {"inn": "Контрагент с таким ИНН уже существует в этой компании."}
                )

        return value


class CompanyCategorySerializer(serializers.ModelSerializer):
    typeof_rooms = serializers.StringRelatedField(many=True)

    class Meta:
        model = CategoryModel
        fields = (
            "id",
            "typeof_rooms",
            "name_ru",
            "name_ky",
            "name_en",
            "icon",
            "slug",
            "description_ru",
            "description_ky",
            "description_en",
        )


class FaqSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaqModel
        fields = (
            "id",
            "question_ru",
            "question_ky",
            "question_en",
            "answer_ru",
            "answer_ky",
            "answer_en",
        )


class CompanyReservationServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationServiceModel
        fields = (
            "id",
            "service",
            "cleaning_area",
            "discount_currency",
            "discount_percentage",
            "complexity_factor",
        )


class CompanyReservationListServiceSerializer(serializers.ModelSerializer):
    service = serializers.CharField(source="service_name")

    class Meta:
        model = ReservationServiceModel
        fields = ("id", "service")


class CompanyReservationListSerializer(serializers.ModelSerializer):
    reservation_services = CompanyReservationListServiceSerializer(many=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "date_time_of_cleaning",
            "reservation_services",
            "phones",
            "first_name",
            "last_name",
            "patronymic",
            "status",
            "price",
        )

    def get_status(self, obj):
        return obj.get_status_display()


class CompanyReservationServiceRetrieveSerializer(serializers.ModelSerializer):
    service_name = serializers.ReadOnlyField()
    unit = serializers.ReadOnlyField()
    price = serializers.ReadOnlyField()
    category_id = serializers.ReadOnlyField()
    service_slug = serializers.ReadOnlyField()

    class Meta:
        model = ReservationServiceModel
        fields = "__all__"


class ReservationCompanySerializer(serializers.ModelSerializer):
    company_numbers = CompanyNumbersSerializer(many=True, read_only=True)
    working_hours = WorkingHoursSerializer(many=True, read_only=True)

    class Meta:
        model = CompanyModel
        fields = (
            "id",
            "name",
            "slug",
            "logo",
            "phone",
            "company_numbers",
            "address",
            "working_hours",
            "description",
        )


class CompanyReservationRetrieveSerializer(serializers.ModelSerializer):
    company = ReservationCompanySerializer()
    address = AddressSerializer()
    reservation_services = CompanyReservationServiceRetrieveSerializer(many=True)
    manager = EmployeeSerializer()
    payment_method = serializers.CharField(source="get_payment_method_display")

    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "created",
            "modified",
            "company",
            "address",
            "reservation_services",
            "date_time_of_cleaning",
            "first_name",
            "last_name",
            "patronymic",
            "phones",
            "manager",
            "payment_method",
            "type_of_appeal",
            "order_type",
            "status",
            "regularity",
            "additional_information",
            "type_of_room",
            "type_of_room",
            "additionally",
            "acceptance",
            "agreement",
            "price",
        )


class CompanyReservationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "type_of_appeal",
            "order_type",
            "date_time_of_cleaning",
            "regularity",
            "payment_method",
            "additional_information",
            "type_of_room",
            "additionally",
            "first_name",
            "last_name",
            "patronymic",
            "email",
            "phones",
        )


class CompanyReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ()


class CompanyReservationRouteMovementSerializer:
    pass


class CompanyReservationServiceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationServiceModel
        fields = (
            "id",
            "service",
            "cleaning_area",
            "discount_currency",
            "discount_percentage",
            "complexity_factor",
        )


class CompanyReservationAddressUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddressModel
        fields = (
            "id",
            "city",
            "address",
            "house_number",
            "number_of_apartments",
            "entrance_number",
            "floor",
            "intercom_code",
            "additional_information",
        )


class CompanyReservationContactPersonUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactPersonModel
        fields = ("id", "first_name", "last_name", "middle_name", "contact_person", "phone")


class CompanyReservationClosedUnsuccessfullySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "closed_unsuccessfully_description")
        extra_kwargs = {"closed_unsuccessfully_description": {"required": True}}

    def save(self, **kwargs):
        instance = super().save(**kwargs)
        instance.status = ReservationStatusChoices.CLOSED_UNSUCCESSFULLY
        instance.save()
        return instance


class CompanyReservationManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "manager")
        extra_kwargs = {"manager": {"required": True}}


class CompanyReservationOrderListSerializer(serializers.ModelSerializer):
    reservation_services = CompanyReservationListServiceSerializer(many=True)

    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "date_time_of_cleaning",
            "reservation_services",
            "phones",
            "first_name",
            "last_name",
            "patronymic",
            "price",
        )


class CompanyOrderListSerializer(serializers.ModelSerializer):
    reservation = CompanyReservationOrderListSerializer()

    class Meta:
        model = OrderModel
        fields = ("id", "reservation", "status")


class CompanyOrderReviewUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "telegram",
            "avatar",
            "role",
            "patronymic",
            "inn",
            "date_of_birth",
            "whatsapp",
        )


class CompanyOrderReviewSerializer(serializers.ModelSerializer):
    user = CompanyOrderReviewUserSerializer()

    class Meta:
        model = ReviewModel
        fields = ("id", "user", "rating", "comment")


class CompanyOrderRetrieveSerializer(serializers.ModelSerializer):
    reservation = CompanyReservationRetrieveSerializer()
    foreman = EmployeeSerializer()
    performers = EmployeeSerializer(many=True)
    review = CompanyOrderReviewSerializer()

    class Meta:
        model = OrderModel
        fields = ("id", "reservation", "status", "foreman", "performers", "review")


class CompanyOrderUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderModel
        fields = ("id", "foreman", "performers")


class CompanyOrderRouteMovementSerializer:
    pass


class CompanyOrderClosedUnsuccessfullySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "closed_unsuccessfully_description")
        extra_kwargs = {"closed_unsuccessfully_description": {"required": True}}

    def save(self, **kwargs):
        instance = super().save(**kwargs)
        instance.status = OrderStatusChoices.CLOSED_UNSUCCESSFULLY
        instance.save()
        return instance


class ChainOfAgreementStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChainOfAgreementStageModel
        fields = ("id", "agreement_by", "amount")


class ChainOfAgreementCreateSerializer(serializers.ModelSerializer):
    chain_of_agreement_stages = ChainOfAgreementStageSerializer(many=True)

    class Meta:
        model = ChainOfAgreementModel
        fields = (
            "id",
            "name",
            "initiator",
            "familiarizer",
            "chain_of_agreement_stages",
            "accountant",
            "closed_by",
        )

    def validate_chain_of_agreement_stages(self, value):
        if len(value) == 1 and value[0].get("amount"):
            raise serializers.ValidationError(
                _("Нельзя указывать сумму, если только один этап согласования.")
            )
        if len(value) >= 2:
            for idx, stage in enumerate(value, start=1):
                if idx == 1 and stage.get("amount"):
                    raise serializers.ValidationError(
                        _(f"Нельзя указывать сумму для этапа №{idx}.")
                    )
                if idx == 2 and not stage.get("amount"):
                    raise serializers.ValidationError(
                        _(f"Необходимо указать сумму для этапа №{idx}, если этапов больше двух.")
                    )
        return value

    def validate_accountant(self, value):
        try:
            employee = EmployeeModel.objects.get(id=value.id)
        except EmployeeModel.DoesNotExist:
            raise serializers.ValidationError(_("Сотрудник не найден."))
        else:
            if employee.role != EmployeeRoleChoices.ACCOUNTANT:
                raise serializers.ValidationError(_("Выбранный сотрудник не является бухгалтером."))
        return value

    def create(self, validated_data):
        chain_of_agreement_stages_data = validated_data.pop("chain_of_agreement_stages")
        chain_of_agreement = ChainOfAgreementModel.objects.create(**validated_data)
        for idx, stage_data in enumerate(chain_of_agreement_stages_data, start=1):
            stage_data["order"] = idx
            ChainOfAgreementStageModel.objects.create(
                chain_of_agreement=chain_of_agreement, **stage_data
            )
        return chain_of_agreement


class ChainOfAgreementUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChainOfAgreementModel
        fields = (
            "id",
            "name",
            "initiator",
            "familiarizer",
            "accountant",
            "closed_by",
        )

    def validate_accountant(self, value):
        try:
            employee = EmployeeModel.objects.get(id=value.id)
        except EmployeeModel.DoesNotExist:
            raise serializers.ValidationError(_("Сотрудник не найден."))
        else:
            if employee.role != EmployeeRoleChoices.ACCOUNTANT:
                raise serializers.ValidationError(_("Выбранный сотрудник не является бухгалтером."))
        return value


class ChainOfAgreementListSerializer(serializers.ModelSerializer):
    participants = serializers.SerializerMethodField()

    class Meta:
        model = ChainOfAgreementModel
        fields = ("id", "name", "participants")

    def get_participants(self, obj):
        participants = []

        stages = obj.chain_of_agreement_stages.order_by("order")
        for stage in stages:
            if stage.agreement_by:
                participants.append(str(stage.agreement_by))

        if obj.accountant:
            participants.append(str(obj.accountant))

        if obj.closed_by:
            participants.append(str(obj.closed_by))

        return participants


class ChainOfAgreementStageRetrieveSerializer(serializers.ModelSerializer):
    agreement_by = EmployeeSerializer()

    class Meta:
        model = ChainOfAgreementStageModel
        fields = (
            "id",
            "agreement_by",
            "amount",
            "order",
        )


class ChainOfAgreementRetrieveSerializer(serializers.ModelSerializer):
    initiator = EmployeeSerializer()
    familiarizer = EmployeeSerializer()
    accountant = EmployeeSerializer()
    closed_by = EmployeeSerializer()
    chain_of_agreement_stages = ChainOfAgreementStageRetrieveSerializer(many=True)

    class Meta:
        model = ChainOfAgreementModel
        fields = (
            "id",
            "name",
            "initiator",
            "familiarizer",
            "accountant",
            "closed_by",
            "chain_of_agreement_stages",
        )


class ChainOfAgreementStageCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChainOfAgreementStageModel
        fields = ("id", "agreement_by", "amount")

    def validate(self, attrs):
        if self.instance is None:
            chain_of_agreement_id = (
                self.context["request"].parser_context["kwargs"].get("chain_of_agreement_id")
            )
            if chain_of_agreement_id:
                count_stages = ChainOfAgreementStageModel.objects.filter(
                    chain_of_agreement_id=chain_of_agreement_id
                ).count()
            if count_stages == 0 and attrs.get("amount"):
                raise serializers.ValidationError(
                    {"amount": _("Нельзя указывать сумму для первого этапа согласования.")}
                )
            if count_stages >= 1 and not attrs.get("amount"):
                raise serializers.ValidationError(
                    {"amount": _("Необходимо указать сумму, если этапов больше двух.")}
                )
        if self.instance and self.instance.order == 1 and attrs.get("amount"):
            raise serializers.ValidationError(
                {"amount": _("Нельзя указывать сумму для первого этапа согласования.")}
            )
        if (
            self.instance
            and self.instance.order == 2
            and not self.instance.amount
            and not attrs.get("amount")
        ):
            raise serializers.ValidationError(
                {"amount": _("Необходимо указать сумму для второго этапа согласования.")}
            )
        return super().validate(attrs)
