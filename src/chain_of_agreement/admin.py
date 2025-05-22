from django.contrib import admin

from app.admin import ModelAdmin
from chain_of_agreement.models import ChainOfAgreementModel, ChainOfAgreementStageModel


class ChainOfAgreementStageInline(admin.TabularInline):
    model = ChainOfAgreementStageModel
    extra = 1


class ChainOfAgreementAdmin(ModelAdmin):
    inlines = [ChainOfAgreementStageInline]
    list_display = ("id", "name", "initiator")
    search_fields = ("company__name", "name")
    list_filter = ("company__name",)


admin.site.register(ChainOfAgreementModel, ChainOfAgreementAdmin)
