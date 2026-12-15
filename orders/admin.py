from datetime import timedelta

from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline

from core.regions import region_label
from .exports import orders_xlsx, xlsx_response
from .models import Order, OrderItem, PromoCode
from .stats import summary
from .telegram import notify_new_order


@admin.register(PromoCode)
class PromoCodeAdmin(ModelAdmin):
    list_display = ["code", "percent", "is_active", "valid_until", "used_count"]
    list_editable = ["is_active"]
    search_fields = ["code"]
    readonly_fields = ["used_count"]


class OrderItemInline(TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = ["product_name", "size", "quantity", "price_usd", "line_total"]
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    @admin.display(description="Summa ($)")
    def line_total(self, obj):
        return obj.line_total


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ["number_display", "created_at", "full_name", "phone", "region", "total_usd", "status",
                    "source", "telegram_notified"]
    list_display_links = ["number_display", "full_name"]
    list_editable = ["status"]
    list_filter = ["status", ("created_at", admin.DateFieldListFilter), "region", "source", "telegram_notified"]
    search_fields = ["phone", "full_name", "id"]
    date_hierarchy = "created_at"
    inlines = [OrderItemInline]
    actions = ["resend_to_telegram", "export_orders_xlsx"]
    readonly_fields = ["customer", "full_name", "phone", "region", "address", "map_link", "comment", "promo_code",
                       "discount_percent", "subtotal_usd", "total_usd", "source", "telegram_notified", "created_at"]
    fieldsets = [
        (None, {"fields": ["status", "admin_note"]}),
        ("Mijoz", {"fields": ["customer", "full_name", "phone"]}),
        ("Yetkazish", {"fields": ["region", "address", "map_link", "comment"]}),
        ("Summa", {"fields": ["subtotal_usd", "promo_code", "discount_percent", "total_usd"]}),
        ("Boshqa", {"fields": ["source", "telegram_notified", "created_at"]}),
    ]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Raqam", ordering="id")
    def number_display(self, obj):
        return f"№{obj.number}"

    @admin.display(description="Lokatsiya")
    def map_link(self, obj):
        if obj.lat is None or obj.lon is None:
            return "—"
        return format_html(
            '{}, {} · <a href="https://maps.google.com/?q={},{}" target="_blank">Google</a> · '
            '<a href="https://yandex.uz/maps/?pt={},{}&z=17" target="_blank">Yandex</a>',
            obj.lat, obj.lon, obj.lat, obj.lon, obj.lon, obj.lat,
        )

    @admin.action(description="Telegram guruhga qayta yuborish")
    def resend_to_telegram(self, request, queryset):
        ok = sum(1 for o in queryset if notify_new_order(o.pk))
        self.message_user(request, f"{ok} / {queryset.count()} ta buyurtma guruhga yuborildi.")

    @admin.action(description="Excel'ga eksport")
    def export_orders_xlsx(self, request, queryset):
        return xlsx_response(orders_xlsx(queryset), "buyurtmalar.xlsx")


@staff_member_required
def stats_view(request):
    now = timezone.localtime()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = now + timedelta(minutes=1)
    periods = [("Bugun", today), ("Hafta (7 kun)", now - timedelta(days=7)), ("Oy (30 kun)", now - timedelta(days=30))]
    blocks = []
    for title, start in periods:
        s = summary(start, end)
        s["by_region"] = [(region_label(code, "uz"), n, total) for code, n, total in s["by_region"]]
        blocks.append((title, s))
    return render(request, "admin/orders/stats.html", {**admin.site.each_context(request), "title": "Statistika",
                                                      "blocks": blocks})
