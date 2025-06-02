from rest_framework import serializers

from companies.api.serializers import CompanySerializer
from pages.models import MainPageModel


class MainPageSerializer(serializers.ModelSerializer):
    companies = CompanySerializer(many=True)

    class Meta:
        model = MainPageModel
        fields = "__all__"
