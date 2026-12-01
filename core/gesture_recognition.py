
import math
from collections import deque


class GestureRecognizer:
    """Gesture recognition with geometric thumb classification."""

    FINGERS = {
        "index": (8, 6),
        "middle": (12, 10),
        "ring": (16, 14),
        "pinky": (20, 18),
    }

    def __init__(
        self,
        pinch_threshold=0.32,
        release_threshold=0.55,
        required_frames=3,
        release_frames=3,
        stable_frames=6,
    ):
        self.pinch_threshold = pinch_threshold
        self.release_threshold = release_threshold
        self.required_frames = required_frames
        self.release_frames = release_frames

        self.pinch_frames = 0
        self.pinch_release_count = 0
        self.pinching = False

        # Temporal filtering for TV gestures.
        self.stable_frames = stable_frames
        self.gesture_history = deque(maxlen=stable_frames)

    @staticmethod
    def distance(a, b):
        return math.hypot(a.x - b.x, a.y - b.y)

    def palm_width(self, landmarks):
        return self.distance(landmarks[5], landmarks[17])

    def finger_extended(self, landmarks, finger):
        tip, pip = self.FINGERS[finger]
        wrist = landmarks[0]

        tip_distance = self.distance(landmarks[tip], wrist)
        pip_distance = self.distance(landmarks[pip], wrist)

        if pip_distance < 0.001:
            return False

        return tip_distance / pip_distance > 1.12

    def get_pinch_ratio(self, landmarks, frame_shape):
        palm_width = self.palm_width(landmarks)

        if palm_width < 0.001:
            return 1.0

        return self.distance(
            landmarks[4], landmarks[8]
        ) / palm_width

    def thumb_features(self, landmarks, palm_width):
        # Thumb landmarks:
        # 2 = MCP, 3 = IP, 4 = fingertip

        mcp = landmarks[2]
        ip = landmarks[3]
        tip = landmarks[4]

        segment_one = self.distance(mcp, ip)
        segment_two = self.distance(ip, tip)
        total_distance = self.distance(mcp, tip)

        if segment_one + segment_two < 0.001:
            return None

        # Near 1.0 means a relatively straight thumb.
        straightness = (
            total_distance / (segment_one + segment_two)
        )

        # Positive means pointing upward in the camera image.
        direction = (mcp.y - tip.y) / palm_width

        # Check whether thumb is folded across the fingers.
        finger_points = [
            landmarks[5],
            landmarks[6],
            landmarks[8],
            landmarks[9],
            landmarks[10],
            landmarks[12],
            landmarks[13],
            landmarks[14],
        ]

        nearest_finger_distance = min(
            self.distance(tip, point)
            for point in finger_points
        ) / palm_width

        return {
            "straightness": straightness,
            "direction": direction,
            "across_distance": nearest_finger_distance,
        }

    def classify_tv_gesture(self, landmarks, extended):
        palm_width = self.palm_width(landmarks)

        if palm_width < 0.001:
            return "IDLE"

        features = self.thumb_features(
            landmarks, palm_width
        )

        if features is None:
            return "IDLE"

        extended_count = sum(extended.values())
        curled_count = 4 - extended_count

        straightness = features["straightness"]
        direction = features["direction"]
        across = features["across_distance"]

        # Fist: all four fingers curled, thumb folded
        # across the curled fingers.
        if (
            curled_count >= 3
            and across < 0.48
            and straightness < 0.94
        ):
            return "FIST"

        # Thumb must be reasonably straight.
        if straightness < 0.90:
            return "IDLE"

        # Reject poses where too many fingers are extended.
        if curled_count < 3:
            return "IDLE"

        # Strong upward direction.
        if direction > 0.22:
            return "THUMB_UP"

        # Strong downward direction.
        if direction < -0.22:
            return "THUMB_DOWN"

        return "IDLE"

    def recognize(self, landmarks, frame_shape):

        extended = {
            finger: self.finger_extended(landmarks, finger)
            for finger in self.FINGERS
        }

        index = extended["index"]
        middle = extended["middle"]
        ring = extended["ring"]
        pinky = extended["pinky"]

        # TV gesture classification takes priority
        # when three or more fingers are curled.
        if sum(extended.values()) <= 1:
            self._reset_pinch()

            return self.classify_tv_gesture(
                landmarks, extended
            )

        # Existing scroll recognition.
        if index and middle and not ring and not pinky:
            self._reset_pinch()
            return "SCROLL"

        # Existing right-click recognition.
        if index and middle and ring and not pinky:
            self._reset_pinch()
            return "RIGHT_CLICK"

        pinch_ratio = self.get_pinch_ratio(
            landmarks, frame_shape
        )

        # Existing stable pinch release.
        if self.pinching:

            if pinch_ratio <= self.release_threshold:
                self.pinch_release_count = 0
                return "PINCH"

            self.pinch_release_count += 1

            if self.pinch_release_count < self.release_frames:
                return "PINCH"

            self._reset_pinch()
            return "IDLE"

        # Existing pinch activation.
        if pinch_ratio < self.pinch_threshold:

            self.pinch_frames += 1

            if self.pinch_frames >= self.required_frames:
                self.pinching = True
                self.pinch_release_count = 0
                return "PINCH"

            return "IDLE"

        self.pinch_frames = 0

        # Existing cursor recognition.
        if index and not middle and not ring and not pinky:
            return "CURSOR"

        return "IDLE"

    def stabilize_tv_gesture(self, gesture):
        """Require consecutive matching frames."""

        self.gesture_history.append(gesture)

        if len(self.gesture_history) < self.stable_frames:
            return "IDLE"

        if all(
            item == gesture
            for item in self.gesture_history
        ):
            return gesture

        return "IDLE"

    def reset_stability(self):
        self.gesture_history.clear()

    def _reset_pinch(self):
        self.pinch_frames = 0
        self.pinch_release_count = 0
        self.pinching = False
