from rest_framework import serializers
from taggit.serializers import TagListSerializerField

from companies.models import CompanyModel, FaqModel


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()

    class Meta:
        model = CompanyModel
        fields = "__all__"


class FaqSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaqModel
        fields = ("id", "question", "answer")
