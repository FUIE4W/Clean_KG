from django.contrib import admin

from app.admin import ModelAdmin
from reviews.models import ReviewModel


class ReviewAdmin(ModelAdmin):
    list_display = ("id", "rating", "user")


admin.site.register(ReviewModel, ReviewAdmin)
