from django.contrib import admin
from .models import Player

@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "team", "position", "value", "is_listed_for_sale", "sale_price", "created_at", "updated_at")
    list_filter = ("position", "is_listed_for_sale", "team")
    search_fields = ("name", "team__name", "nationality")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("id",)