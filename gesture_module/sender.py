"""
sender.py
Sends gesture events to the Django REST API via HTTP POST.
Completely decoupled from detection — just takes a payload dict.
"""

import requests
import logging

logger = logging.getLogger(__name__)

DJANGO_API_URL = "http://127.0.0.1:8000/api/gestures/log/"


class GestureSender:
    """
    Thin HTTP client that POSTs gesture action payloads to Django.
    Handles connection errors gracefully so the gesture loop never crashes.
    """

    def __init__(self, api_url: str = DJANGO_API_URL, timeout: int = 3):
        self.api_url = api_url
        self.timeout = timeout

    def send(self, payload: dict) -> dict | None:
        """
        POST payload to Django API.

        Args:
            payload: dict with keys gesture, action, description
        Returns:
            Response JSON dict on success, None on failure
        """
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            logger.info(f"Sent gesture: {payload['gesture']} → {response.status_code}")
            return response.json()

        except requests.exceptions.ConnectionError:
            logger.error("Django server is not running. Start it with: python manage.py runserver")
        except requests.exceptions.Timeout:
            logger.error("Request timed out — Django may be overloaded.")
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from Django: {e}")
        return None