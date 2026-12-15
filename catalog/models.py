from django.db import models
from django.utils.text import slugify

from core.i18n import localized
from .defaults import defaults_for
from .images import to_webp, webp_name

MAIN_MAX_SIDE = 1200
THUMB_MAX_SIDE = 400


def unique_slug(model, text: str, instance_pk=None) -> str:
    base = slugify(text.replace("'", "")) or "item"
    slug, n = base, 2
    qs = model.objects.exclude(pk=instance_pk)
    while qs.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


class VisibleQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(is_active=True)


class Category(models.Model):
    name_uz = models.CharField("Nomi (uz)", max_length=150)
    name_ru = models.CharField("Nomi (ru)", max_length=150, blank=True)
    name_en = models.CharField("Nomi (en)", max_length=150, blank=True)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    image = models.ImageField("Rasm", upload_to="categories/", blank=True, null=True)
    position = models.PositiveIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Faol", default=True)

    objects = VisibleQuerySet.as_manager()

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "Guruh"
        verbose_name_plural = "Guruhlar"

    def __str__(self):
        return self.name_uz

    @property
    def name(self) -> str:
        return localized(self, "name")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Category, self.name_uz, self.pk)
        super().save(*args, **kwargs)


class Product(models.Model):
    name_uz = models.CharField("Nomi (uz)", max_length=200)
    name_ru = models.CharField("Nomi (ru)", max_length=200, blank=True)
    name_en = models.CharField("Nomi (en)", max_length=200, blank=True)
    description_uz = models.TextField("Ta'rif (uz)", blank=True)
    description_ru = models.TextField("Ta'rif (ru)", blank=True)
    description_en = models.TextField("Ta'rif (en)", blank=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    import_key = models.CharField(max_length=200, unique=True, null=True, blank=True, editable=False)
    color = models.CharField("Rang", max_length=7, blank=True,
                             help_text="#RRGGBB. Rasm yo'q bo'lsa bankacha shu rangda chiziladi")
    short_label = models.CharField("Qisqa belgi", max_length=4, blank=True, help_text="Masalan: MSA, C+")
    is_active = models.BooleanField("Faol", default=True)
    categories = models.ManyToManyField(Category, related_name="products", blank=True, verbose_name="Guruhlar")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = VisibleQuerySet.as_manager()

    class Meta:
        ordering = ["name_uz", "id"]
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"

    def __str__(self):
        return self.name_uz

    @property
    def name(self) -> str:
        return localized(self, "name")

    @property
    def description(self) -> str:
        return localized(self, "description")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Product, self.name_uz, self.pk)
        if not self.color or not self.short_label:
            color, label = defaults_for(self.import_key, self.name_uz)
            self.color = self.color or color
            self.short_label = self.short_label or label
        super().save(*args, **kwargs)

    @property
    def jar(self) -> tuple[str, str]:
        color, label = defaults_for(self.import_key, self.name_uz)
        return self.color or color, self.short_label or label

    def min_price(self):
        # Works on prefetched variants without extra queries.
        prices = [v.price_usd for v in self.variants.all() if v.is_available]
        return min(prices) if prices else None

    def available_variants(self):
        return [v for v in self.variants.all() if v.is_available]

    def default_variant(self):
        """Cheapest available variant: what a one-tap "add to cart" on a card adds."""
        variants = self.available_variants()
        return min(variants, key=lambda v: v.price_usd) if variants else None

    def has_size_choice(self) -> bool:
        return len(self.available_variants()) > 1

    def main_image(self):
        images = list(self.images.all())
        for img in images:
            if img.is_main:
                return img
        return images[0] if images else None


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    size = models.CharField("Hajm", max_length=20)
    price_usd = models.DecimalField("Narx ($)", max_digits=10, decimal_places=2)
    is_available = models.BooleanField("Mavjud", default=True)
    position = models.PositiveIntegerField("Tartib", default=0)

    class Meta:
        ordering = ["position", "id"]
        unique_together = [("product", "size")]
        constraints = [models.CheckConstraint(condition=models.Q(price_usd__gt=0), name="variant_price_positive")]
        verbose_name = "Tur"
        verbose_name_plural = "Turlar"

    def __str__(self):
        return f"{self.product} {self.size}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("Rasm", upload_to="products/")
    thumb = models.ImageField(upload_to="products/thumbs/", blank=True, editable=False)
    is_main = models.BooleanField("Asosiy", default=False)
    position = models.PositiveIntegerField("Tartib", default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"

    def save(self, *args, **kwargs):
        name = self.image.name or ""
        if self.image and not name.endswith(".webp"):
            src = self.image.file
            thumb = to_webp(src, THUMB_MAX_SIDE)
            main = to_webp(src, MAIN_MAX_SIDE)
            self.image.save(webp_name(name), main, save=False)
            self.thumb.save(webp_name(name, "_thumb"), thumb, save=False)
        super().save(*args, **kwargs)
        if self.is_main:
            ProductImage.objects.filter(product=self.product, is_main=True).exclude(pk=self.pk).update(is_main=False)
