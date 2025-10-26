from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from team_management.models import Team
from django.db import connection

User = get_user_model()


class UserAuthAndSignalTests(APITestCase):
    def setUp(self):
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.profile_url = reverse('profile')

    def test_user_registration_success(self):
        """User can register successfully"""
        payload = {
            "email": "user@example.com",
            "username": "testuser",
            "password": "testpass123",
            "phone": "123456789",
            "country": "Pakistan"
        }

        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username=payload["username"]).exists())

        user = User.objects.get(username=payload["username"])
        self.assertTrue(user.check_password(payload["password"]))

    def test_registration_fails_with_duplicate_email(self):
        """Duplicate email should fail"""
        User.objects.create_user(email="dup@example.com", username="dup", password="123456")
        payload = {
            "email": "dup@example.com",
            "username": "dup2",
            "password": "testpass",
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        """Valid credentials return access + refresh tokens"""
        user = User.objects.create_user(email="login@example.com", username="loginuser", password="loginpass123")
        payload = {"email": "login@example.com", "password": "loginpass123"}

        response = self.client.post(self.login_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("tokens", response.data)
        self.assertIn("access", response.data["tokens"])

    def test_login_invalid_credentials(self):
        """Invalid credentials return error"""
        payload = {"email": "wrong@example.com", "password": "wrongpass"}
        response = self.client.post(self.login_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_profile_retrieve_and_update(self):
        """User can view and update their profile"""
        user = User.objects.create_user(email="profile@example.com", username="profileuser", password="profilepass")
        self.client.force_authenticate(user=user)

        # GET profile
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], user.username)

        # PATCH profile
        payload = {"phone": "987654321", "country": "UAE"}
        response = self.client.patch(self.profile_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.phone, "987654321")

    def test_deactivating_user_deactivates_team_and_players(self):
        """When user is deactivated, their team and players should also be inactive."""
        user = User.objects.create_user(email="cascade@example.com", username="cascade", password="cascadepass")
        team = Team.objects.create(user=user, name="Cascade Team")
        
        from player_management.models import Player
        player1 = Player.objects.create(team=team, name="Player1", position="defender")
        player2 = Player.objects.create(team=team, name="Player2", position="attacker")

        # Deactivate user
        user.is_active = False
        user.save()

        # Refresh related objects
        team.refresh_from_db()
        player1.refresh_from_db()
        player2.refresh_from_db()

        self.assertFalse(team.is_active, "Team should be inactive after user deactivation")
        self.assertFalse(player1.is_active, "Player1 should be inactive after user deactivation")
        self.assertFalse(player2.is_active, "Player2 should be inactive after user deactivation")