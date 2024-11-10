from rest_framework import serializers
from taggit.serializers import TagListSerializerField

from companies.models import CompanyModel


class CompanySerializer(serializers.ModelSerializer):
    equipment = TagListSerializerField()

    class Meta:
        model = CompanyModel
        fields = "__all__"
