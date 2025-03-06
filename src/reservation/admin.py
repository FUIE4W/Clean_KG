from django.contrib import admin
from django.contrib.admin import TabularInline

from app.admin import ModelAdmin
from reservation.models import ReservationModel, ReservationServiceModel


class ReservationServiceInline(TabularInline):
    model = ReservationServiceModel
    extra = 1


class ReservationAdmin(ModelAdmin):
    inlines = [ReservationServiceInline]
    list_display = (
        'id',
        'status',
        'company__name',
        'created',
        'type_of_room',

    )
    list_filter = (
        'status',
        'payment_method',
    )


admin.site.register(ReservationModel, ReservationAdmin)
