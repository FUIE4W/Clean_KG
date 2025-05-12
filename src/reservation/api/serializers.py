from rest_framework import serializers

from companies.models import CompanyModel
from reservation.models import ReservationModel, ReservationServiceModel
from users.api.serializers import ContactPersonSerializer, AddressSerializer


class ReservationCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyModel
        fields = ("id", "name", "slug", "logo")


class ReservationServiceSerializer(serializers.ModelSerializer):
    service = serializers.SerializerMethodField()

    class Meta:
        model = ReservationServiceModel
        fields = ("id", "cleaning_area", "service", "unit", "price", "category_id")

    def get_service(self, obj):
        return {
            "name_ru": obj.service.service.name_ru,
            "name_ky": obj.service.service.name_ky,
            "name_en": obj.service.service.name_en,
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


class ReservationStageServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "date_time_of_cleaning", "regularity", "type_of_room")
        extra_kwargs = {
            'date_time_of_cleaning': {'required': True},
            'regularity': {'required': True},
            'type_of_room': {'required': True},
        }


class ReservationStageContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "contact_person")
        extra_kwargs = {'contact_person': {'required': True}}


class ReservationStageAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "address")
        extra_kwargs = {'address': {'required': True}}


class ReservationStagePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "payment_method", "acceptance", "agreement")
        extra_kwargs = {
            'payment_method': {'required': True},
            'acceptance': {'required': True},
            'agreement': {'required': True},
        }


class ReservationStageAdditionallySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "additional_information", "additionally")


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
