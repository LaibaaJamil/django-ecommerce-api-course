import pytest
from django.contrib.auth import get_user_model
from model_bakery import baker
from rest_framework import status

from store.models import Cart, Order, Product


@pytest.mark.django_db
class TestCart:
    def test_anyone_can_create_a_cart_returns_201(self, api_client):
        response = api_client.post('/store/carts/')

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['id'] is not None

    def test_adding_the_same_product_twice_adds_the_quantity(self, api_client):
        product = baker.make(Product, unit_price=10)
        cart_id = api_client.post('/store/carts/').data['id']

        api_client.post(f'/store/carts/{cart_id}/items/', {'product_id': product.id, 'quantity': 2})
        response = api_client.post(f'/store/carts/{cart_id}/items/', {'product_id': product.id, 'quantity': 3})

        assert response.status_code == status.HTTP_201_CREATED
        cart = api_client.get(f'/store/carts/{cart_id}/').data
        assert cart['items'][0]['quantity'] == 5
        assert cart['total_price'] == 50

    def test_adding_an_unknown_product_returns_400(self, api_client):
        cart_id = api_client.post('/store/carts/').data['id']

        response = api_client.post(f'/store/carts/{cart_id}/items/', {'product_id': 999999, 'quantity': 1})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_update_and_delete_a_cart_item(self, api_client):
        product = baker.make(Product, unit_price=10)
        cart_id = api_client.post('/store/carts/').data['id']
        item_id = api_client.post(
            f'/store/carts/{cart_id}/items/', {'product_id': product.id, 'quantity': 1}).data['id']

        updated = api_client.patch(f'/store/carts/{cart_id}/items/{item_id}/', {'quantity': 7})
        deleted = api_client.delete(f'/store/carts/{cart_id}/items/{item_id}/')

        assert updated.status_code == status.HTTP_200_OK
        assert updated.data['quantity'] == 7
        assert deleted.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
class TestOrders:
    def test_anonymous_user_cannot_see_orders_returns_401(self, api_client):
        response = api_client.get('/store/orders/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_creating_an_order_empties_the_cart(self, api_client):
        user = baker.make(get_user_model())  # a signal creates the Customer for this user
        api_client.force_authenticate(user=user)
        product = baker.make(Product, unit_price=10)
        cart = baker.make(Cart)
        api_client.post(f'/store/carts/{cart.id}/items/', {'product_id': product.id, 'quantity': 2})

        response = api_client.post('/store/orders/', {'cart_id': str(cart.id)})

        assert response.status_code == status.HTTP_200_OK
        assert Order.objects.count() == 1
        assert Order.objects.first().items.count() == 1
        assert not Cart.objects.filter(pk=cart.id).exists()

    def test_an_empty_cart_cannot_become_an_order_returns_400(self, api_client):
        api_client.force_authenticate(user=baker.make(get_user_model()))
        cart = baker.make(Cart)

        response = api_client.post('/store/orders/', {'cart_id': str(cart.id)})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
