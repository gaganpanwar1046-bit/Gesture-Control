"""
overlay.py
----------
Draws the HUD (heads-up display) on top of the camera frame:
  - Current gesture label
  - Click flash notification
  - Volume bar
  - FPS counter
  - Finger highlight dots
"""

import cv2
import time

# Colour palette (BGR)
COLOR_GREEN  = (0, 230, 80)
COLOR_BLUE   = (255, 140, 0)
COLOR_RED    = (0, 60, 255)
COLOR_YELLOW = (0, 220, 255)
COLOR_WHITE  = (240, 240, 240)
COLOR_DARK   = (20, 20, 20)
COLOR_ORANGE = (0, 150, 255)


class Overlay:
    """
    Stateful overlay renderer — tracks flash durations and FPS.
    """

    def __init__(self):
        self._click_flash_until = 0.0
        self._click_label       = ""
        self._fps_samples       = []

    # ── Public API ────────────────────────────────────────────────────────────

    def trigger_click_flash(self, label: str = "LEFT CLICK", duration: float = 0.4):
        self._click_flash_until = time.time() + duration
        self._click_label       = label

    def draw(self, frame, gesture: str, volume: int | None = None,
             pixel_landmarks: list = None):
        """
        Render all HUD elements onto `frame` in-place.
        """
        now = time.time()

        # FPS
        self._fps_samples.append(now)
        self._fps_samples = [t for t in self._fps_samples if now - t < 1.0]
        fps = len(self._fps_samples)

        h, w = frame.shape[:2]

        # ── Gesture badge ──────────────────────────────────────────────────
        badge_color = self._gesture_color(gesture)
        label_text  = gesture.upper().replace("_", " ")
        self._draw_badge(frame, label_text, (16, 16), badge_color)

        # ── Click flash ────────────────────────────────────────────────────
        if now < self._click_flash_until:
            cv2.putText(frame, f"● {self._click_label}", (16, 72),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, COLOR_RED, 2, cv2.LINE_AA)

        # ── FPS counter ────────────────────────────────────────────────────
        cv2.putText(frame, f"FPS: {fps}", (w - 110, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, COLOR_WHITE, 1, cv2.LINE_AA)

        # ── Volume bar ─────────────────────────────────────────────────────
        if volume is not None and gesture == "volume":
            self._draw_volume_bar(frame, volume, w, h)

        # ── Finger highlight dots ──────────────────────────────────────────
        if pixel_landmarks:
            self._draw_finger_dots(frame, pixel_landmarks)

        # ── Help strip at bottom ───────────────────────────────────────────
        self._draw_help_strip(frame, h, w)

        return frame

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _gesture_color(gesture: str):
        return {
            "cursor":      COLOR_GREEN,
            "left_click":  COLOR_RED,
            "right_click": COLOR_ORANGE,
            "scroll":      COLOR_BLUE,
            "volume":      COLOR_YELLOW,
            "idle":        COLOR_WHITE,
        }.get(gesture, COLOR_WHITE)

    @staticmethod
    def _draw_badge(frame, text: str, origin: tuple, color):
        x, y = origin
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(frame, (x - 6, y - th - 6), (x + tw + 6, y + 6),
                      COLOR_DARK, -1)
        cv2.rectangle(frame, (x - 6, y - th - 6), (x + tw + 6, y + 6),
                      color, 1)
        cv2.putText(frame, text, (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)

    @staticmethod
    def _draw_volume_bar(frame, volume: int, w: int, h: int):
        bar_x, bar_y = w - 40, 60
        bar_h = 200
        filled = int(bar_h * volume / 100)
        # Background
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + 20, bar_y + bar_h),
                      COLOR_DARK, -1)
        # Filled portion
        cv2.rectangle(frame,
                      (bar_x, bar_y + bar_h - filled),
                      (bar_x + 20, bar_y + bar_h),
                      COLOR_YELLOW, -1)
        # Border
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + 20, bar_y + bar_h),
                      COLOR_WHITE, 1)
        cv2.putText(frame, f"{volume}%", (bar_x - 10, bar_y + bar_h + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_YELLOW, 1, cv2.LINE_AA)
        cv2.putText(frame, "VOL", (bar_x - 4, bar_y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLOR_YELLOW, 1, cv2.LINE_AA)

    @staticmethod
    def _draw_finger_dots(frame, pixel_landmarks: list):
        """Highlight fingertips with coloured circles."""
        tips = [4, 8, 12, 16, 20]
        colors = [COLOR_YELLOW, COLOR_GREEN, COLOR_BLUE, COLOR_ORANGE, COLOR_RED]
        for tip_idx, color in zip(tips, colors):
            x, y = pixel_landmarks[tip_idx]
            cv2.circle(frame, (x, y), 9, color, -1)
            cv2.circle(frame, (x, y), 9, COLOR_WHITE, 1)

    @staticmethod
    def _draw_help_strip(frame, h: int, w: int):
        hints = "☝ Cursor  |  Pinch=Click  |  ✌ Scroll  |  🤙 Volume  |  Q=Quit"
        cv2.rectangle(frame, (0, h - 28), (w, h), COLOR_DARK, -1)
        cv2.putText(frame, hints, (10, h - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, COLOR_WHITE, 1, cv2.LINE_AA)
