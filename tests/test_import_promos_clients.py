from pathlib import Path

from django.core.management import call_command

from customers.models import Customer
from orders.models import PromoCode


FIX = Path(__file__).parent / "fixtures"
ARGS = (str(FIX / "promacod.xlsx"), str(FIX / "clients.xlsx"))


def test_import_promos_and_clients(db):
    call_command("import_promos_clients", *ARGS)
    assert PromoCode.objects.get(code="NEKTONUZBEKISTAN10").percent == 10
    # "+998901112233" and "998901112233": same person, one customer
    assert Customer.objects.filter(phone="+998901112233").count() == 1
    assert Customer.objects.count() == 2  # row with unusable phone is skipped
    n = Customer.objects.count()
    call_command("import_promos_clients", *ARGS)
    assert Customer.objects.count() == n and PromoCode.objects.count() == 1
