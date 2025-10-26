from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from player_management.models import Player
from team_management.models import Team
from django.db.models import Sum

@receiver(pre_save, sender=Player)
def store_old_team(sender, instance, **kwargs):
    """Store the old team before saving (detect transfers)."""
    if instance.pk:
        try:
            instance._old_team = Player.objects.get(pk=instance.pk).team
        except Player.DoesNotExist:
            instance._old_team = None
    else:
        instance._old_team = None


@receiver(post_save, sender=Player)
def update_team_value_on_save(sender, instance, **kwargs):
    """Recalculate team total value on save (handles transfers too)."""
    teams_to_update = [instance.team]

    # If player was transferred, update old team as well
    if hasattr(instance, "_old_team") and instance._old_team and instance._old_team != instance.team:
        teams_to_update.append(instance._old_team)

    for team in teams_to_update:
        total_value = (
            Player.objects.filter(team=team, is_active=True)
            .aggregate(total=Sum("value"))
            .get("total") or 0
        )
        team.total_value = total_value
        team.save(update_fields=["total_value"])


@receiver(post_delete, sender=Player)
def update_team_value_on_delete(sender, instance, **kwargs):
    """Recalculate team total value when a player is deleted."""
    team = instance.team
    total_value = (
        Player.objects.filter(team=team, is_active=True)
        .aggregate(total=Sum("value"))
        .get("total") or 0
    )
    team.total_value = total_value
    team.save(update_fields=["total_value"])