import json
from pathlib import Path
from random import choice, randint

from locust import HttpUser, between, task

# Run  python manage.py seed_perf_data  first. It saves the real ids in ids.json.
# If that file does not exist, these default numbers are used.
COLLECTION_IDS = [1, 2, 3, 4, 5]
MIN_PRODUCT_ID = 1
MAX_PRODUCT_ID = 1000

ids_file = Path(__file__).with_name('ids.json')
if ids_file.exists():
    ids = json.loads(ids_file.read_text())
    COLLECTION_IDS = ids['collection_ids']
    MIN_PRODUCT_ID = ids['min_product_id']
    MAX_PRODUCT_ID = ids['max_product_id']


class WebsiteUser(HttpUser):
    wait_time = between(1, 5)  # each fake user waits 1-5 seconds between actions

    @task(2)
    def view_products(self):
        collection_id = choice(COLLECTION_IDS)
        self.client.get(
            f'/store/products/?collection_id={collection_id}',
            name='/store/products')

    @task(4)
    def view_product(self):
        product_id = randint(MIN_PRODUCT_ID, MAX_PRODUCT_ID)
        self.client.get(
            f'/store/products/{product_id}/',
            name='/store/products/:id')

    @task(1)
    def add_to_cart(self):
        product_id = randint(MIN_PRODUCT_ID, MIN_PRODUCT_ID + 9)
        self.client.post(
            f'/store/carts/{self.cart_id}/items/',
            name='/store/carts/items',
            json={'product_id': product_id, 'quantity': 1})

    def on_start(self):
        # runs once for every fake user: create a cart
        response = self.client.post('/store/carts/')
        result = response.json()
        self.cart_id = result['id']
