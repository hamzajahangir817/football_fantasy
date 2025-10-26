from django.db import models
from user_management.models import User
# Create your models here.

class Team(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="team",db_index=True)
    name = models.CharField(max_length=100, default="My Team",unique=True,db_index=True)
    league = models.CharField(max_length=100, blank=True, null=True)
    logo = models.ImageField(upload_to="team_logos/%Y/%m/%d/", blank=True, null=True)

    capital = models.DecimalField(max_digits=12, decimal_places=2, default=5000000.00)
    total_value = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.name)