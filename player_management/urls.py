from django.urls import path
from .views import PlayerListCreateView, PlayerDetailView

urlpatterns = [
    path("players/", PlayerListCreateView.as_view(), name="player-list"),
    path("players/<int:pk>/", PlayerDetailView.as_view(), name="player-detail"),
]