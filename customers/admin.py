from django.contrib import admin, messages
from django.db.models import Count, Q, Sum
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from unfold.admin import ModelAdmin
from unfold.decorators import display

from orders.exports import customers_xlsx, xlsx_response
from .models import Customer
from .telegram_names import fill_names_from_telegram


class DataFilter(admin.SimpleListFilter):
    title = "Ma'lumoti"
    parameter_name = "data"

    def lookups(self, request, model_admin):
        return [("full", "Ism yoki telefoni bor"), ("empty", "Faqat bot obunachisi (ma'lumotsiz)")]

    def queryset(self, request, queryset):
        empty = Q(full_name="", username="") & (Q(phone__isnull=True) | Q(phone=""))
        if self.value() == "full":
            return queryset.exclude(empty)
        if self.value() == "empty":
            return queryset.filter(empty)
        return queryset


class LoginFilter(admin.SimpleListFilter):
    title = "Kirish usuli"
    parameter_name = "login"

    def lookups(self, request, model_admin):
        return [("tg", "Telegram"), ("pw", "Telefon + parol"), ("guest", "Mehmon (akkauntsiz)")]

    def queryset(self, request, queryset):
        if self.value() == "tg":
            return queryset.filter(telegram_id__isnull=False)
        if self.value() == "pw":
            return queryset.exclude(password="")
        if self.value() == "guest":
            return queryset.filter(telegram_id__isnull=True, password="")
        return queryset


@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ["customer_display", "phone_display", "telegram_display", "login_type", "order_count", "order_sum",
                    "bot_status", "created_at"]
    list_display_links = ["customer_display"]
    search_fields = ["full_name", "phone", "username", "telegram_id"]
    list_filter = [DataFilter, LoginFilter, "language", "bot_started", "bot_blocked"]
    list_per_page = 50
    list_filter_submit = True
    readonly_fields = ["telegram_id", "telegram_link", "has_password_display", "created_at", "orders_list",
                       "bot_started", "bot_blocked"]
    fieldsets = [
        ("Mijoz", {"fields": ["full_name", "phone", "language"]}),
        ("Telegram", {"fields": ["username", "telegram_id", "telegram_link", "bot_started", "bot_blocked"]}),
        ("Akkaunt", {"fields": ["has_password_display", "created_at"]}),
        ("Buyurtmalari", {"fields": ["orders_list"]}),
    ]
    actions = ["export_customers_xlsx", "fill_names_action"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_n=Count("orders"), _sum=Sum("orders__total_usd"))

    @display(description="Mijoz", header=True, ordering="full_name")
    def customer_display(self, obj):
        name = obj.full_name or (f"@{obj.username}" if obj.username else "")
        if not name:
            name = f"Telegram #{obj.telegram_id}" if obj.telegram_id else f"Mijoz #{obj.pk}"
        initials = "".join(p[0] for p in (obj.full_name or obj.username or "?").split()[:2]).upper()
        sub = f"@{obj.username}" if obj.username and obj.full_name else (
            "Ma'lumot yo'q · faqat botga obuna" if not (obj.full_name or obj.username or obj.phone) else "")
        return [name, sub, initials or "?"]

    @display(description="Telefon", ordering="phone", empty_value="—")
    def phone_display(self, obj):
        return obj.phone or None

    @display(description="Telegram", empty_value="—")
    def telegram_display(self, obj):
        if obj.username:
            return format_html('<a class="text-primary-600" href="https://t.me/{}" target="_blank">@{}</a>',
                               obj.username, obj.username)
        if obj.telegram_id:
            return format_html('<span class="text-base-500">ID {}</span>', obj.telegram_id)
        return None

    @display(description="Kirish", label={"Telegram": "info", "Parol": "primary", "Telegram + parol": "success",
                                         "Mehmon": "warning"})
    def login_type(self, obj):
        if obj.telegram_id and obj.password:
            return "Telegram + parol"
        if obj.telegram_id:
            return "Telegram"
        return "Parol" if obj.password else "Mehmon"

    @display(description="Bot", label={"Faol": "success", "Bloklagan": "danger", "—": "default"})
    def bot_status(self, obj):
        if not obj.telegram_id:
            return "—"
        return "Bloklagan" if obj.bot_blocked else "Faol"

    @display(description="Buyurtmalar", ordering="_n")
    def order_count(self, obj):
        return obj._n

    @display(description="Jami ($)", ordering="_sum")
    def order_sum(self, obj):
        return obj._sum or 0

    @admin.display(description="Saytga parol bilan kiradi", boolean=True)
    def has_password_display(self, obj):
        return obj.has_password

    @admin.display(description="Telegram'da ochish")
    def telegram_link(self, obj):
        if obj.username:
            return format_html('<a href="https://t.me/{}" target="_blank">t.me/{}</a>', obj.username, obj.username)
        if obj.telegram_id:
            return format_html('<a href="tg://user?id={}">Telegram ilovasida ochish</a>', obj.telegram_id)
        return "—"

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

    @admin.action(description="Ism va username'ni Telegram'dan olish")
    def fill_names_action(self, request, queryset):
        r = fill_names_from_telegram(queryset[:200])
        self.message_user(request, f"Yangilandi: {r['updated']} ta. O'zgarmadi: {r['unchanged']}. "
                                   f"Telegram bermadi (botni bloklagan yoki o'chirilgan): {r['failed']}.",
                          messages.SUCCESS if r["updated"] else messages.WARNING)
