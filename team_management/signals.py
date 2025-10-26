from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Team
from player_management.models import Player
from django.db import transaction

@receiver(post_save, sender=Team)
def create_team_players(sender, instance, created, **kwargs):
    """Automatically create 20 players when a team is created."""
    if created:
        with transaction.atomic():
            positions = {
                "goalkeeper": 2,
                "defender": 6,
                "midfielder": 6,
                "attacker": 6,
            }

            players = []
            for pos, count in positions.items():
                for i in range(1, count + 1):
                    players.append(
                        Player(
                            team=instance,
                            name=f"{pos.capitalize()} {i}",
                            position=pos,
                            value=1000000.00,
                        )
                    )

            Player.objects.bulk_create(players)

            # Update total value
            total_value = sum([p.value for p in players])
            instance.total_value = total_value
            instance.save(update_fields=["total_value"])