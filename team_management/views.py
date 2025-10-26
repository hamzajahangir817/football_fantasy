from rest_framework import generics, permissions
from .serializers import TeamDetailSerializer

class TeamDetailView(generics.RetrieveUpdateAPIView):
    """View the authenticated user's team and its players."""
    serializer_class = TeamDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.team