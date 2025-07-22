from rest_framework.permissions import BasePermission

from companies.models import CompanyModel
from reservation.models import ReservationModel


class IsOwnerCompany(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return self.has_company_permission(request, obj.company)

    def has_permission(self, request, view):
        company = CompanyModel.objects.get(pk=view.kwargs["company_id"])
        return self.has_company_permission(request, company)

    def has_company_permission(self, request, company):
        if company.owner == request.user:
            return True

        if request.method == "GET":
            return company.employees.filter(user=request.user).exists()
        return False


class IsOwnerCompanyNumbers(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.owner == request.user

    def has_permission(self, request, view):
        try:
            return CompanyModel.objects.get(pk=view.kwargs["company_id"]).owner == request.user
        except CompanyModel.DoesNotExist:
            return False


class IsOwner(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.owner == request.user


class IsCompanyReservationServicePermission(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        return obj.reservation.company.owner == request.user

    def has_permission(self, request, view):
        return (
            ReservationModel.objects.get(pk=view.kwargs["reservation_id"]).company.owner
            == request.user
        )


class IsCompanyReservationAddressPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return (
            ReservationModel.objects.get(pk=view.kwargs["reservation_id"]).company.owner
            == request.user
        )


class IsOwnerCompanyOrderPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.reservation.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(pk=view.kwargs["company_id"]).owner == request.user


class IsOwnerCompanyChainOfAgreementPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(pk=view.kwargs["company_id"]).owner == request.user


class IsOwnerChainOfAgreementStagePermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.chain_of_agreement.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(id=view.kwargs["company_id"]).owner == request.user
