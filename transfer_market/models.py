# Create your models here.
from django.db import models
from team_management.models import Team
from player_management.models import Player
from django.contrib.auth import get_user_model

User = get_user_model()

class PlayerTransaction(models.Model):
    player = models.ForeignKey(
        Player,
        on_delete=models.PROTECT,
        related_name="transactions",
        db_index=True  
    )
    seller_team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name="sales",
        db_index=True
    )
    buyer_team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name="purchases",
        db_index=True
    )

    transfer_price = models.DecimalField(max_digits=12, decimal_places=2)
    previous_value = models.DecimalField(max_digits=12, decimal_places=2)
    new_value = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True, db_index=True)

    transaction_date = models.DateTimeField(auto_now_add=True, db_index=True)
    remarks = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_index=True
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date"]

    def __str__(self):
        return f"{self.player.name} transferred from {self.seller_team.name} to {self.buyer_team.name}"
