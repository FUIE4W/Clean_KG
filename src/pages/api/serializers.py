from rest_framework import serializers

from companies.api.serializers import CompanySerializer
from pages.models import MainPageModel, SoglasieModel, PrivacyPolicyModel


class MainPageSerializer(serializers.ModelSerializer):
    companies = CompanySerializer(many=True)

    class Meta:
        model = MainPageModel
        fields = "__all__"


class SoglasiePageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SoglasieModel
        fields = "__all__"


class PrivacyPolicyPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivacyPolicyModel
        fields = "__all__"
