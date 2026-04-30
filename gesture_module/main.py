"""
main.py
Entry point for the gesture detection system.
Orchestrates: camera → detector → mapper → sender.
Runs as an infinite loop until 'q' is pressed.
"""

import cv2
import time
import logging
from detector import GestureDetector
from mapper import GestureMapper
from sender import GestureSender

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# Minimum seconds between two POST requests for the same gesture
# Prevents spamming the API when a hand is held still
DEBOUNCE_SECONDS = 1.5


def run():
    detector = GestureDetector(camera_index=0, confidence=0.75)
    mapper = GestureMapper()
    sender = GestureSender()

    last_gesture = None
    last_sent_time = 0.0

    logger.info("Gesture system started. Press 'q' to quit.")

    try:
        while True:
            success, frame = detector.read_frame()
            if not success:
                logger.warning("Failed to read frame — skipping.")
                continue

            gesture_label = detector.detect_gesture(frame)

            # Show gesture label on the camera window
            display_text = gesture_label or "No gesture"
            cv2.putText(
                frame, display_text, (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2
            )
            cv2.imshow("Gesture Control", frame)

            # Debounce: only send if gesture changed or enough time passed
            now = time.time()
            if gesture_label and (
                gesture_label != last_gesture
                or (now - last_sent_time) > DEBOUNCE_SECONDS
            ):
                payload = mapper.get_action(gesture_label)
                if payload:
                    response = sender.send(payload)
                    if response:
                        logger.info(f"Action confirmed: {response.get('action')}")
                    last_gesture = gesture_label
                    last_sent_time = now

            if cv2.waitKey(1) & 0xFF == ord("q"):
                logger.info("Quit signal received.")
                break

    finally:
        detector.release()
        logger.info("Resources released. Goodbye.")


if __name__ == "__main__":
    run()