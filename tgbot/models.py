from django.db import models


class Broadcast(models.Model):
    """Advertisement / announcement sent by the bot to customers (replaces the old bot's //reklama)."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Qoralama"
        QUEUED = "queued", "Navbatda"
        SENDING = "sending", "Yuborilmoqda"
        DONE = "done", "Yuborildi"
        CANCELLED = "cancelled", "To'xtatildi"

    class Audience(models.TextChoices):
        ALL = "all", "Hamma mijozlar"
        UZ = "uz", "Faqat o'zbekcha"
        RU = "ru", "Faqat ruscha"
        EN = "en", "Faqat inglizcha"

    title = models.CharField("Nomi (faqat admin uchun)", max_length=120)
    text = models.TextField("Matn", max_length=1000,
                            help_text="Rasm bilan yuborilsa 1000 belgigacha. <b>qalin</b>, <i>kursiv</i> ishlatish mumkin.")
    image = models.ImageField("Rasm", upload_to="broadcasts/", blank=True, null=True)
    button_text = models.CharField("Tugma matni", max_length=40, blank=True, default="🛍 Do'konni ochish",
                                   help_text="Bo'sh qoldirilsa tugma bo'lmaydi")
    button_path = models.CharField("Tugma ochadigan sahifa", max_length=200, blank=True, default="/",
                                   help_text="Masalan / yoki /catalog/ yoki to'liq https:// havola")
    audience = models.CharField("Kimga", max_length=10, choices=Audience.choices, default=Audience.ALL)
    status = models.CharField("Holat", max_length=12, choices=Status.choices, default=Status.DRAFT)
    photo_file_id = models.CharField(max_length=200, blank=True, editable=False)
    last_customer_id = models.BigIntegerField(default=0, editable=False)
    sent_count = models.PositiveIntegerField("Yetkazildi", default=0)
    failed_count = models.PositiveIntegerField("Yetmadi", default=0)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)
    started_at = models.DateTimeField("Boshlangan", null=True, blank=True)
    finished_at = models.DateTimeField("Tugagan", null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Reklama xabari"
        verbose_name_plural = "Reklama xabarlari"

    def __str__(self):
        return self.title
