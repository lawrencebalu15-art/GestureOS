
import pyautogui


class CursorController:
    """Maps normalized hand coordinates to Mac screen coordinates."""

    def __init__(
        self,
        smoothing: float = 0.25,
        margin: float = 0.08,
    ):
        if not 0 < smoothing <= 1:
            raise ValueError("Smoothing must be between 0 and 1.")

        if not 0 <= margin < 0.5:
            raise ValueError("Margin must be between 0 and 0.5.")

        self.screen_width, self.screen_height = pyautogui.size()

        self.smoothing = smoothing
        self.margin = margin
        self.previous_x = None
        self.previous_y = None

        # Retain PyAutoGUI's emergency corner failsafe.
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0

    def move(self, normalized_x: float, normalized_y: float):
        """Move cursor using normalized fingertip coordinates."""

        # Clamp camera coordinates to the interaction area.
        x = max(self.margin, min(1 - self.margin, normalized_x))
        y = max(self.margin, min(1 - self.margin, normalized_y))

        # Convert camera coordinates to screen coordinates.
        target_x = (
            (x - self.margin) / (1 - 2 * self.margin)
        ) * (self.screen_width - 1)

        target_y = (
            (y - self.margin) / (1 - 2 * self.margin)
        ) * (self.screen_height - 1)

        # Exponential moving average for smoother movement.
        if self.previous_x is None:
            self.previous_x = target_x
            self.previous_y = target_y
        else:
            alpha = self.smoothing

            self.previous_x += alpha * (
                target_x - self.previous_x
            )

            self.previous_y += alpha * (
                target_y - self.previous_y
            )

        pyautogui.moveTo(
            int(self.previous_x),
            int(self.previous_y),
            duration=0,
        )

    def reset(self):
        """Reset smoothing state."""
        self.previous_x = None
        self.previous_y = None
