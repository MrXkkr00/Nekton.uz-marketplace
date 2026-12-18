from django.contrib import admin
from django.shortcuts import redirect
from unfold.admin import ModelAdmin

from .models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    fieldsets = [
        ("Kontaktlar", {"fields": ["phone", "telegram_username"]}),
        ("Sahifalar", {"fields": ["dealers_text_uz", "dealers_text_ru", "dealers_text_en", "about_text_uz", "about_text_ru", "about_text_en"]}),
        ("Banner", {"fields": ["banner_active", "banner_image", "banner_text_uz", "banner_text_ru", "banner_text_en", "banner_url"]}),
        ("Telegram", {"fields": ["telegram_group_id", "notify_customer_status", "notify_new_customers"]}),
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        SiteSettings.load()
        return redirect("admin:pages_sitesettings_change", 1)
