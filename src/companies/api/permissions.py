from rest_framework.permissions import BasePermission

from companies.models import CompanyModel
from reservation.models import ReservationModel


class IsOwnerCompany(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(pk=view.kwargs['company_id']).owner == request.user


class IsOwnerCompanyNumbers(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        if obj.company.certified_company is True:
            return True
        if obj.company.owner == request.user:
            return True

    def has_permission(self, request, view):
        try:
            return CompanyModel.objects.get(pk=view.kwargs['company_id'], certified_company=True).owner == request.user
        except CompanyModel.DoesNotExist:
            return False


class IsOwner(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.owner == request.user


class IsCompanyReservationServicePermission(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        return obj.reservation.company.owner == request.user

    def has_permission(self, request, view):
        return ReservationModel.objects.get(pk=view.kwargs['reservation_id']).company.owner == request.user


class IsCompanyReservationContactPersonPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return ReservationModel.objects.get(pk=view.kwargs['reservation_id']).company.owner == request.user


class IsCompanyReservationAddressPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return ReservationModel.objects.get(pk=view.kwargs['reservation_id']).company.owner == request.user


class IsOwnerCompanyOrderPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.reservation.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(pk=view.kwargs['company_id']).owner == request.user
