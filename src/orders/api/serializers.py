from django.db import IntegrityError
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from companies.models import CompanyModel, CompanyNumbersModel, WorkingHoursModel
from employees.models import EmployeeModel
from orders.models import OrderModel
from reservation.models import ReservationModel, ReservationServiceModel
from reviews.models import ReviewModel
from users.api.serializers import AddressSerializer
from users.models import User


class UserReservationListServiceSerializer(serializers.ModelSerializer):
    service = serializers.CharField(source="service_name")

    class Meta:
        model = ReservationServiceModel
        fields = ("id", "service")


class UserReservationOrderListSerializer(serializers.ModelSerializer):
    reservation_services = UserReservationListServiceSerializer(many=True)

    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "date_time_of_cleaning",
            "reservation_services",
            "phones",
            "first_name",
            "last_name",
            "patronymic",
            "price",
        )


class UserOrderListSerializer(serializers.ModelSerializer):
    reservation = UserReservationOrderListSerializer()

    class Meta:
        model = OrderModel
        fields = ("id", "reservation", "status")


class UserNumbersSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyNumbersModel
        fields = ("id", "phone_number")

    def create(self, validated_data):
        try:
            return CompanyNumbersModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(_("Номер компании уже существует."))


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHoursModel
        fields = ("id", "day", "start_time", "end_time", "is_closed")


class ReservationUserSerializer(serializers.ModelSerializer):
    company_numbers = UserNumbersSerializer(many=True, read_only=True)
    working_hours = WorkingHoursSerializer(many=True, read_only=True)

    class Meta:
        model = CompanyModel
        fields = (
            "id",
            "name",
            "slug",
            "logo",
            "phone",
            "company_numbers",
            "address",
            "working_hours",
            "description",
        )


class UserReservationServiceRetrieveSerializer(serializers.ModelSerializer):
    service_name = serializers.ReadOnlyField()
    unit = serializers.ReadOnlyField()
    price = serializers.ReadOnlyField()
    category_id = serializers.ReadOnlyField()
    service_slug = serializers.ReadOnlyField()

    class Meta:
        model = ReservationServiceModel
        fields = "__all__"


class UserEmployeeSerializer(serializers.ModelSerializer):
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeModel
        fields = ("id", "first_name", "last_name", "avatar", "is_favorite")

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False


class UserReservationRetrieveSerializer(serializers.ModelSerializer):
    company = ReservationUserSerializer()
    address = AddressSerializer()
    reservation_services = UserReservationServiceRetrieveSerializer(many=True)
    manager = UserEmployeeSerializer()
    payment_method = serializers.CharField(source="get_payment_method_display")

    class Meta:
        model = ReservationModel
        fields = (
            "id",
            "created",
            "modified",
            "company",
            "address",
            "reservation_services",
            "date_time_of_cleaning",
            "first_name",
            "last_name",
            "patronymic",
            "phones",
            "manager",
            "payment_method",
            "type_of_appeal",
            "order_type",
            "status",
            "regularity",
            "additional_information",
            "type_of_room",
            "type_of_room",
            "additionally",
            "acceptance",
            "agreement",
            "price",
        )


class UserOrderReviewUserSerializer(serializers.ModelSerializer):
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
            "role",
            "patronymic",
            "inn",
            "date_of_birth",
            "whatsapp",
        )


class UserOrderReviewSerializer(serializers.ModelSerializer):
    user = UserOrderReviewUserSerializer()

    class Meta:
        model = ReviewModel
        fields = ("id", "user", "rating", "comment")


class UserOrderRetrieveSerializer(serializers.ModelSerializer):
    reservation = UserReservationRetrieveSerializer()
    foreman = UserEmployeeSerializer()
    performers = UserEmployeeSerializer(many=True)
    review = UserOrderReviewSerializer()

    class Meta:
        model = OrderModel
        fields = ("id", "reservation", "status", "foreman", "performers", "review")


class ReviewOrderUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewModel
        fields = ("id", "rating", "comment")

    def validate(self, attrs):
        request = self.context.get("request")
        order_id = self.context.get("order_id")

        belong = OrderModel.objects.filter(
            id=order_id, reservation__user_id=request.user.id
        ).exists()
        if not belong:
            raise serializers.ValidationError("You do not have permission to create this order.")

        return attrs

    def create(self, validated_data):
        try:
            return ReviewModel.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(_("Отзыв с таким Заказ уже существует."))
