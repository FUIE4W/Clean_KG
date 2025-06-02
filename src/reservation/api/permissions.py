from rest_framework.permissions import BasePermission

from reservation.models import ReservationModel


class IsReservationPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.user == request.user


class IsReservationServicePermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.reservation.user == request.user

    def has_permission(self, request, view):
        return ReservationModel.objects.get(pk=view.kwargs["reservation_id"]).user == request.user
