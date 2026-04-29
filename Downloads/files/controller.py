"""
controller.py
-------------
Translates gestures into OS-level actions:
  - Mouse movement (with smoothing)
  - Left / right click (with debounce)
  - Scrolling
  - Volume control (macOS / Linux / Windows)

Uses PyAutoGUI for cross-platform mouse control.
"""

import time
import pyautogui
import numpy as np

# Disable PyAutoGUI's built-in fail-safe pause for lower latency
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True  # Move mouse to corner to abort


# ── Smoothing & debounce constants ────────────────────────────────────────────
SMOOTHING        = 0.18   # Lower = smoother but laggier (0.1–0.3 works well)
CLICK_COOLDOWN   = 0.4    # seconds between clicks
SCROLL_SPEED     = 3      # scroll units per frame
VOLUME_COOLDOWN  = 0.05   # seconds between volume adjustments


class SystemController:
    """
    Manages smooth cursor movement and debounced OS actions.
    """

    def __init__(self, cam_w: int, cam_h: int):
        self.screen_w, self.screen_h = pyautogui.size()
        self.cam_w = cam_w
        self.cam_h = cam_h

        # Smoothed cursor position (starts at screen centre)
        self.smooth_x = self.screen_w / 2
        self.smooth_y = self.screen_h / 2

        # Debounce timestamps
        self._last_left_click  = 0.0
        self._last_right_click = 0.0
        self._last_volume_set  = 0.0

        # Scroll tracking
        self._prev_scroll_y: int | None = None

        # Volume level (0–100 int)
        self._current_volume = 50

    # ── Cursor ────────────────────────────────────────────────────────────────

    def move_cursor(self, cam_x: int, cam_y: int):
        """
        Map camera pixel coords to screen coords with exponential smoothing.
        We invert X because the webcam image is mirrored.
        """
        # Map to screen space (use inner 80% of frame to add margin)
        margin_x = self.cam_w * 0.1
        margin_y = self.cam_h * 0.1
        mapped_x = np.interp(cam_x, [margin_x, self.cam_w - margin_x], [0, self.screen_w])
        mapped_y = np.interp(cam_y, [margin_y, self.cam_h - margin_y], [0, self.screen_h])

        # Exponential moving average smoothing
        self.smooth_x += SMOOTHING * (mapped_x - self.smooth_x)
        self.smooth_y += SMOOTHING * (mapped_y - self.smooth_y)

        pyautogui.moveTo(int(self.smooth_x), int(self.smooth_y))

    # ── Clicks ────────────────────────────────────────────────────────────────

    def left_click(self) -> bool:
        """Perform a left click if debounce period has elapsed. Returns True if clicked."""
        now = time.time()
        if now - self._last_left_click > CLICK_COOLDOWN:
            pyautogui.click()
            self._last_left_click = now
            return True
        return False

    def right_click(self) -> bool:
        """Perform a right click if debounce period has elapsed. Returns True if clicked."""
        now = time.time()
        if now - self._last_right_click > CLICK_COOLDOWN:
            pyautogui.rightClick()
            self._last_right_click = now
            return True
        return False

    # ── Scroll ────────────────────────────────────────────────────────────────

    def scroll(self, current_y: int):
        """
        Scroll based on vertical movement of the index finger tip.
        Positive delta → finger moved up → scroll up.
        """
        if self._prev_scroll_y is None:
            self._prev_scroll_y = current_y
            return

        delta = self._prev_scroll_y - current_y  # positive = moved up
        if abs(delta) > 5:  # dead-zone to avoid jitter
            pyautogui.scroll(SCROLL_SPEED if delta > 0 else -SCROLL_SPEED)
        self._prev_scroll_y = current_y

    def reset_scroll(self):
        """Call when leaving scroll mode so delta doesn't jump."""
        self._prev_scroll_y = None

    # ── Volume ────────────────────────────────────────────────────────────────

    def set_volume(self, level: float):
        """
        level: 0.0–1.0
        Adjusts system volume using platform-specific commands.
        """
        now = time.time()
        if now - self._last_volume_set < VOLUME_COOLDOWN:
            return

        target = int(level * 100)
        if target == self._current_volume:
            return
        self._current_volume = target
        self._last_volume_set = now

        import platform, subprocess, os
        system = platform.system()

        try:
            if system == "Darwin":  # macOS
                subprocess.run(
                    ["osascript", "-e", f"set volume output volume {target}"],
                    check=True, capture_output=True
                )
            elif system == "Linux":
                subprocess.run(
                    ["amixer", "-D", "pulse", "sset", "Master", f"{target}%"],
                    check=True, capture_output=True
                )
            elif system == "Windows":
                # Requires pycaw: pip install pycaw
                try:
                    from ctypes import cast, POINTER
                    from comtypes import CLSCTX_ALL
                    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                    devices = AudioUtilities.GetSpeakers()
                    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume = cast(interface, POINTER(IAudioEndpointVolume))
                    volume.SetMasterVolumeLevelScalar(level, None)
                except ImportError:
                    pass  # pycaw not installed — silently skip
        except Exception:
            pass  # Volume control is best-effort

    @property
    def current_volume(self):
        return self._current_volume
