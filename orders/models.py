from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.regions import REGION_CHOICES


class PromoCode(models.Model):
    code = models.CharField("Kod", max_length=50, unique=True)
    percent = models.PositiveSmallIntegerField(
        "Chegirma (%)", validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    is_active = models.BooleanField("Faol", default=True)
    valid_until = models.DateField("Amal qilish muddati", null=True, blank=True)
    used_count = models.PositiveIntegerField("Ishlatilgan", default=0)

    class Meta:
        verbose_name = "Promokod"
        verbose_name_plural = "Promokodlar"

    def __str__(self):
        return f"{self.code} ({self.percent}%)"

    def save(self, *args, **kwargs):
        self.code = (self.code or "").strip().upper()
        super().save(*args, **kwargs)

    def is_valid(self, today) -> bool:
        return self.is_active and (self.valid_until is None or self.valid_until >= today)


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", _("Yangi")
        CONFIRMED = "confirmed", _("Tasdiqlandi")
        SHIPPING = "shipping", _("Yo'lda")
        DELIVERED = "delivered", _("Yetkazildi")
        CANCELLED = "cancelled", _("Bekor qilindi")

    class Source(models.TextChoices):
        SITE = "site", _("Sayt")
        TELEGRAM = "telegram", _("Telegram")

    customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name="orders", verbose_name="Mijoz")
    full_name = models.CharField("Ism familiya", max_length=150)
    phone = models.CharField("Telefon", max_length=20)
    region = models.CharField("Viloyat", max_length=30, choices=REGION_CHOICES, blank=True)
    address = models.CharField("Manzil", max_length=300)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lon = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    comment = models.TextField("Izoh", blank=True)
    promo_code = models.CharField("Promokod", max_length=50, blank=True)
    discount_percent = models.PositiveSmallIntegerField("Chegirma (%)", default=0)
    subtotal_usd = models.DecimalField("Summa ($)", max_digits=12, decimal_places=2)
    total_usd = models.DecimalField("Jami ($)", max_digits=12, decimal_places=2)
    status = models.CharField("Holat", max_length=20, choices=Status.choices, default=Status.NEW)
    source = models.CharField("Manba", max_length=20, choices=Source.choices, default=Source.SITE)
    admin_note = models.TextField("Admin izohi", blank=True)
    telegram_notified = models.BooleanField("Guruhga yuborildi", default=False)
    created_at = models.DateTimeField("Sana", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"

    def __str__(self):
        return f"№{self.number}"

    @property
    def number(self) -> str:
        return f"{self.id:05d}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.SET_NULL)
    product_name = models.CharField("Mahsulot", max_length=200)
    size = models.CharField("Tur", max_length=20)
    quantity = models.PositiveIntegerField("Soni")
    price_usd = models.DecimalField("Narx ($)", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Pozitsiya"
        verbose_name_plural = "Pozitsiyalar"

    def __str__(self):
        return f"{self.product_name} {self.size} × {self.quantity}"

    @property
    def line_total(self):
        return self.price_usd * self.quantity
