from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.generics import get_object_or_404

from users.models import User, ActivationCode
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


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            'telegram',
            'avatar'
        )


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


class ActivationSerializer(serializers.Serializer):
    code = serializers.CharField()

    def validate(self, attrs):
        code = attrs.get('code')
        try:
            code_obj = ActivationCode.objects.get(code=code, verified=False)
        except ActivationCode.DoesNotExist:
            raise serializers.ValidationError({'code': _('Код не существует')})

        if not ActivationCode.objects.timeout(code=code):
            raise serializers.ValidationError(
                {'code': _("Код просрочен")})
        else:
            attrs['user'] = get_object_or_404(User, phone=code_obj.phone)
        code_obj.verified = True
        code_obj.save(update_fields=["verified"])
        return attrs

    def create(self, validated_data):
        user = validated_data.get('user')
        user.is_active = True
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, phone):
        phone = phone.lower()
        try:
            user = User.objects.get(phone=phone, is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError(_('Пользователь не найден'))
        send_phone_activation_code_task.delay(user.id)
        return phone
