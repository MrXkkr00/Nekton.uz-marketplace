from django.contrib import admin
from django.db.models import Count, Sum
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from unfold.admin import ModelAdmin

from orders.exports import customers_xlsx, xlsx_response
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ["full_name", "phone", "username", "created_at", "order_count", "order_sum", "bot_started", "bot_blocked"]
    search_fields = ["full_name", "phone", "username"]
    list_filter = ["language", "bot_started", "bot_blocked"]
    readonly_fields = ["telegram_id", "has_password_display", "created_at", "orders_list", "bot_started", "bot_blocked"]
    fields = ["full_name", "phone", "username", "telegram_id", "has_password_display", "language", "bot_started", "bot_blocked", "created_at", "orders_list"]
    actions = ["export_customers_xlsx"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_n=Count("orders"), _sum=Sum("orders__total_usd"))

    @admin.display(description="Buyurtmalar", ordering="_n")
    def order_count(self, obj):
        return obj._n

    @admin.display(description="Jami ($)", ordering="_sum")
    def order_sum(self, obj):
        return obj._sum or 0

    @admin.display(description="Saytga parol bilan kiradi", boolean=True)
    def has_password_display(self, obj):
        return obj.has_password

    @admin.display(description="Buyurtmalari")
    def orders_list(self, obj):
        orders = obj.orders.all()[:50]
        if not orders:
            return "—"
        return format_html("<ul>{}</ul>", format_html_join(
            "", '<li><a href="{}">№{}</a> · {} · {} $ · {}</li>',
            ((reverse("admin:orders_order_change", args=[o.pk]), o.number, o.created_at.strftime("%d.%m.%Y"),
              o.total_usd, o.get_status_display()) for o in orders),
        ))

    @admin.action(description="Excel'ga eksport")
    def export_customers_xlsx(self, request, queryset):
        return xlsx_response(customers_xlsx(queryset), "mijozlar.xlsx")
