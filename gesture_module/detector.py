"""
detector.py
Responsibilities:
  - Open webcam via OpenCV
  - Process each frame through MediaPipe Hands
  - Return a gesture name string based on landmark positions
"""

import cv2
import mediapipe as mp


class GestureDetector:
    """
    Detects hand gestures from a webcam feed using MediaPipe.
    Each call to detect_gesture() processes one frame and returns
    a gesture label string or None.
    """

    # Fingertip landmark IDs in MediaPipe's 21-point hand model
    FINGER_TIPS = [4, 8, 12, 16, 20]   # thumb, index, middle, ring, pinky
    FINGER_DIPS = [3, 6, 10, 14, 18]   # one joint below each tip

    def __init__(self, camera_index: int = 0, confidence: float = 0.7):
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise RuntimeError("Cannot open webcam. Check camera_index.")

        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=confidence,
            min_tracking_confidence=confidence,
        )
        self.draw_utils = mp.solutions.drawing_utils

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def read_frame(self):
        """Read one frame from the webcam. Returns (success, frame)."""
        return self.cap.read()

    def detect_gesture(self, frame) -> str | None:
        """
        Process a BGR frame and return a gesture label or None.
        Also draws landmarks on the frame in-place for visual feedback.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)

        if not result.multi_hand_landmarks:
            return None

        landmarks = result.multi_hand_landmarks[0]
        self.draw_utils.draw_landmarks(
            frame, landmarks, mp.solutions.hands.HAND_CONNECTIONS
        )

        fingers_up = self._count_fingers_up(landmarks)
        return self._classify_gesture(landmarks, fingers_up)

    def release(self):
        """Release camera and MediaPipe resources."""
        self.cap.release()
        cv2.destroyAllWindows()
        self.hands.close()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _count_fingers_up(self, landmarks) -> list[bool]:
        """
        Returns a list of 5 booleans: [thumb, index, middle, ring, pinky].
        True = finger is extended (tip above DIP joint in y-axis).
        Note: MediaPipe y increases downward, so tip.y < dip.y means UP.
        """
        lm = landmarks.landmark
        fingers = []

        # Thumb: compare tip x vs DIP x (horizontal check — thumb points sideways)
        fingers.append(lm[self.FINGER_TIPS[0]].x < lm[self.FINGER_DIPS[0]].x)

        # Other four fingers: vertical check
        for tip_id, dip_id in zip(self.FINGER_TIPS[1:], self.FINGER_DIPS[1:]):
            fingers.append(lm[tip_id].y < lm[dip_id].y)

        return fingers

    def _classify_gesture(self, landmarks, fingers_up: list[bool]) -> str | None:
        """
        Map finger states to a named gesture.
        fingers_up = [thumb, index, middle, ring, pinky]
        """
        thumb, index, middle, ring, pinky = fingers_up

        if thumb and not index and not middle and not ring and not pinky:
            return "VOLUME_UP"

        if not thumb and not index and not middle and not ring and not pinky:
            return "STOP"      # closed fist

        if thumb and index and middle and ring and pinky:
            return "PLAY_PAUSE"  # open palm

        if not thumb and index and not middle and not ring and not pinky:
            return "NEXT_TRACK"  # only index extended

        if not thumb and not index and not middle and not ring and pinky:
            return "VOLUME_DOWN"  # only pinky extended

        return None