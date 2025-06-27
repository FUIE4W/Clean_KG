from rest_framework import serializers

from companies.api.serializers import EmployeeSerializer
from companies.models import CounterPartyModel
from directories.api.serializers import ItemOfExpenditureSerializer
from memos.choices import (
    MemoAgreementDecisionChoices,
    MemoAgreementStageChoices,
    MemosStatusChoices,
)
from memos.models import MemoAgreementModel, MemoFileModel, MemosModel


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
            "payment_term",
        )

    def validate_chain_of_agreement(self, data):
        request = self.context.get("request")
        employee = request.user.employees.first()
        if data.initiator != employee:
            raise serializers.ValidationError(
                "Вы не можете создавать с цепочкой согласования, инициированной другим сотрудником."
            )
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
            "payment_term",
        )

    def validate_chain_of_agreement(self, data):
        request = self.context.get("request")
        employee = request.user.employees.first()
        if data.initiator != employee:
            raise serializers.ValidationError(
                "Вы не можете редактировать с цепочкой согласования, инициированной другим сотрудником."
            )
        return data


class MemosRouteMovementSerializer:
    pass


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





class MemoFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoFileModel
        fields = ("id", "file")


class MemosListSerializer(serializers.ModelSerializer):
    initiator = EmployeeSerializer()
    counter_party = MemosCounterPartySerializer()
    files = MemoFileSerializer(many=True, read_only=True)

    class Meta:
        model = MemosModel
        fields = (
            "id",
            "initiator",
            "counter_party",
            "amount",
            "currency",
            "status",
            "description",
            "files",
        )


class MemoAgreementSerializer(serializers.ModelSerializer):
    is_decision = serializers.SerializerMethodField()
    employee = EmployeeSerializer()

    class Meta:
        model = MemoAgreementModel
        fields = (
            "id",
            "is_decision",
            "employee",
            "stage",
            "decision",
            "comment",
            "created",
            "modified",
        )

    def get_is_decision(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            return obj.employee == request.user.employees.first()
        return False


class MemosDetailSerializer(serializers.ModelSerializer):
    initiator = EmployeeSerializer()
    counter_party = MemosCounterPartySerializer()
    item_of_expenditure = ItemOfExpenditureSerializer()
    files = MemoFileSerializer(many=True, read_only=True)
    agreements = MemoAgreementSerializer(many=True, read_only=True)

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
            "files",
            "agreements",
        )


class MemoUploadMultipleFilesSerializer(serializers.Serializer):
    files = serializers.ListField(child=serializers.FileField(), allow_empty=False)

    def create(self, validated_data):
        memo_id = self.context["memo_id"]
        files = validated_data["files"]
        instances = [MemoFileModel.objects.create(file=file, memo_id=memo_id) for file in files]
        return instances


class DecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoAgreementModel
        fields = ("id", "decision", "comment")
        extra_kwargs = {"decision": {"required": True, "allow_null": False}}

    def validate(self, attrs):
        decision = attrs.get("decision")
        comment = attrs.get("comment", None)
        request = self.context.get("request")
        if self.instance.employee != request.user.employees.first():
            raise serializers.ValidationError(
                "Вы не можете принимать решение по этой служебной записке."
            )
        if self.instance.stage == MemoAgreementStageChoices.CREATED:
            raise serializers.ValidationError("Нельзя принимать решение на этапе создания.")
        if self.instance.stage == MemoAgreementStageChoices.AGREEMENT:
            if self.instance.decision == decision:
                raise serializers.ValidationError("Вы уже приняли это решение.")
            if self.instance.memo.status == MemosStatusChoices.AGREEMENT and decision not in [
                MemoAgreementDecisionChoices.SUBMIT_PAYMENT,
                MemoAgreementDecisionChoices.REJECT,
            ]:
                raise serializers.ValidationError(
                    "Нельзя принимать решение, если служебная записка не на этапе согласования."
                )
        if self.instance.stage == MemoAgreementStageChoices.FAMILIARIZATION:
            if self.instance.decision == decision:
                raise serializers.ValidationError("Вы уже приняли это решение.")
            if (
                self.instance.memo.status == MemosStatusChoices.AGREEMENT
                and decision != MemoAgreementDecisionChoices.FAMILIARIZATION
            ):
                raise serializers.ValidationError(
                    "Нельзя принимать решение, если служебная записка не на этапе ознакомления."
                )
        if self.instance.stage == MemoAgreementStageChoices.PAYMENT_CONFIRMATION:
            if self.instance.decision == decision:
                raise serializers.ValidationError("Вы уже приняли это решение.")
            if (
                self.instance.memo.status == MemosStatusChoices.TRANSFERRED_PAYMENT
                and decision != MemoAgreementDecisionChoices.CONFIRM_PAYMENT
            ):
                raise serializers.ValidationError(
                    "Нельзя принимать решение, если служебная записка не на этапе перевода платежа."
                )
        if self.instance.stage == MemoAgreementStageChoices.WAITING_DOCUMENTS:
            if self.instance.decision == decision:
                raise serializers.ValidationError("Вы уже приняли это решение.")
            if (
                self.instance.memo.status == MemosStatusChoices.WAITING_DOCUMENTS
                and decision != MemoAgreementDecisionChoices.GET_DOCUMENTS
            ):
                raise serializers.ValidationError(
                    "Нельзя принимать решение, если служебная записка не на этапе ожидания документов."
                )
        if decision == MemoAgreementDecisionChoices.REJECT and not comment:
            raise serializers.ValidationError(
                "Комментарий обязателен при отклонении служебной записки."
            )
        return attrs