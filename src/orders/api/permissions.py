from rest_framework.permissions import BasePermission

from companies.models import CompanyModel


class IsReviewOrderUserPermission(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.user == request.user
