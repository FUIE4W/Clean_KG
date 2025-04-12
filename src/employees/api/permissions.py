from rest_framework.permissions import BasePermission

from companies.models import CompanyModel


class IsOwnerCompanyEmployee(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.owner == request.user

    def has_permission(self, request, view):
        return CompanyModel.objects.get(pk=view.kwargs['company_id']).owner == request.user
