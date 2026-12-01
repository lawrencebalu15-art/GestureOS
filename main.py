
import cv2
import pyautogui
import time

from core.hand_tracking import HandTracker
from core.gesture_recognition import GestureRecognizer
from core.cursor_controller import CursorController
from utils.drawing import draw_hands
from tv_controller import ToshibaTVController


# ==========================================
# CONFIGURATION
# ==========================================

CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

CURSOR_SMOOTHING = 0.30

SCROLL_GAIN = 160
SCROLL_STEP_LIMIT = 8
SCROLL_DELTA_LIMIT = 0.06

TV_VOLUME_STEP = 2
TV_COMMAND_COOLDOWN = 0.4

WINDOW_TITLE = "GestureOS - Universal Control"


def main():

    tracker = None
    camera = None

    mouse_held = False
    running = True

    mode = "COMPUTER"

    previous_gesture = "IDLE"
    previous_scroll_y = None
    scroll_accumulator = 0.0

    last_tv_command = 0
    tv_volume = 47
    tv_muted = False

    try:

        # Initialize components

        tracker = HandTracker()
        recognizer = GestureRecognizer()

        cursor = CursorController(
            smoothing=CURSOR_SMOOTHING
        )

        tv = ToshibaTVController()

        # Read actual TV state

        try:
            tv_volume = tv.get_volume()
            tv_muted = tv.get_mute()
            print(f"Toshiba connected | Volume: {tv_volume}")
        except Exception as error:
            print(f"TV connection warning: {error}")

        camera = cv2.VideoCapture(
            CAMERA_INDEX,
            cv2.CAP_AVFOUNDATION
        )

        if not camera.isOpened():
            raise RuntimeError("Unable to initialize webcam.")

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

        print("\n================================")
        print("       GESTUREOS STARTED")
        print("================================")
        print("C : COMPUTER MODE")
        print("T : TV MODE")
        print("Q / ESC : EXIT")
        print("================================\n")

        # Main loop

        while running:

            success, frame = camera.read()

            if not success:
                print("Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            result = tracker.process(frame)
            frame = draw_hands(frame, result)

            gesture = "IDLE"
            status = "NO HAND DETECTED"

            if result.hand_landmarks:

                landmarks = result.hand_landmarks[0]

                gesture = recognizer.recognize(
                    landmarks,
                    frame.shape
                )

                # ==================================
                # TV MODE
                # ==================================

                if mode == "TV":
    
    # Require six consecutive matching frames.
                    gesture = recognizer.stabilize_tv_gesture(gesture)

                    now = time.monotonic()

                    cursor.reset()

                    # Volume up

                    if gesture == "THUMB_UP":

                        if now - last_tv_command >= TV_COMMAND_COOLDOWN:

                            try:
                                tv_volume = tv.set_volume(
                                    tv.get_volume() + TV_VOLUME_STEP
                                )

                                last_tv_command = now
                                status = f"TV VOLUME UP: {tv_volume}"

                            except Exception as error:
                                status = f"TV ERROR: {error}"

                        else:
                            status = "VOLUME UP"

                    # Volume down

                    elif gesture == "THUMB_DOWN":

                        if now - last_tv_command >= TV_COMMAND_COOLDOWN:

                            try:
                                tv_volume = tv.set_volume(
                                    tv.get_volume() - TV_VOLUME_STEP
                                )

                                last_tv_command = now
                                status = f"TV VOLUME DOWN: {tv_volume}"

                            except Exception as error:
                                status = f"TV ERROR: {error}"

                        else:
                            status = "VOLUME DOWN"

                    # Mute / Unmute (one toggle per fist)

                    elif gesture == "FIST":

                        if previous_gesture != "FIST":

                            try:
                                tv_muted = not tv.get_mute()
                                tv.set_mute(tv_muted)

                                status = (
                                    "TV MUTED" if tv_muted
                                    else "TV UNMUTED"
                                )

                            except Exception as error:
                                status = f"TV ERROR: {error}"

                        else:
                            status = "MUTE"

                    else:
                        status = "TV MODE - READY"

                # ==================================
                # COMPUTER MODE
                # ==================================

                else:

                    index_tip = landmarks[8]

                    # Cursor

                    if gesture == "CURSOR":

                        cursor.move(
                            index_tip.x,
                            index_tip.y
                        )

                        status = "CURSOR ACTIVE"

                    # Pinch / Drag

                    elif gesture == "PINCH":

                        cursor.move(
                            index_tip.x,
                            index_tip.y
                        )

                        if not mouse_held:
                            pyautogui.mouseDown(button="left")
                            mouse_held = True

                        status = "CLICK / DRAG"

                    # Right click

                    elif gesture == "RIGHT_CLICK":

                        if not mouse_held:
                            if previous_gesture != "RIGHT_CLICK":
                                pyautogui.rightClick()

                        status = "RIGHT CLICK"

                    # Scroll

                    elif gesture == "SCROLL":

                        current_y = (
                            landmarks[8].y + landmarks[12].y
                        ) / 2

                        if previous_scroll_y is not None:

                            delta = previous_scroll_y - current_y

                            delta = max(
                                -SCROLL_DELTA_LIMIT,
                                min(SCROLL_DELTA_LIMIT, delta)
                            )

                            scroll_accumulator += (
                                delta * SCROLL_GAIN
                            )

                            steps = int(scroll_accumulator)

                            steps = max(
                                -SCROLL_STEP_LIMIT,
                                min(SCROLL_STEP_LIMIT, steps)
                            )

                            if steps:
                                pyautogui.scroll(steps)
                                scroll_accumulator -= steps

                        previous_scroll_y = current_y
                        status = "SCROLL MODE"

                    # Fist pause

                    elif gesture == "FIST":

                        cursor.reset()
                        status = "PAUSED - FIST"

                    else:

                        cursor.reset()
                        status = "IDLE"

                    # Release mouse after pinch

                    if (
                        previous_gesture == "PINCH"
                        and gesture != "PINCH"
                        and mouse_held
                    ):

                        pyautogui.mouseUp(button="left")
                        mouse_held = False

                    # Scroll reset

                    if gesture != "SCROLL":

                        previous_scroll_y = None
                        scroll_accumulator = 0.0

                previous_gesture = gesture

            else:

                cursor.reset()

                previous_gesture = "IDLE"
                previous_scroll_y = None
                scroll_accumulator = 0.0

                status = "NO HAND - TRACKING PAUSED"

                if mouse_held:
                    pyautogui.mouseUp(button="left")
                    mouse_held = False

            # ==================================
            # DISPLAY
            # ==================================

            mode_color = (
                (0, 255, 0) if mode == "COMPUTER"
                else (255, 180, 0)
            )

            cv2.putText(
                frame,
                f"MODE: {mode}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                mode_color,
                2
            )

            cv2.putText(
                frame,
                f"Gesture: {status}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2
            )

            if mode == "TV":
                cv2.putText(
                    frame,
                    f"TV Volume: {tv_volume} | Mute: {tv_muted}",
                    (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

            cv2.imshow(WINDOW_TITLE, frame)

            # Keyboard controls

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                running = False

            elif key == ord("t"):

                if mouse_held:
                    pyautogui.mouseUp(button="left")
                    mouse_held = False

                mode = "TV"
                previous_gesture = "IDLE"
                previous_scroll_y = None
                scroll_accumulator = 0.0
                cursor.reset()

                print("Switched to TV Mode")

            elif key == ord("c"):

                if mouse_held:
                    pyautogui.mouseUp(button="left")
                    mouse_held = False

                mode = "COMPUTER"
                previous_gesture = "IDLE"
                previous_scroll_y = None
                scroll_accumulator = 0.0
                cursor.reset()

                print("Switched to Computer Mode")

    except pyautogui.FailSafeException:

        print("\nEmergency mouse failsafe activated.")

    except KeyboardInterrupt:

        print("\nGestureOS interrupted.")

    except Exception as error:

        print(f"\nGestureOS error: {error}")

    finally:

        if mouse_held:
            try:
                pyautogui.mouseUp(button="left")
            except Exception:
                pass

        if camera is not None:
            camera.release()

        if tracker is not None:
            tracker.close()

        cv2.destroyAllWindows()

        print("\nGestureOS stopped safely.")


if __name__ == "__main__":
    main()
