"""
serializers.py
Handles conversion between Python objects and JSON for the API.
"""

from rest_framework import serializers
from .models import GestureLog


class GestureLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = GestureLog
        fields = ["id", "gesture", "action", "description", "status", "timestamp"]
        read_only_fields = ["id", "status", "timestamp"]

    def validate_gesture(self, value: str) -> str:
        allowed = {
            "VOLUME_UP", "VOLUME_DOWN", "PLAY_PAUSE",
            "NEXT_TRACK", "STOP"
        }
        if value.upper() not in allowed:
            raise serializers.ValidationError(
                f"Unknown gesture '{value}'. Allowed: {allowed}"
            )
        return value.upper()