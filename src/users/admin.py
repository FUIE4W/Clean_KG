from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from users.models import (
    ActivationCode,
    AddressContactPersonModel,
    AddressModel,
    ContactPersonModel,
    User,
)


class CustomUserAdmin(UserAdmin):
    list_display = ("phone", "first_name", "last_name", "role", "is_active", "telegram")
    search_fields = ("phone", "first_name", "last_name")
    ordering = ("phone",)
    list_filter = ("is_active", "role", "groups")
    fieldsets = (
        (None, {"fields": ["password"]}),
        (
            _("Personal info"),
            {
                "fields": (
                    "phone",
                    "first_name",
                    "last_name",
                    "email",
                    "avatar",
                    "telegram",
                    "chat_id",
                    "role",
                )
            },
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )


class ActivationCodeAdmin(admin.ModelAdmin):
    list_display = ("phone", "code")


class AddressContactPersonInline(admin.TabularInline):
    model = AddressContactPersonModel
    extra = 1


class AddressAdmin(admin.ModelAdmin):
    list_display = ("id", "city", "address", "user")
    list_filter = ("user__contact_persons__first_name", "user__phone")
    inlines = [AddressContactPersonInline]


class ContactPersonAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "contact_person", "phone")
    list_filter = ("user__contact_persons__first_name", "user__phone")


admin.site.register(User, CustomUserAdmin)
admin.site.register(ActivationCode, ActivationCodeAdmin)
admin.site.register(AddressModel, AddressAdmin)
admin.site.register(ContactPersonModel, ContactPersonAdmin)
