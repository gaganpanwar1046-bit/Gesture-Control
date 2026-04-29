"""
gesture_recognizer.py
---------------------
Translates raw finger states / distances into named gestures.
All thresholds are tuned for a standard laptop webcam distance (~50–70 cm).
"""

# ── Tunable thresholds ────────────────────────────────────────────────────────
CLICK_DISTANCE      = 40   # px  – thumb+index pinch → left click
RIGHT_CLICK_DIST    = 40   # px  – thumb+middle pinch → right click
SCROLL_DISTANCE     = 60   # px  – index+middle spread threshold for scroll
VOLUME_MIN          = 30   # px  – min thumb-pinky distance
VOLUME_MAX          = 220  # px  – max thumb-pinky distance


class GestureRecognizer:
    """
    Stateless gesture classifier.  Feed it current finger data and it returns
    the active gesture name as a string (or None).
    """

    @staticmethod
    def left_click(thumb_index_dist: float) -> bool:
        """Pinch thumb ↔ index finger close together."""
        return thumb_index_dist < CLICK_DISTANCE

    @staticmethod
    def right_click(thumb_middle_dist: float) -> bool:
        """Pinch thumb ↔ middle finger close together."""
        return thumb_middle_dist < RIGHT_CLICK_DIST

    @staticmethod
    def scroll_mode(fingers_up: list) -> str | None:
        """
        Index + middle extended, others down → scroll.
        Returns 'scroll_up', 'scroll_down', or None.
        Caller must pass the vertical delta of the index tip.
        """
        thumb, index, middle, ring, pinky = fingers_up
        if index and middle and not ring and not pinky:
            return "scroll"
        return None

    @staticmethod
    def volume_control(fingers_up: list) -> bool:
        """Only thumb + pinky extended → volume control mode."""
        thumb, index, middle, ring, pinky = fingers_up
        return thumb and pinky and not index and not middle and not ring

    @staticmethod
    def volume_level(thumb_pinky_dist: float) -> float:
        """Map thumb-pinky distance to 0.0–1.0 volume level."""
        level = (thumb_pinky_dist - VOLUME_MIN) / (VOLUME_MAX - VOLUME_MIN)
        return max(0.0, min(1.0, level))

    @staticmethod
    def cursor_mode(fingers_up: list) -> bool:
        """Only index finger up → cursor movement mode."""
        thumb, index, middle, ring, pinky = fingers_up
        return index and not middle and not ring and not pinky

    @staticmethod
    def classify(fingers_up: list, thumb_index_dist: float,
                 thumb_middle_dist: float, thumb_pinky_dist: float) -> str:
        """
        Returns the highest-priority active gesture label.
        Priority: left_click > right_click > volume > scroll > cursor > idle
        """
        if GestureRecognizer.left_click(thumb_index_dist):
            return "left_click"
        if GestureRecognizer.right_click(thumb_middle_dist):
            return "right_click"
        if GestureRecognizer.volume_control(fingers_up):
            return "volume"
        scroll = GestureRecognizer.scroll_mode(fingers_up)
        if scroll:
            return "scroll"
        if GestureRecognizer.cursor_mode(fingers_up):
            return "cursor"
        return "idle"
