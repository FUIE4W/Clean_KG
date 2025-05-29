from rest_framework import serializers

from companies.api.serializers import EmployeeSerializer
from companies.models import CounterPartyModel
from directories.api.serializers import ItemOfExpenditureSerializer
from memos.models import MemosModel, MemoFileModel


class MemosCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemosModel
        fields = (
            "id",
            "chain_of_agreement",
            "amount",
            "currency",
            "type_of_payment",
            "counter_party",
            "item_of_expenditure",
            "description",
            "payment_regularity",
            "order",
            "payment_term"
        )

    def validate_chain_of_agreement(self, data):
        request = self.context.get('request')
        employee = request.user.employees.first()
        if data.initiator != employee:
            raise serializers.ValidationError(
                "Вы не можете создавать с цепочкой согласования, инициированной другим сотрудником.")
        return data


class MemosUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemosModel
        fields = (
            "id",
            "chain_of_agreement",
            "amount",
            "currency",
            "type_of_payment",
            "counter_party",
            "item_of_expenditure",
            "description",
            "payment_regularity",
            "order",
            "payment_term"
        )

    def validate_chain_of_agreement(self, data):
        request = self.context.get('request')
        employee = request.user.employees.first()
        if data.initiator != employee:
            raise serializers.ValidationError(
                "Вы не можете создавать с цепочкой согласования, инициированной другим сотрудником.")
        return data


class MemosCounterPartySerializer(serializers.ModelSerializer):
    class Meta:
        model = CounterPartyModel
        fields = (
            "id",
            "organization_name",
            "first_name",
            "last_name",
            "patronymic",
        )


class MemosListSerializer(serializers.ModelSerializer):
    initiator = EmployeeSerializer()
    counter_party = MemosCounterPartySerializer()

    class Meta:
        model = MemosModel
        fields = ("id", "initiator", "counter_party", "amount", "status", "description")


class MemoFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoFileModel
        fields = ("id", "file")


class MemosDetailSerializer(serializers.ModelSerializer):
    initiator = EmployeeSerializer()
    counter_party = MemosCounterPartySerializer()
    item_of_expenditure = ItemOfExpenditureSerializer()
    files = MemoFileSerializer(many=True, read_only=True)

    class Meta:
        model = MemosModel
        fields = (
            "id",
            "created",
            "modified",
            "initiator",
            "counter_party",
            "order",
            "amount",
            "currency",
            "type_of_payment",
            "item_of_expenditure",
            "status",
            "description",
            "payment_regularity",
            "payment_term",
            "files"
        )


class MemoUploadMultipleFilesSerializer(serializers.Serializer):
    files = serializers.ListField(
        child=serializers.FileField(),
        allow_empty=False
    )

    def create(self, validated_data):
        memo_id = self.context["memo_id"]
        files = validated_data["files"]
        instances = [
            MemoFileModel.objects.create(file=file, memo_id=memo_id)
            for file in files
        ]
        return instances