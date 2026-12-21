import os

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from core.models import User
from store.models import (
    Collection, Customer, Order, OrderItem, Product, Promotion, Review)


class Command(BaseCommand):
    help = 'Creates sample collections, products, users, promotions, reviews, orders and a group for learning'

    def handle(self, *args, **options):
        self.seed_products()
        self.seed_promotions()
        self.seed_users()
        self.seed_reviews()
        self.seed_orders()
        self.seed_groups()
        self.stdout.write(self.style.SUCCESS('Seed data ready.'))

    def seed_products(self):
        if Product.objects.exists():
            return
        data = {
            'Beauty': ['Face Wash', 'Moisturizer', 'Lip Balm', 'Sunscreen'],
            'Grocery': ['Basmati Rice', 'Green Tea', 'Olive Oil', 'Honey'],
            'Stationary': ['Notebook', 'Gel Pen', 'Highlighter', 'Stapler'],
            'Pets': ['Dog Food', 'Cat Toy', 'Pet Shampoo'],
        }
        price = 5
        for title, products in data.items():
            collection = Collection.objects.create(title=title)
            for p in products:
                Product.objects.create(
                    title=p, slug=p.lower().replace(' ', '-'),
                    description=f'{p} - sample product', unit_price=price,
                    inventory=100, collection=collection)
                price += 3

    def seed_promotions(self):
        if Promotion.objects.exists():
            return
        promos = [Promotion.objects.create(description=d, discount=x) for d, x in
                  [('Summer Sale', 0.10), ('Eid Sale', 0.15), ('New Year Sale', 0.05)]]
        for i, product in enumerate(Product.objects.all()[:9]):
            product.promotions.add(promos[i % 3])

    def seed_users(self):
        people = [('ali', 'Ali', 'Khan', 'S'), ('sara', 'Sara', 'Ahmed', 'G'),
                  ('hamza', 'Hamza', 'Malik', 'B'), ('ayesha', 'Ayesha', 'Noor', 'S')]
        for username, first, last, membership in people:
            if User.objects.filter(username=username).exists():
                continue
            # When a User is created, a signal creates the Customer automatically
            user = User.objects.create_user(
                username=username, email=f'{username}@example.com',
                password=os.environ.get('SEED_PASSWORD', 'Test@12345'), first_name=first, last_name=last)
            Customer.objects.filter(user=user).update(
                phone='0300-1234567', membership=membership)
        # give the admin a name too, so the admin panel does not show an empty name
        User.objects.filter(is_superuser=True, first_name='').update(first_name='Admin', last_name='User')

    def seed_reviews(self):
        if Review.objects.exists():
            return
        texts = [('Ali', 'Very good product'), ('Sara', 'Quality is fine'),
                 ('Hamza', 'Worth the money'), ('Ayesha', 'Delivery was fast')]
        for i, product in enumerate(Product.objects.all()[:8]):
            name, text = texts[i % 4]
            Review.objects.create(product=product, name=name, description=text)

    def seed_orders(self):
        if Order.objects.exists():
            return
        products = list(Product.objects.all())
        statuses = ['P', 'C', 'F']
        for i, customer in enumerate(Customer.objects.exclude(user__is_superuser=True)):
            for j in range(2):
                order = Order.objects.create(
                    customer=customer, payment_status=statuses[(i + j) % 3])
                for k in range(2):
                    p = products[(i * 3 + j * 2 + k) % len(products)]
                    OrderItem.objects.create(
                        order=order, product=p, quantity=k + 1, unit_price=p.unit_price)

    def seed_groups(self):
        group, _ = Group.objects.get_or_create(name='Customer Support')
        perms = Permission.objects.filter(
            codename__in=['view_history', 'view_customer', 'view_order', 'cancel_order'])
        group.permissions.set(perms)
