from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth import get_user_model
from team_management.models import Team
from player_management.models import Player
from decimal import Decimal

User = get_user_model()


class TeamDetailViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="teamuser@example.com", username="teamuser", password="testpass123"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.team = Team.objects.create(
            user=self.user,
            name="Test Team",
            league="Premier League",
        )

        self.url = reverse("my-team-management")

    def test_retrieve_team_detail(self):
        """Authenticated user should retrieve their team details including players."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()
        self.assertEqual(data["name"], self.team.name)
        self.assertEqual(data["league"], self.team.league)
        self.assertIn("players", data)

        # Ensure the signal created 20 players
        players = Player.objects.filter(team=self.team)
        self.assertEqual(players.count(), 20)
        self.assertEqual(len(data["players"]), 20)

        # Verify basic player fields
        player_fields = {"id", "name", "position", "value", "is_listed_for_sale", "sale_price"}
        self.assertTrue(player_fields.issubset(data["players"][0].keys()))

    def test_update_team_details(self):
        """User should be able to update editable fields only."""
        update_data = {
            "name": "Updated Team Name",
            "league": "Championship",
            "capital": "9999999.99",  # Should remain unchanged
            "total_value": "8888888.88",  # Should remain unchanged
        }

        response = self.client.put(self.url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.team.refresh_from_db()
        self.assertEqual(self.team.name, "Updated Team Name")
        self.assertEqual(self.team.league, "Championship")
        self.assertEqual(self.team.capital, Decimal("5000000.00"))  # Unchanged default
        self.assertEqual(
            self.team.total_value,
            Decimal("20000000.00"),  # 20 players × 1,000,000 each from signal
        )

    def test_unauthenticated_user_cannot_access(self):
        """Unauthenticated user should not be able to access the endpoint."""
        client = APIClient()  # No auth
        response = client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TeamSignalTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="signaluser@example.com", username="signaluser", password="pass123"
        )

    def test_players_auto_created_for_new_team(self):
        """Signal should automatically create 20 players when a new team is created."""
        team = Team.objects.create(
            user=self.user,
            name="Signal Team",
            league="La Liga",
        )

        players = Player.objects.filter(team=team)
        self.assertEqual(players.count(), 20, "Expected 20 players to be created automatically")

        positions = list(players.values_list("position", flat=True))
        self.assertEqual(positions.count("goalkeeper"), 2)
        self.assertEqual(positions.count("defender"), 6)
        self.assertEqual(positions.count("midfielder"), 6)
        self.assertEqual(positions.count("attacker"), 6)

        expected_total = Decimal("1000000.00") * 20
        team.refresh_from_db()
        self.assertEqual(team.total_value, expected_total)

    def test_no_duplicate_players_on_team_update(self):
        """Signal should not create duplicate players when an existing team is updated."""
        team = Team.objects.create(
            user=self.user,
            name="Update Test Team",
            league="Serie A",
        )

        self.assertEqual(Player.objects.filter(team=team).count(), 20)

        team.name = "Updated Team Name"
        team.save()

        self.assertEqual(Player.objects.filter(team=team).count(), 20)