import pytest
from model_bakery import baker
from rest_framework import status

from store.models import Collection, Product


@pytest.mark.django_db
class TestProducts:
    def test_anyone_can_list_products_returns_200(self, api_client):
        baker.make(Product, _quantity=3)

        response = api_client.get('/store/products/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 3

    def test_if_user_is_anonymous_cannot_create_product_returns_401(self, api_client):
        response = api_client.post('/store/products/', {'title': 'a'})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_if_admin_creates_valid_product_returns_201(self, api_client, authenticate):
        authenticate(is_staff=True)
        collection = baker.make(Collection)

        response = api_client.post('/store/products/', {
            'title': 'Pen', 'slug': 'pen', 'description': 'A pen',
            'inventory': 5, 'unit_price': 10, 'collection': collection.id,
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'Pen'

    def test_can_add_review_to_product_returns_201(self, api_client):
        product = baker.make(Product)

        response = api_client.post(
            f'/store/products/{product.id}/reviews/',
            {'name': 'Ali', 'description': 'Nice'})

        assert response.status_code == status.HTTP_201_CREATED
