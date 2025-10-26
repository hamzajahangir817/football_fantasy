from rest_framework import serializers
from .models import Player
from django.db import transaction

class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = [
            "id", "name", "position", "value", 
            "is_listed_for_sale", "sale_price", 
            "is_active", "created_at", "updated_at"
        ]
        read_only_fields = ["id", "created_at", "updated_at", "value", "is_active"]

        
    def validate(self, data):
        """Ensure team does not exceed 20 active players."""
        team = self.context["request"].user.team
        active_players_count = team.players.filter(is_active=True).count()

        # If creating a new player
        if self.instance is None and active_players_count >= 20:
            raise serializers.ValidationError("A team cannot have more than 20 active players.")

        return data

    @transaction.atomic
    def create(self, validated_data):
        validated_data["team"] = self.context["request"].user.team
        return super().create(validated_data)