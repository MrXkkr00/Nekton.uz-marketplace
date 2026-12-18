from django.db import transaction
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from orders.models import Order


@receiver(pre_save, sender=Order)
def _remember_status(sender, instance: Order, **kwargs):
    if instance.pk:
        instance._old_status = Order.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
    else:
        instance._old_status = None


@receiver(post_save, sender=Order)
def _status_changed(sender, instance: Order, created: bool, **kwargs):
    old = getattr(instance, "_old_status", None)
    if created or old is None or old == instance.status:
        return
    from .notify import notify_customer_status

    order_id = instance.pk
    transaction.on_commit(lambda: notify_customer_status(order_id))
