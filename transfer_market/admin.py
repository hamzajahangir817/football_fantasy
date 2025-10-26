from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import PlayerTransaction

@admin.register(PlayerTransaction)
class PlayerTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "player",
        "seller_team",
        "buyer_team",
        "transfer_price",
        "is_active",
        "transaction_date",
    )
    list_filter = ("is_active", "transaction_date")
    search_fields = ("player__name", "seller_team__name", "buyer_team__name")
    readonly_fields = ("created_at", "updated_at", "transaction_date")