# Create your views here.
from django.db import transaction
from rest_framework import generics, permissions
from .models import Player
from .serializers import PlayerSerializer

class PlayerListCreateView(generics.ListCreateAPIView):
    """List all active players for a user's team or create new ones."""
    serializer_class = PlayerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Player.objects.filter(team=self.request.user.team, is_active=True)

    @transaction.atomic
    def perform_create(self, serializer):
        serializer.save(team=self.request.user.team)

class PlayerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or soft-delete a player (only if owned by the user)."""
    serializer_class = PlayerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Player.objects.filter(team=self.request.user.team)

    @transaction.atomic
    def perform_update(self, serializer):
        """Atomic update — ensures full rollback if any error occurs."""
        serializer.save()

    @transaction.atomic
    def perform_destroy(self, instance):
        """Soft delete (atomic rollback if something goes wrong)."""
        instance.is_active = False
        instance.save(update_fields=["is_active"])