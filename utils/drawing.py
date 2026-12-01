
import cv2


# Hand landmark connections (21-point hand skeleton)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


def draw_hands(frame, result):
    """Draw detected hand landmarks and skeleton."""

    height, width, _ = frame.shape

    if not result.hand_landmarks:
        cv2.putText(
            frame,
            "No hand detected",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )
        return frame

    for hand_index, landmarks in enumerate(
        result.hand_landmarks
    ):
        points = []

        for landmark in landmarks:
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            points.append((x, y))

        # Draw skeleton
        for start, end in HAND_CONNECTIONS:
            cv2.line(
                frame,
                points[start],
                points[end],
                (0, 255, 0),
                2
            )

        # Draw landmarks
        for point in points:
            cv2.circle(
                frame,
                point,
                5,
                (255, 100, 0),
                -1
            )

        # Display handedness
        handedness = result.handedness[hand_index][0]
        label = handedness.category_name

        wrist_x, wrist_y = points[0]

        cv2.putText(
            frame,
            label,
            (wrist_x, wrist_y - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

    return frame
