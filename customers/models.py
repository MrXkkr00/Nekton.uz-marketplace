from django.contrib.auth.hashers import check_password, make_password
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
    password = models.CharField("Parol (shifrlangan)", max_length=128, blank=True, editable=False)
    created_at = models.DateTimeField("Ro'yxatdan o'tgan", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Mijoz"
        verbose_name_plural = "Mijozlar"

    @property
    def has_password(self) -> bool:
        return bool(self.password)

    def set_password(self, raw: str) -> None:
        self.password = make_password(raw)

    def check_password(self, raw: str) -> bool:
        return bool(self.password) and check_password(raw, self.password)

    def __str__(self):
        return self.full_name or self.phone or f"#{self.pk}"
