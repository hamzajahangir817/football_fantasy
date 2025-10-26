from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from user_management.models import User
from team_management.models import Team
from player_management.models import Player

from player_management.views import PlayerListCreateView  # import your view

class PlayerManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="testuser", password="pass123")

        # ✅ Create a team for this user (this will auto-create 20 players via signal)
        self.team = Team.objects.create(name="Test FC", user=self.user)
        self.client.force_authenticate(user=self.user)

        self.list_url = reverse("player-list")
        self.player = self.team.players.first()
        self.detail_url = reverse("player-detail", args=[self.player.id])
        PlayerListCreateView.pagination_class = None
    # --------------------------
    # CRUD Tests
    # --------------------------
    def test_list_players(self):
        """User should see only their active players."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 20)  # auto-created players

    def test_retrieve_player(self):
        """Retrieve a player's details."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.player.id)

    def test_create_player_success(self):
        """User can create a new player if under 20-player limit."""
        # Deactivate one player first
        self.player.is_active = False
        self.player.save()

        payload = {"name": "New Midfielder", "position": "midfielder"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Player.objects.filter(name="New Midfielder").exists())

    def test_create_player_limit_reached(self):
        """Cannot create more than 20 active players."""
        payload = {"name": "Extra Player", "position": "defender"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("A team cannot have more than 20 active players.", str(response.data))

    def test_update_player(self):
        """Update a player's name."""
        response = self.client.patch(self.detail_url, {"name": "Updated Player"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.player.refresh_from_db()
        self.assertEqual(self.player.name, "Updated Player")

    def test_soft_delete_player(self):
        """Soft delete should mark player inactive."""
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, 204)
        self.player.refresh_from_db()
        self.assertFalse(self.player.is_active)

    # --------------------------
    # Signal Tests
    # --------------------------
    def test_team_value_updates_on_player_create(self):
        """Signal should update team total_value when player is added."""
        initial_value = Decimal(self.team.total_value)

        new_player = Player.objects.create(
            team=self.team, name="Signal Test", position="defender", value=Decimal("2000000.00")
        )
        self.team.refresh_from_db()

        self.assertEqual(
            Decimal(self.team.total_value),
            initial_value + Decimal("2000000.00"),
        )

    def test_team_value_updates_on_player_delete(self):
        """Signal should update team total_value when player is deleted."""
        player_value = Decimal(self.player.value)
        initial_value = Decimal(self.team.total_value)

        self.player.delete()
        self.team.refresh_from_db()

        self.assertEqual(
            Decimal(self.team.total_value),
            initial_value - player_value,
        )

    def test_team_value_updates_on_transfer(self):
        """When player moves to another team, both teams' values should update."""
        from decimal import Decimal

        player_value = Decimal("1000000.00")
        initial_team_value = Decimal(str(self.team.total_value))

        # Create a new user with unique email
        new_user = User.objects.create_user(
            username="newuser",
            email="newuser_transfer@example.com",
            password="pass123"
        )
        new_team = Team.objects.create(user=new_user, name="New Team Transfer")

        # Move player to the new team
        self.player.team = new_team
        self.player.save()

        # Refresh both teams
        self.team.refresh_from_db()
        new_team.refresh_from_db()

        # ✅ Adjusted expectations to account for auto-created players in new team
        expected_new_team_value = Decimal("20000000.00") + player_value  # existing 20 players + transferred player
        expected_old_team_value = initial_team_value - player_value

        self.assertEqual(self.team.total_value, expected_old_team_value)
        self.assertEqual(new_team.total_value, expected_new_team_value)