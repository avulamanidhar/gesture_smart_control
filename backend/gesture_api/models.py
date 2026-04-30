from django.db import models


class GestureLog(models.Model):
    """
    Records every gesture event that arrives at the API.
    Useful for auditing, replaying, and analytics.
    """

    # The raw gesture label from MediaPipe
    gesture = models.CharField(max_length=100)

    # The mapped action name (from config.json)
    action = models.CharField(max_length=100)

    # Human-readable description of the gesture
    description = models.CharField(max_length=255, blank=True)

    # Timestamp set automatically when the record is created
    timestamp = models.DateTimeField(auto_now_add=True)

    # Status of the action execution
    STATUS_CHOICES = [
        ("received", "Received"),
        ("executed", "Executed"),
        ("failed",   "Failed"),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="received",
    )

    class Meta:
        ordering = ["-timestamp"]    # newest first
        verbose_name = "Gesture log"
        verbose_name_plural = "Gesture logs"

    def __str__(self):
        return f"{self.gesture} → {self.action} at {self.timestamp:%Y-%m-%d %H:%M:%S}"
