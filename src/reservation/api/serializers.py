from rest_framework import serializers

from companies.models import CompanyModel, CompanyNumbersModel
from employees.models import EmployeeModel
from reservation.models import ReservationModel, ReservationServiceModel
from users.api.serializers import AddressSerializer, ContactPersonSerializer


class CompanyNumbersSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNumbersModel
        fields = ("id", "phone_number")


class ReservationCompanySerializer(serializers.ModelSerializer):
    company_numbers = CompanyNumbersSerializer(many=True, read_only=True)

    class Meta:
        model = CompanyModel
        fields = ("id", "name", "slug", "logo", "phone", "company_numbers")


class ReservationServiceSerializer(serializers.ModelSerializer):
    service = serializers.SerializerMethodField()

    class Meta:
        model = ReservationServiceModel
        fields = (
            "id",
            "cleaning_area",
            "service",
            "unit",
            "price",
            "category_id",
            "discount_currency",
            "discount_percentage",
            "complexity_factor",
        )

    def get_service(self, obj):
        return {
            "name_ru": obj.service.service.name_ru,
            "name_ky": obj.service.service.name_ky,
            "name_en": obj.service.service.name_en,
            "slug": obj.service.service.slug,
            "description_ru": obj.service.service.description_ru,
            "description_ky": obj.service.service.description_ky,
            "description_en": obj.service.service.description_en,
        }


class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "company")


class ReservationSerializer(serializers.ModelSerializer):
    company = ReservationCompanySerializer()
    contact_person = ContactPersonSerializer()
    address = AddressSerializer()
    reservation_services = ReservationServiceSerializer(many=True)

    class Meta:
        model = ReservationModel
        fields = "__all__"


class ReservationEmployeeSerializer(serializers.ModelSerializer):
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeModel
        fields = ("id", "first_name", "last_name", "avatar", "is_favorite")

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False


class ReservationRetrieveSerializer(serializers.ModelSerializer):
    company = ReservationCompanySerializer()
    address = AddressSerializer()
    reservation_services = ReservationServiceSerializer(many=True)
    manager = ReservationEmployeeSerializer()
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
            "changes",
        )


class ReservationStageServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "date_time_of_cleaning", "regularity", "type_of_room")
        extra_kwargs = {
            "date_time_of_cleaning": {"required": True},
            "regularity": {"required": True},
            "type_of_room": {"required": True},
        }


class ReservationStageAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "address")
        extra_kwargs = {"address": {"required": True}}


class ReservationStageAdditionallySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "additional_information",
            "additionally",
            "payment_method",
            "acceptance",
            "agreement",
        )
        extra_kwargs = {
            "payment_method": {"required": True},
            "acceptance": {"required": True},
            "agreement": {"required": True},
        }


class ReservationRouteMovementSerializer(serializers.Serializer):
    pass


class ReservationServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationServiceModel
        fields = ("id", "service", "cleaning_area")


class ReservationServiceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationServiceModel
        fields = ("id", "service", "cleaning_area")


class ReservationStateChange(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "state")
        extra_kwargs = {"state": {"required": True}}
