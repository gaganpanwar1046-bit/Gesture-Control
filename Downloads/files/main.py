"""
main.py
-------
Real-Time Hand Gesture Control System
======================================
Entry point — ties together HandTracker, GestureRecognizer,
SystemController, and Overlay into the main processing loop.

Run:
    python main.py

Quit:
    Press  Q  in the preview window, or move the mouse to the
    top-left corner of the screen (PyAutoGUI fail-safe).
"""

import sys
import cv2

from hand_tracker       import HandTracker
from gesture_recognizer import GestureRecognizer
from controller         import SystemController
from overlay            import Overlay


# ── Configuration ─────────────────────────────────────────────────────────────
CAMERA_INDEX   = 0      # 0 = default webcam
FRAME_WIDTH    = 640
FRAME_HEIGHT   = 480
WINDOW_NAME    = "Hand Gesture Control  |  Press Q to quit"
MIRROR_FRAME   = True   # Mirror horizontally for natural feel


def main():
    # ── Camera setup ──────────────────────────────────────────────────────────
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("[ERROR] Cannot open camera. Check CAMERA_INDEX in main.py.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, 30)

    # ── Module initialisation ─────────────────────────────────────────────────
    tracker    = HandTracker(max_hands=1, detection_confidence=0.8,
                             tracking_confidence=0.8)
    recognizer = GestureRecognizer()
    ctrl       = SystemController(cam_w=FRAME_WIDTH, cam_h=FRAME_HEIGHT)
    overlay    = Overlay()

    print("[INFO] System started. Show your hand to the camera.")
    print("       Gestures:")
    print("         ☝  Index finger up  → move cursor")
    print("         🤏 Pinch thumb+index → left click")
    print("         🤏 Pinch thumb+middle → right click")
    print("         ✌  Index+middle up   → scroll")
    print("         🤙 Thumb+pinky only  → volume control")

    # ── Main loop ─────────────────────────────────────────────────────────────
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARN] Empty frame received — retrying…")
            continue

        if MIRROR_FRAME:
            frame = cv2.flip(frame, 1)   # horizontal mirror

        # 1. Detect hand landmarks
        frame, hand_found = tracker.process(frame)

        gesture = "idle"

        if hand_found:
            # 2. Gather raw finger data
            fingers_up = tracker.get_fingers_up()

            # Key landmark indices:
            #   4  = thumb tip, 8 = index tip, 12 = middle tip, 20 = pinky tip
            t_i_dist, *_ = tracker.distance(4,  8)   # thumb ↔ index
            t_m_dist, *_ = tracker.distance(4, 12)   # thumb ↔ middle
            t_p_dist, *_ = tracker.distance(4, 20)   # thumb ↔ pinky

            # 3. Classify gesture
            gesture = recognizer.classify(
                fingers_up, t_i_dist, t_m_dist, t_p_dist
            )

            # 4. Execute OS action
            index_tip = tracker.get_tip(1)  # index fingertip pixel coords

            if gesture == "cursor" and index_tip:
                ctrl.move_cursor(*index_tip)
                ctrl.reset_scroll()

            elif gesture == "left_click":
                if ctrl.left_click():
                    overlay.trigger_click_flash("LEFT CLICK")

            elif gesture == "right_click":
                if ctrl.right_click():
                    overlay.trigger_click_flash("RIGHT CLICK", duration=0.5)

            elif gesture == "scroll" and index_tip:
                ctrl.scroll(index_tip[1])

            elif gesture == "volume":
                vol_level = recognizer.volume_level(t_p_dist)
                ctrl.set_volume(vol_level)
                ctrl.reset_scroll()

            else:
                ctrl.reset_scroll()

        # 5. Draw HUD
        frame = overlay.draw(
            frame,
            gesture  = gesture,
            volume   = ctrl.current_volume if gesture == "volume" else None,
            pixel_landmarks = tracker.pixel_landmarks,
        )

        # 6. Display
        cv2.imshow(WINDOW_NAME, frame)

        # Quit on Q or window close
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            break
        if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
            break

    # ── Cleanup ───────────────────────────────────────────────────────────────
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Exited cleanly.")


if __name__ == "__main__":
    main()
