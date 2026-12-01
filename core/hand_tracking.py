
import time
from pathlib import Path

import cv2
import mediapipe as mp


class HandTracker:
    """Real-time hand tracking using MediaPipe Tasks."""

    def __init__(
        self,
        model_path: str = "models/hand_landmarker.task",
        max_hands: int = 2,
    ):
        self.model_path = Path(model_path)

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Hand model not found: {self.model_path}"
            )

        self.mp = mp
        self.last_timestamp_ms = -1

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(self.model_path.resolve())
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.6,
            min_tracking_confidence=0.6,
        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(
                options
            )
        )

    def process(self, frame):
        """Detect hands and return landmarks for a video frame."""

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = self.mp.Image(
            image_format=self.mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp_ms = time.monotonic_ns() // 1_000_000

        # MediaPipe VIDEO mode requires increasing timestamps.
        timestamp_ms = max(
            timestamp_ms,
            self.last_timestamp_ms + 1
        )
        self.last_timestamp_ms = timestamp_ms

        result = self.landmarker.detect_for_video(
            mp_image,
            timestamp_ms
        )

        return result

    def close(self):
        """Release MediaPipe resources."""
        self.landmarker.close()
