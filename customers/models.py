from django.db import models


class Customer(models.Model):
    full_name = models.CharField("Ism familiya", max_length=150, blank=True)
    phone = models.CharField("Telefon", max_length=20, unique=True, null=True, blank=True)
    telegram_id = models.BigIntegerField("Telegram ID", unique=True, null=True, blank=True)
    username = models.CharField("Telegram username", max_length=100, blank=True)
    language = models.CharField("Til", max_length=2, default="uz", choices=[("uz", "O'zbekcha"), ("ru", "Русский"), ("en", "English")])
    bot_started = models.BooleanField("Botni ishga tushirgan", default=False,
                                      help_text="Bot bu mijozga xabar yubora oladi")
    bot_blocked = models.BooleanField("Botni bloklagan", default=False)
    created_at = models.DateTimeField("Ro'yxatdan o'tgan", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Mijoz"
        verbose_name_plural = "Mijozlar"

    def __str__(self):
        return self.full_name or self.phone or f"#{self.pk}"
