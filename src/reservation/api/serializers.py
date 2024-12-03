from rest_framework import serializers

from reservation.models import ReservationModel


class ReservationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = ("id", "company")


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReservationModel
        fields = "__all__"
