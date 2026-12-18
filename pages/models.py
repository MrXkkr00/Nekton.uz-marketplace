from django.db import models

from core.i18n import localized


class SiteSettings(models.Model):
    phone = models.CharField("Telefon", max_length=30, default="+998 99 880 64 46")
    telegram_username = models.CharField("Telegram (username, @ siz)", max_length=64, default="Nektonuzadminzakas")
    dealers_text_uz = models.TextField("Dillerlar matni (uz)", blank=True)
    dealers_text_ru = models.TextField("Dillerlar matni (ru)", blank=True)
    dealers_text_en = models.TextField("Dillerlar matni (en)", blank=True)
    about_text_uz = models.TextField("Biz haqimizda (uz)", blank=True)
    about_text_ru = models.TextField("Biz haqimizda (ru)", blank=True)
    about_text_en = models.TextField("Biz haqimizda (en)", blank=True)
    banner_active = models.BooleanField("Banner ko'rinsin", default=False)
    banner_image = models.ImageField("Banner rasmi", upload_to="banner/", blank=True, null=True)
    banner_text_uz = models.CharField("Banner matni (uz)", max_length=200, blank=True)
    banner_text_ru = models.CharField("Banner matni (ru)", max_length=200, blank=True)
    banner_text_en = models.CharField("Banner matni (en)", max_length=200, blank=True)
    banner_url = models.CharField("Banner havolasi", max_length=300, blank=True)
    telegram_group_id = models.CharField("Buyurtmalar guruhi ID", max_length=40, blank=True,
                                         help_text="Bo'sh bo'lsa TELEGRAM_GROUP_ID muhit o'zgaruvchisi ishlatiladi")
    notify_customer_status = models.BooleanField(
        "Mijozga buyurtma holatini Telegramda yuborish", default=True,
        help_text="Buyurtma qabul qilinganda va holati o'zgarganda mijozga bot orqali xabar boradi")
    notify_new_customers = models.BooleanField(
        "Yangi mijoz haqida guruhga xabar", default=True,
        help_text="Botni yoki saytni birinchi marta ochgan mijoz haqida buyurtmalar guruhiga qisqa xabar")

    class Meta:
        verbose_name = "Sayt sozlamalari"
        verbose_name_plural = "Sayt sozlamalari"

    def __str__(self):
        return "Sayt sozlamalari"

    def save(self, *args, **kwargs):
        self.pk = 1
        self.telegram_username = (self.telegram_username or "").strip().lstrip("@")
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "SiteSettings":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def phone_href(self) -> str:
        return "tel:+" + "".join(ch for ch in self.phone if ch.isdigit())

    @property
    def telegram_url(self) -> str:
        return f"https://t.me/{self.telegram_username}"

    @property
    def dealers_text(self):
        return localized(self, "dealers_text")

    @property
    def about_text(self):
        return localized(self, "about_text")

    @property
    def banner_text(self):
        return localized(self, "banner_text")
