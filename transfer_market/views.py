import random
from django.db import transaction
from rest_framework import generics, permissions, status,filters
from rest_framework.response import Response
from player_management.models import Player
from .models import PlayerTransaction
from .serializers import (
    PlayerMarketSerializer,
    ListForSaleSerializer,
    PlayerTransactionSerializer,
)
from django_filters.rest_framework import DjangoFilterBackend
from .filters import PlayerFilter,PlayerTransactionFilter
from django.core.cache import cache
from django.conf import settings
CACHE_TTL = getattr(settings, "CACHE_TTL", 300)



class MarketPlayerListView(generics.ListAPIView):
    """Public marketplace — view all players listed for sale."""
    serializer_class = PlayerMarketSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PlayerFilter
    search_fields = ["name", "team__name", "position"]
    ordering_fields = ["sale_price", "age", "value"]
    ordering = ["sale_price"]

    def get_queryset(self):
        cache_key = f"market_players_exclude_team_{self.request.user.team.id}"
        players = cache.get(cache_key)
        if not players:
            players = Player.objects.filter(is_listed_for_sale=True).exclude(team=self.request.user.team)
            cache.set(cache_key, players, CACHE_TTL)
        return players

class ListPlayerForSaleView(generics.UpdateAPIView):
    """List one of your own players for sale."""
    serializer_class = ListForSaleSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Player.objects.all()

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        player = self.get_object()
        if player.team != request.user.team:
            return Response({"error": "You can only list your own players."}, status=403)
        serializer = self.get_serializer(player, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        player.sale_price = serializer.validated_data["sale_price"]
        player.is_listed_for_sale = True
        player.save(update_fields=["sale_price", "is_listed_for_sale"])
        return Response({"message": f"{player.name} is now listed for sale at ${player.sale_price}"})


class PurchasePlayerView(generics.GenericAPIView):
    """Purchase a listed player from another team."""
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, player_id):
        try:
            buyer_team = request.user.team
            player = Player.objects.select_for_update().get(id=player_id, is_listed_for_sale=True)
            seller_team = player.team
            if seller_team == buyer_team:
                return Response(
                    {"error": "You cannot buy your own player."}, status=403
                )
            
            # Check if buyer has less than 20 active players
            active_players_count = Player.objects.filter(team=buyer_team, is_active=True).count()
            if active_players_count >= 20:
                return Response(
                    {"error": "Your team cannot have more than 20 active players."},
                    status=400,
                )

            # Check if buyer has enough funds
            if buyer_team.capital < player.sale_price:
                return Response(
                    {"error": "Insufficient capital to purchase this player."},
                    status=400,
                )

            transfer_price = player.sale_price
            previous_value = player.value
            buyer_team.capital -= transfer_price
            seller_team.capital += transfer_price

            # Random increase in player value (simulate performance boost)
            new_value = float(previous_value) * random.uniform(1.05, 1.20)
            player.team = buyer_team
            player.is_listed_for_sale = False
            player.sale_price = None
            player.value = new_value
            buyer_team.save(update_fields=["capital"])
            seller_team.save(update_fields=["capital"])
            player.save()
            PlayerTransaction.objects.create(
                player=player,
                seller_team=seller_team,
                buyer_team=buyer_team,
                transfer_price=transfer_price,
                previous_value=previous_value,
                new_value=new_value,
                is_active=False,
                created_by=request.user,
                remarks=f"{player.name} transferred from {seller_team.name} to {buyer_team.name}",
            )

            return Response(
                {"message": f"{player.name} successfully transferred to {buyer_team.name}"},
                status=status.HTTP_200_OK,
            )

        except Player.DoesNotExist:
            return Response(
                {"error": "Player not found or not for sale."}, status=404
            )
        
class AllTransactionHistoryView(generics.ListAPIView):
    """View all completed player transactions"""
    serializer_class = PlayerTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = PlayerTransactionFilter
    ordering_fields = ["transaction_date", "transfer_price"]

    def get_queryset(self):
        cache_key = "all_transactions"
        transactions = cache.get(cache_key)
        if not transactions:
            transactions = PlayerTransaction.objects.filter(is_active=False).select_related(
                "player", "seller_team", "buyer_team"
            ).order_by("-transaction_date")
            cache.set(cache_key, transactions, CACHE_TTL)
        return transactions


class SpecificTransactionHistoryView(generics.ListAPIView):
    """View transaction history related to the authenticated user's team."""
    serializer_class = PlayerTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = PlayerTransactionFilter
    ordering_fields = ["transaction_date", "transfer_price"]

    def get_queryset(self):
        team_id = self.request.user.team.id
        cache_key = f"user_{team_id}_transactions"
        transactions = cache.get(cache_key)
        if not transactions:
            transactions = (
                PlayerTransaction.objects.filter(is_active=False, buyer_team_id=team_id)
                | PlayerTransaction.objects.filter(is_active=False, seller_team_id=team_id)
            ).select_related("player", "buyer_team", "seller_team").order_by("-transaction_date")
            cache.set(cache_key, transactions, CACHE_TTL)
        return transactions
