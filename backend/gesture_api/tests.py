from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .models import GestureLog


class GestureLogAPITest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.log_url  = reverse("gesture-log")
        self.list_url = reverse("gesture-list")

    def test_valid_gesture_returns_201(self):
        payload = {
            "gesture": "VOLUME_UP",
            "action":  "volume_up",
            "description": "Thumb up",
        }
        response = self.client.post(self.log_url, payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(GestureLog.objects.count(), 1)

    def test_invalid_gesture_returns_400(self):
        payload = {"gesture": "UNKNOWN", "action": "noop", "description": ""}
        response = self.client.post(self.log_url, payload, format="json")
        self.assertEqual(response.status_code, 400)

    def test_list_endpoint_returns_logs(self):
        GestureLog.objects.create(gesture="STOP", action="stop", description="Fist")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

# Run with: python manage.py test gesture_api