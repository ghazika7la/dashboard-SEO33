from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Site, TrafficMetric


class DashboardApiTests(APITestCase):
	def setUp(self):
		user_model = get_user_model()
		self.user = user_model.objects.create_user(username="tester", password="password123")
		self.site = Site.objects.create(name="Demo", domain="https://example.com")
		TrafficMetric.objects.create(
			site=self.site,
			page_url="https://example.com/",
			source="organic",
			sessions=100,
			users=75,
			page_views=160,
			bounce_rate=45,
		)

	def authenticate(self):
		response = self.client.post(reverse("token_obtain_pair"), {"username": "tester", "password": "password123"})
		token = response.data["access"]
		self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

	def test_overview_requires_auth(self):
		response = self.client.get(reverse("dashboard-overview"))
		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_overview_success(self):
		self.authenticate()
		response = self.client.get(reverse("dashboard-overview"))
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertIn("overview", response.data)
