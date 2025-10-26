import django_filters
from player_management.models import Player
from django.db.models import Q
from .models import PlayerTransaction


class PlayerFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="sale_price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="sale_price", lookup_expr="lte")
    position = django_filters.CharFilter(field_name="position", lookup_expr="iexact")
    team_name = django_filters.CharFilter(field_name="team__name", lookup_expr="icontains")

    class Meta:
        model = Player
        fields = ["position", "team_name", "min_price", "max_price"]

class PlayerTransactionFilter(django_filters.FilterSet):
    seller_team = django_filters.NumberFilter(field_name="seller_team_id")
    buyer_team = django_filters.NumberFilter(field_name="buyer_team_id")
    player = django_filters.NumberFilter(field_name="player_id")
    start_date = django_filters.DateFilter(field_name="transaction_date", lookup_expr="gte")
    end_date = django_filters.DateFilter(field_name="transaction_date", lookup_expr="lte")
    team = django_filters.NumberFilter(method="filter_team_involved")

    class Meta:
        model = PlayerTransaction
        fields = [
            "seller_team", "buyer_team", "player", "start_date", "end_date"
        ]

    def filter_team_involved(self, queryset, name, value):
        """Return transactions where team was either buyer or seller."""
        return queryset.filter(Q(seller_team_id=value) | Q(buyer_team_id=value))