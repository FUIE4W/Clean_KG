from rest_framework.permissions import BasePermission


class IsOwnerCompanyEmployee(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.company.owner == request.user

    def has_permission(self, request, view):
        return request.user.companies.last()
