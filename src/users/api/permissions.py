from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    message_text = "not_permission_user"

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.user == request.user


class IsContactPersonPermission(BasePermission):
    message_text = "not_permission_user"

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.address.user == request.user
