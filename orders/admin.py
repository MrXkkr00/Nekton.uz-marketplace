from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import PromoCode


@admin.register(PromoCode)
class PromoCodeAdmin(ModelAdmin):
    list_display = ["code", "percent", "is_active", "valid_until", "used_count"]
    list_editable = ["is_active"]
    search_fields = ["code"]
    readonly_fields = ["used_count"]
