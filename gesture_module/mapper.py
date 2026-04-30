"""
mapper.py
Loads gesture-to-action rules from config.json.
Translates a raw gesture label into an action payload.
"""

import json
from pathlib import Path


class GestureMapper:
    """
    Reads config.json and converts gesture labels → action dicts.
    Keeping this separate from detection means you can change mappings
    without touching any CV code.
    """

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        with open(config_path, "r") as f:
            self._config = json.load(f)
        self._gestures = self._config.get("gestures", {})

    def get_action(self, gesture_label: str) -> dict | None:
        """
        Returns action payload for a gesture label, or None if not mapped.

        Example return value:
            {
              "gesture": "VOLUME_UP",
              "action":  "volume_up",
              "description": "Thumb up"
            }
        """
        if gesture_label not in self._gestures:
            return None
        entry = self._gestures[gesture_label]
        return {
            "gesture": gesture_label,
            "action": entry["action"],
            "description": entry["description"],
        }