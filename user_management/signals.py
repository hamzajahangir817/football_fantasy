from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from team_management.models import Team
from user_management.models import User
from player_management.models import Player

@receiver(post_save, sender=User)
def handle_user_team_and_players(sender, instance, created, **kwargs):
    """
    - On user creation → create team.
    - On user deactivation → deactivate team + players.
    """
    if created:
        # Create a team after user registration
        def create_team():
            Team.objects.create(user=instance, name=f"{instance.username}'s Team")
        transaction.on_commit(create_team)

    else:
        # Handle deactivation
        if not instance.is_active:
            # Deactivate team
            Team.objects.filter(user=instance).update(is_active=False)

            # Deactivate all players in that team
            Player.objects.filter(team__user=instance).update(is_active=False)