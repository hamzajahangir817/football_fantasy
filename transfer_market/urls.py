from django.urls import path
from .views import (
    ListPlayerForSaleView,
    MarketPlayerListView,
    PurchasePlayerView,
    AllTransactionHistoryView,
    SpecificTransactionHistoryView
)

urlpatterns = [
    path("list-player/<int:pk>/", ListPlayerForSaleView.as_view(), name="list-player"),
    path("available-players/", MarketPlayerListView.as_view(), name="available-players"),
    path("purchase-player/<int:player_id>/", PurchasePlayerView.as_view(), name="purchase-player"),
    path("retireve-all-transactions/",AllTransactionHistoryView.as_view(),name="retireve-all-transactions"),
    path("specific-user-transactions/",SpecificTransactionHistoryView.as_view(),name="specific-user-transactions")
]