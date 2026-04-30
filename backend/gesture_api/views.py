from django.shortcuts import render

# Create your views here.
"""
views.py
Two endpoints:
  POST /api/gestures/log/    — receive a gesture event from the AI module
  GET  /api/gestures/list/   — return last 50 gesture events
"""

import logging
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import GestureLog
from .serializers import GestureLogSerializer

logger = logging.getLogger(__name__)


@api_view(["POST"])
def log_gesture(request):
    """
    Receives a gesture event payload from the Python AI module.

    Expected JSON body:
        {
          "gesture":     "VOLUME_UP",
          "action":      "volume_up",
          "description": "Thumb up"
        }

    Returns:
        201 Created with the saved log entry on success.
        400 Bad Request with validation errors on failure.
    """
    serializer = GestureLogSerializer(data=request.data)

    if serializer.is_valid():
        log_entry = serializer.save(status="executed")
        logger.info(f"Gesture logged: {log_entry}")

        return Response(
            {
                "status": "success",
                "action": log_entry.action,
                "message": f"Action '{log_entry.action}' executed successfully.",
                "log_id": log_entry.id,
            },
            status=status.HTTP_201_CREATED,
        )

    logger.warning(f"Invalid gesture payload: {serializer.errors}")
    return Response(
        {"status": "error", "errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
def list_gestures(request):
    """
    Returns the 50 most recent gesture log entries.
    Useful for a dashboard or debugging.
    """
    logs = GestureLog.objects.all()[:50]
    serializer = GestureLogSerializer(logs, many=True)
    return Response({"count": logs.count(), "results": serializer.data})