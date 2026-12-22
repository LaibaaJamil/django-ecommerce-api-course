import pytest
from django.contrib.auth import get_user_model
from rest_framework import status


@pytest.mark.django_db
class TestAuthentication:
    def test_user_can_obtain_jwt_with_email(self, api_client):
        user = get_user_model().objects.create_user(
            username='shopper', email='shopper@example.com', password='Strong-pass-77')

        response = api_client.post('/auth/jwt/create/', {
            'username': user.email,
            'password': 'Strong-pass-77',
        })

        assert response.status_code == status.HTTP_200_OK
        assert response.data['access']

    def test_user_can_still_obtain_jwt_with_username(self, api_client):
        user = get_user_model().objects.create_user(
            username='shopper', email='shopper@example.com', password='Strong-pass-77')

        response = api_client.post('/auth/jwt/create/', {
            'username': user.username,
            'password': 'Strong-pass-77',
        })

        assert response.status_code == status.HTTP_200_OK
