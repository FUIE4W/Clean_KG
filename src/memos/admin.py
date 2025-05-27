from django.contrib import admin

from app.admin import ModelAdmin
from memos.models import MemosModel, MemoFileModel


class MemoFileInline(admin.TabularInline):
    model = MemoFileModel
    extra = 1


class MemosAdmin(ModelAdmin):
    inlines = [MemoFileInline]
    list_display = ("id", "company", "chain_of_agreement", "amount", "currency", "type_of_payment")
    list_filter = ("currency", "type_of_payment")


admin.site.register(MemosModel, MemosAdmin)
