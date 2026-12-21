import json

from django.conf import settings
from django.core.management.base import BaseCommand

from store.models import Collection, Product


class Command(BaseCommand):
    help = 'Creates 5 collections and 1000 products for performance testing'

    def handle(self, *args, **options):
        collections = [Collection.objects.create(title=f'Perf Collection {i}') for i in range(1, 6)]
        products = [
            Product(
                title=f'Perf Product {i}',
                slug=f'perf-product-{i}',
                description='Product for performance testing',
                unit_price=(i % 90) + 10,
                inventory=100,
                collection=collections[i % 5],
            )
            for i in range(1, 1001)
        ]
        Product.objects.bulk_create(products)

        first = Product.objects.order_by('id').filter(slug='perf-product-1').first().id
        last = Product.objects.order_by('-id').first().id
        ids = [c.id for c in collections]
        # locustfiles/browse_products.py reads this file, so you never copy numbers by hand
        ids_file = settings.BASE_DIR / 'locustfiles' / 'ids.json'
        ids_file.write_text(json.dumps({
            'collection_ids': ids, 'min_product_id': first, 'max_product_id': last}))
        self.stdout.write(self.style.SUCCESS('Done. Created 5 collections and 1000 products.'))
        self.stdout.write(f'Saved the ids for Locust in {ids_file}')
