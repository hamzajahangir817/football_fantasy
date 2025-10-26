from rest_framework import serializers
from .models import Team
from player_management.models import Player

class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ["id", "name", "position", "value", "is_listed_for_sale", "sale_price"]

class TeamDetailSerializer(serializers.ModelSerializer):
    players = PlayerSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = [
            "id",
            "name",
            "league",
            "logo",
            "capital",
            "total_value",
            "players",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["capital", "total_value", "created_at", "updated_at"]
