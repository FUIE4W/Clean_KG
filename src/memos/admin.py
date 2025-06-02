from django.contrib import admin

from app.admin import ModelAdmin
from memos.models import MemoAgreementModel, MemoFileModel, MemosModel


class MemoFileInline(admin.TabularInline):
    model = MemoFileModel
    extra = 1


class MemoAgreementInline(admin.TabularInline):
    model = MemoAgreementModel
    readonly_fields = ["id", "created"]
    extra = 1


class MemosAdmin(ModelAdmin):
    inlines = [MemoFileInline, MemoAgreementInline]
    list_display = ("id", "company", "chain_of_agreement", "amount", "currency", "type_of_payment")
    list_filter = ("currency", "type_of_payment")


class MemoAgreementAdmin(ModelAdmin):
    list_display = ("id", "memo", "employee", "stage", "decision", "created")
    list_filter = ("stage", "decision")
    search_fields = ("memo__id", "employee__first_name", "employee__last_name")


admin.site.register(MemosModel, MemosAdmin)
admin.site.register(MemoAgreementModel, MemoAgreementAdmin)
