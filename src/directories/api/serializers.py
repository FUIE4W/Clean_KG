from rest_framework import serializers

from directories.models import CityModel


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = CityModel
        fields = ('id', 'name')
