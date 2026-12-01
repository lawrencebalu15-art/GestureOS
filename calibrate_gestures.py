
import cv2
import math
import statistics

from core.hand_tracking import HandTracker
from utils.drawing import draw_hands


CAMERA_INDEX = 0
SAMPLE_COUNT = 45

FINGERS = {
    "index": (8, 6),
    "middle": (12, 10),
    "ring": (16, 14),
    "pinky": (20, 18),
}


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def measure_hand(landmarks):

    palm_width = distance(landmarks[5], landmarks[17])

    if palm_width < 0.001:
        return None

    # Thumb extension relative to index MCP
    thumb_extension = (
        distance(landmarks[4], landmarks[5]) / palm_width
    )

    # Positive = thumb pointing up
    # Negative = thumb pointing down
    thumb_direction = (
        landmarks[2].y - landmarks[4].y
    ) / palm_width

    # Count extended fingers
    extended_count = sum(
        landmarks[tip].y < landmarks[pip].y
        for tip, pip in FINGERS.values()
    )

    return {
        "extension": thumb_extension,
        "direction": thumb_direction,
        "extended": extended_count,
    }


def print_results(label, samples):

    if not samples:
        print(f"\n{label}: No samples collected")
        return

    extensions = [s["extension"] for s in samples]
    directions = [s["direction"] for s in samples]
    fingers = [s["extended"] for s in samples]

    print(f"\n========== {label} ==========")

    print(
        "Thumb extension:",
        round(statistics.median(extensions), 3),
        "| Range:",
        round(min(extensions), 3),
        "-",
        round(max(extensions), 3)
    )

    print(
        "Thumb direction:",
        round(statistics.median(directions), 3),
        "| Range:",
        round(min(directions), 3),
        "-",
        round(max(directions), 3)
    )

    print(
        "Extended fingers:",
        statistics.mode(fingers)
    )


def main():

    tracker = HandTracker()

    camera = cv2.VideoCapture(
        CAMERA_INDEX,
        cv2.CAP_AVFOUNDATION
    )

    if not camera.isOpened():
        print("Camera initialization failed.")
        tracker.close()
        return

    labels = {
        ord("1"): "THUMBS_UP",
        ord("2"): "THUMBS_DOWN",
        ord("3"): "FIST",
    }

    samples = {
        "THUMBS_UP": [],
        "THUMBS_DOWN": [],
        "FIST": [],
    }

    active_label = None
    collected = 0

    print("\nGESTURE CALIBRATION")
    print("-------------------")
    print("1 = Capture thumbs-up")
    print("2 = Capture thumbs-down")
    print("3 = Capture closed fist")
    print("R = Reset measurements")
    print("Q = Finish and exit")
    print("\nKeep your palm facing the camera.")

    try:

        while True:

            success, frame = camera.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            result = tracker.process(frame)

            frame = draw_hands(frame, result)

            if result.hand_landmarks:

                landmarks = result.hand_landmarks[0]

                measurements = measure_hand(landmarks)

                if measurements and active_label:

                    samples[active_label].append(measurements)
                    collected += 1

                    if collected >= SAMPLE_COUNT:

                        print_results(
                            active_label,
                            samples[active_label][-SAMPLE_COUNT:]
                        )

                        active_label = None
                        collected = 0

            status = (
                f"CAPTURING: {active_label} "
                f"{collected}/{SAMPLE_COUNT}"
                if active_label else "READY"
            )

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                "1: UP | 2: DOWN | 3: FIST | R: RESET | Q: EXIT",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.48,
                (255, 255, 255),
                1
            )

            cv2.imshow("GestureOS Calibration", frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            elif key in labels and active_label is None:

                active_label = labels[key]
                collected = 0

                print(f"\nCapturing {active_label}...")

            elif key == ord("r"):

                for label in samples:
                    samples[label].clear()

                active_label = None
                collected = 0

                print("\nMeasurements reset.")

    finally:

        camera.release()
        tracker.close()
        cv2.destroyAllWindows()

        print("\nCALIBRATION SUMMARY")

        for label, data in samples.items():
            if data:
                print_results(label, data[-SAMPLE_COUNT:])


if __name__ == "__main__":
    main()
