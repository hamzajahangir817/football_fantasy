from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True,db_index=True)
    email = models.EmailField(unique=True,db_index=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # for createsuperuser

    phone = models.CharField(max_length=20, unique=True,blank=True, null=True,db_index=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    profile_image = models.ImageField(upload_to="profile_images/%Y/%m/%d/", blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.email