from rest_framework.permissions import BasePermission

from companies.models import CompanyModel


class IsOwnerMemosPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.is_employee(request.user) or obj.company.owner == request.user

    def has_permission(self, request, view) -> bool:
        company = CompanyModel.objects.get(pk=view.kwargs['company_id'])
        return company.is_employee(request.user) or company.owner == request.user


class IsOwnerMemoFilePermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.memo.company.is_employee(request.user) or obj.memo.company.owner == request.user

    def has_permission(self, request, view) -> bool:
        company = CompanyModel.objects.get(pk=view.kwargs['company_id'])
        return company.is_employee(request.user) or company.owner == request.user
