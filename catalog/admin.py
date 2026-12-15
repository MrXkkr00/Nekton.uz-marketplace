from django import forms
from django.contrib import admin, messages
from django.db.models import Count, Max, Min
from django.template.response import TemplateResponse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline

from .models import Category, Product, ProductImage, ProductVariant


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ["name_uz", "name_ru", "name_en", "position", "is_active", "product_count"]
    list_editable = ["position", "is_active"]
    search_fields = ["name_uz", "name_ru", "name_en"]
    readonly_fields = ["slug"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_product_count=Count("products"))

    @admin.display(description="Mahsulotlar", ordering="_product_count")
    def product_count(self, obj):
        return obj._product_count


class VariantInline(TabularInline):
    model = ProductVariant
    extra = 1
    fields = ["size", "price_usd", "is_available", "position"]


class ImageInline(TabularInline):
    model = ProductImage
    extra = 1
    fields = ["preview", "image", "is_main", "position"]
    readonly_fields = ["preview"]

    @admin.display(description="")
    def preview(self, obj):
        if obj.pk and obj.thumb:
            return format_html('<img src="{}" style="height:60px;border-radius:6px">', obj.thumb.url)
        return ""


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"
        widgets = {"color": forms.TextInput(attrs={"type": "color"})}


class CategoryChoiceForm(forms.Form):
    category = forms.ModelChoiceField(queryset=Category.objects.all(), label="Guruh")


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    form = ProductForm
    list_display = ["thumb", "name_uz", "category_list", "variant_count", "price_range", "is_active"]
    list_display_links = ["thumb", "name_uz"]
    list_filter = ["is_active", "categories"]
    search_fields = ["name_uz", "name_ru", "name_en"]
    filter_horizontal = ["categories"]
    readonly_fields = ["slug"]
    fields = ["name_uz", "name_ru", "name_en", "description_uz", "description_ru", "description_en", "categories", "color", "short_label",
              "is_active", "slug"]
    inlines = [VariantInline, ImageInline]
    actions = ["duplicate_products", "hide_products", "show_products", "add_to_category"]

    def get_queryset(self, request):
        return (
            super().get_queryset(request)
            .annotate(_variant_count=Count("variants", distinct=True),
                      _min=Min("variants__price_usd"), _max=Max("variants__price_usd"))
            .prefetch_related("categories", "images")
        )

    @admin.display(description="")
    def thumb(self, obj):
        img = obj.main_image()
        if img and img.thumb:
            return format_html('<img src="{}" style="height:40px;border-radius:6px">', img.thumb.url)
        color, label = obj.jar
        return format_html('<span style="display:inline-grid;place-items:center;width:40px;height:40px;border-radius:6px;'
                           'background:{};color:#fff;font-weight:700;font-size:12px">{}</span>', color, label)

    @admin.display(description="Guruhlar")
    def category_list(self, obj):
        names = [c.name_uz for c in obj.categories.all()]
        return ", ".join(names[:3]) + (f" +{len(names) - 3}" if len(names) > 3 else "")

    @admin.display(description="Turlar", ordering="_variant_count")
    def variant_count(self, obj):
        return obj._variant_count

    @admin.display(description="Narx ($)")
    def price_range(self, obj):
        if obj._min is None:
            return "—"
        return f"{obj._min:g}" if obj._min == obj._max else f"{obj._min:g} – {obj._max:g}"

    @admin.action(description="Nusxa olish")
    def duplicate_products(self, request, queryset):
        for p in queryset.prefetch_related("variants", "categories"):
            variants, cats = list(p.variants.all()), list(p.categories.all())
            copy = Product.objects.create(
                name_uz=f"{p.name_uz} (nusxa)", name_ru=f"{p.name_ru} (копия)" if p.name_ru else "",
                name_en=f"{p.name_en} (copy)" if p.name_en else "", description_en=p.description_en,
                description_uz=p.description_uz, description_ru=p.description_ru, is_active=False,
            )
            copy.categories.set(cats)
            ProductVariant.objects.bulk_create([
                ProductVariant(product=copy, size=v.size, price_usd=v.price_usd,
                               is_available=v.is_available, position=v.position) for v in variants
            ])
        self.message_user(request, f"{queryset.count()} ta mahsulot nusxalandi (yashirin holatda).")

    @admin.action(description="Yashirish")
    def hide_products(self, request, queryset):
        n = queryset.update(is_active=False)
        self.message_user(request, f"{n} ta mahsulot yashirildi.")

    @admin.action(description="Ko'rsatish")
    def show_products(self, request, queryset):
        n = queryset.update(is_active=True)
        self.message_user(request, f"{n} ta mahsulot ko'rsatildi.")

    @admin.action(description="Guruhga qo'shish")
    def add_to_category(self, request, queryset):
        if "apply" in request.POST:
            form = CategoryChoiceForm(request.POST)
            if form.is_valid():
                category = form.cleaned_data["category"]
                category.products.add(*queryset)
                self.message_user(request, f"{queryset.count()} ta mahsulot «{category}» guruhiga qo'shildi.")
                return None
            self.message_user(request, "Guruh tanlanmadi.", level=messages.ERROR)
            return None
        return TemplateResponse(request, "admin/catalog/add_to_category.html", {
            **self.admin_site.each_context(request),
            "title": "Guruhga qo'shish",
            "form": CategoryChoiceForm(),
            "products": queryset,
            "action_checkbox_name": admin.helpers.ACTION_CHECKBOX_NAME,
            "opts": self.model._meta,
        })
