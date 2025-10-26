# Create your models here.
from django.db import models
from team_management.models import Team

class Player(models.Model):
    POSITION_CHOICES = [
        ("goalkeeper", "Goalkeeper"),
        ("defender", "Defender"),
        ("midfielder", "Midfielder"),
        ("attacker", "Attacker"),
    ]

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="players", db_index=True)
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=20, choices=POSITION_CHOICES,db_index=True)
    age = models.PositiveIntegerField(default=20)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, default=1000000.00)

    is_listed_for_sale = models.BooleanField(default=False)
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True,db_index=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name} ({self.position})"
