from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from store.models import Customer
from . import order_created


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_customer_for_new_user(sender, **kwargs):
    # Every time a new User is created, create their Customer profile too
    if kwargs['created']:
        Customer.objects.create(user=kwargs['instance'])


@receiver(order_created)
def on_order_created(sender, **kwargs):
    # Here you could send an email, update stock, and so on
    print('Order created:', kwargs['order'].id)
