from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from users.models import User
from users.tasks import send_phone_activation_code_task


class UserSerializer(serializers.ModelSerializer):
    remote_addr = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "telegram",
            "avatar",
            "remote_addr",
        )

    def get_remote_addr(self, obj):
        return self.context["request"].META["REMOTE_ADDR"]


class UserPhoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("phone", "first_name", "last_name")

    def create(self, validated_data):
        validated_data['is_active'] = False
        instance = super().create(validated_data)
        send_phone_activation_code_task.delay(instance.id)
        instance.save()
        return instance


class ResetActivateSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, phone):
        phone = phone.lower()
        try:
            user = User.objects.get(phone=phone, is_active=False)
        except User.DoesNotExist:
            raise serializers.ValidationError(_('Пользователь уже активирован'))
        send_phone_activation_code_task.delay(user.id)
        return phone
