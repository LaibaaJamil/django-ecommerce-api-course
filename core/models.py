from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Django's default User does not require a unique email. Here it is unique.
    email = models.EmailField(unique=True)
