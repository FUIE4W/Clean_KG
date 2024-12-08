from rest_framework import serializers

from reservation.models import ReservationModel, ReservationServiceModel


class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "company")


class ReservationSerializer(serializers.ModelSerializer):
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
