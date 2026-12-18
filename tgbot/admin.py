from django.contrib import admin, messages
from unfold.admin import ModelAdmin

from . import api
from .broadcast import process, recipients, send_one
from .models import Broadcast
from .notify import group_id


@admin.register(Broadcast)
class BroadcastAdmin(ModelAdmin):
    list_display = ["title", "audience", "status", "sent_count", "failed_count", "created_at", "finished_at"]
    list_filter = ["status", "audience"]
    readonly_fields = ["status", "sent_count", "failed_count", "recipient_count", "created_at", "started_at", "finished_at"]
    fieldsets = [
        (None, {"fields": ["title", "text", "image", "button_text", "button_path", "audience"]}),
        ("Natija", {"fields": ["status", "recipient_count", "sent_count", "failed_count", "created_at",
                               "started_at", "finished_at"]}),
    ]
    actions = ["send_test_to_group", "start_sending", "stop_sending"]

    @admin.display(description="Qabul qiluvchilar soni")
    def recipient_count(self, obj):
        return recipients(obj).count() if obj and obj.pk else "—"

    @admin.action(description="1) Sinov: buyurtmalar guruhiga yuborish")
    def send_test_to_group(self, request, queryset):
        chat = group_id()
        if not chat:
            self.message_user(request, "Buyurtmalar guruhi ID kiritilmagan (Sayt sozlamalari).", messages.ERROR)
            return
        for b in queryset:
            try:
                send_one(b, chat)
                self.message_user(request, f"«{b.title}» guruhga yuborildi. Ko'rinishini tekshiring.")
            except api.TelegramError as e:
                self.message_user(request, f"«{b.title}»: xato — {e.description[:200]}", messages.ERROR)

    @admin.action(description="2) Mijozlarga yuborishni boshlash")
    def start_sending(self, request, queryset):
        for b in queryset:
            if b.status in (Broadcast.Status.DONE, Broadcast.Status.SENDING):
                self.message_user(request, f"«{b.title}» allaqachon {b.get_status_display().lower()}.", messages.WARNING)
                continue
            b.status = Broadcast.Status.QUEUED
            b.save(update_fields=["status"])
            # First batch right away; cron (run_bot_tasks) continues every minute until done.
            process(b, budget_seconds=15)
            b.refresh_from_db()
            self.message_user(request, f"«{b.title}»: {b.sent_count} ta yuborildi, holat — {b.get_status_display()}. "
                                       "Qolganlari har daqiqada avtomatik yuboriladi.")

    @admin.action(description="Yuborishni to'xtatish")
    def stop_sending(self, request, queryset):
        n = queryset.filter(status__in=[Broadcast.Status.QUEUED, Broadcast.Status.SENDING]).update(
            status=Broadcast.Status.CANCELLED)
        self.message_user(request, f"{n} ta xabar to'xtatildi.")
