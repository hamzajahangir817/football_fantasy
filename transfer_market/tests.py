from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from user_management.models import User
from team_management.models import Team
from player_management.models import Player
from transfer_market.models import PlayerTransaction


class TransferMarketTests(APITestCase):
    def setUp(self):
        # Create users
        self.user1 = User.objects.create_user(
            username="user1", email="user1@example.com", password="password123"
        )
        self.user2 = User.objects.create_user(
            username="user2", email="user2@example.com", password="password123"
        )

        # Create teams
        self.team1 = Team.objects.create(user=self.user1, name="Team 1", capital=5000000)
        self.team2 = Team.objects.create(user=self.user2, name="Team 2", capital=3000000)

        # Create a player
        self.player = Player.objects.create(
            name="Player 1",
            position="attacker",
            team=self.team1,
            value=1000000,
            is_listed_for_sale=True,
            sale_price=800000,
        )

        # Authenticate client with user1
        self.client.force_authenticate(user=self.user1)

    def test_list_player_for_sale_success(self):
        url = reverse("list-player", kwargs={"pk": self.player.id})
  # no pk in URL
        payload = {
            "player_id": self.player.id,
            "sale_price": 1200000
        }
        response = self.client.patch(url, payload, format="json")
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

    def test_list_player_for_sale_invalid_price(self):
        url = reverse("list-player", kwargs={"pk": self.player.id})

        payload = {
            "player_id": self.player.id,
            "sale_price": -5000  # invalid price
        }
        response = self.client.patch(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_player_for_sale_other_team(self):
        # Create another user and team
        other_user = User.objects.create_user(username="otheruser", password="password")
        other_team = Team.objects.create(name="Other Team", user=other_user)

        # Assign player to the other team
        self.player.team = other_team
        self.player.save()

        # Login as self.user (original owner)
        self.client.force_authenticate(user=self.user1)

        # Prepare payload
        payload = {"sale_price": 100000}

        # URL of the UpdateAPIView (no pk needed since view uses self.queryset and update method)
        url = reverse("list-player",kwargs={"pk": self.player.id})

        # PATCH request
        response = self.client.patch(url, payload, format="json")

        # Assert forbidden because player belongs to another team
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("error", response.data)
        self.assertEqual(
            response.data["error"], "You can only list your own players."
        )

    # ---------- Purchase Player ----------
    def test_purchase_player_success(self):
        self.client.force_authenticate(user=self.user2)
        Player.objects.filter(team=self.team2, is_active=True).delete()
        url = reverse("purchase-player", args=[self.player.id])
        response = self.client.post(url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

    def test_purchase_player_insufficient_funds(self):
        self.team2.capital = 100000  # not enough to buy
        self.team2.save()

        self.client.force_authenticate(user=self.user2)
        url = reverse("purchase-player", args=[self.player.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_purchase_own_player_fails(self):
        url = reverse("purchase-player", args=[self.player.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_purchase_nonexistent_player(self):
        self.client.force_authenticate(user=self.user2)
        url = reverse("purchase-player", args=[9999])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Transactions ----------
    def test_all_transaction_history(self):
        PlayerTransaction.objects.create(
            player=self.player,
            buyer_team=self.team2,
            seller_team=self.team1,
            transfer_price=800000,
            previous_value=1000000,
            new_value=1000000,
        )
        url = reverse("retireve-all-transactions")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_specific_team_transaction_history(self):
        PlayerTransaction.objects.create(
            player=self.player,
            buyer_team=self.team2,
            seller_team=self.team1,
            transfer_price=800000,
            previous_value=1000000,
            new_value=1000000,
        )
        url = reverse("specific-user-transactions")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
