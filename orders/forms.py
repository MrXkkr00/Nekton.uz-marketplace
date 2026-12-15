from django import forms

from core.regions import REGION_CHOICES
from core.ui_text import t
from customers.phone import normalize_phone


class CheckoutForm(forms.Form):
    full_name = forms.CharField(min_length=2, max_length=100)
    phone = forms.CharField(max_length=30)
    promo_code = forms.CharField(max_length=50, required=False)
    region = forms.ChoiceField(choices=REGION_CHOICES)
    address = forms.CharField(min_length=5, max_length=300)
    lat = forms.DecimalField(max_digits=9, decimal_places=6, required=False, min_value=-90, max_value=90)
    lon = forms.DecimalField(max_digits=9, decimal_places=6, required=False, min_value=-180, max_value=180)
    comment = forms.CharField(max_length=500, required=False)

    def clean_phone(self):
        try:
            return normalize_phone(self.cleaned_data["phone"])
        except ValueError:
            raise forms.ValidationError(t("Telefon raqami noto'g'ri"))

    def clean(self):
        data = super().clean()
        if (data.get("lat") is None) != (data.get("lon") is None):
            raise forms.ValidationError(t("Joylashuvni aniqlab bo'lmadi"))
        return data
