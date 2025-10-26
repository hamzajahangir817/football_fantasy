from rest_framework import serializers
from player_management.models import Player
from .models import PlayerTransaction


class PlayerMarketSerializer(serializers.ModelSerializer):
    """Serializer for listing and viewing players on the transfer market."""
    team_name = serializers.CharField(source="team.name", read_only=True)

    class Meta:
        model = Player
        fields = ["id", "name", "position", "value", "sale_price", "team_name"]


class ListForSaleSerializer(serializers.ModelSerializer):
    """Used when listing a player for sale."""
    class Meta:
        model = Player
        fields = ["sale_price"]

    def validate_sale_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Sale price must be greater than zero.")
        return value


class PlayerTransactionSerializer(serializers.ModelSerializer):
    """Serializer for viewing completed transactions."""

    player_name = serializers.CharField(source="player.name", read_only=True)
    seller_team_name = serializers.CharField(source="seller_team.name", read_only=True)
    buyer_team_name = serializers.CharField(source="buyer_team.name", read_only=True)
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True)

    class Meta:
        model = PlayerTransaction
        fields = [
            "id",
            "player_name",
            "seller_team_name",
            "buyer_team_name",
            "transfer_price",
            "previous_value",
            "new_value",
            "transaction_date",
            "remarks",
            "created_by_email",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "player_name",
            "seller_team_name",
            "buyer_team_name",
            "transaction_date",
            "created_by_email",
            "created_at",
            "updated_at",
            "is_active",
        ]