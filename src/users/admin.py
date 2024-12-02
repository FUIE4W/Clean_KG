from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from users.models import ActivationCode, AddressContactPersonModel, AddressModel, User, ContactPersonModel


class CustomUserAdmin(UserAdmin):
    list_display = ("phone", "first_name", "last_name", "is_active")
    fieldsets = (
        (None, {"fields": ["password"]}),
        (_("Personal info"), {"fields": ("phone", "first_name", "last_name", "email", "avatar")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                    "is_owner",
                    "is_executor",
                    "is_employee"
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
    list_display = ("id", "city", "address")
    inlines = [AddressContactPersonInline]

class ContactPersonAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "contact_person", "phone")
    

admin.site.register(User, CustomUserAdmin)
admin.site.register(ActivationCode, ActivationCodeAdmin)
admin.site.register(AddressModel, AddressAdmin)
admin.site.register(ContactPersonModel, ContactPersonAdmin )