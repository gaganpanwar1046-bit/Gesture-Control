import cv2
import mediapipe as mp
import math

FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [3, 6, 10, 14, 18]

class HandTracker:
    def __init__(self, max_hands=1, detection_confidence=0.8, tracking_confidence=0.8):
        from mediapipe.tasks.python import vision
        from mediapipe.tasks.python.core import base_options as bo
        import urllib.request, os
        model = 'hand_landmarker.task'
        if not os.path.exists(model):
            print('Downloading model...')
            urllib.request.urlretrieve(
                'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task',
                model)
            print('Done.')
        opts = vision.HandLandmarkerOptions(
            base_options=bo.BaseOptions(model_asset_path=model),
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
            running_mode=vision.RunningMode.VIDEO)
        self.detector = vision.HandLandmarker.create_from_options(opts)
        self.landmarks = None
        self.pixel_landmarks = []
        self._ts = 0

    def process(self, frame):
        self.landmarks = None
        self.pixel_landmarks = []
        self._ts += 33
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.detector.detect_for_video(mp_img, self._ts)
        if result.hand_landmarks:
            self.landmarks = result.hand_landmarks[0]
            h, w = frame.shape[:2]
            self.pixel_landmarks = [(int(lm.x*w), int(lm.y*h)) for lm in self.landmarks]
        hand_found = bool(result.hand_landmarks); return frame, hand_found

    def draw(self, frame, results):
        if not results.hand_landmarks:
            return
        for hand in results.hand_landmarks:
            coords = [(int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])) for lm in hand]
            connections = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
                          (0,9),(9,10),(10,11),(11,12),(0,13),(13,14),(14,15),
                          (15,16),(0,17),(17,18),(18,19),(19,20),(5,9),(9,13),(13,17)]
            for a, b in connections:
                cv2.line(frame, coords[a], coords[b], (0,255,0), 2)
            for c in coords:
                cv2.circle(frame, c, 4, (255,0,0), -1)

    def get_fingers_up(self):
        fingers = []
        if not self.pixel_landmarks:
            return fingers
        lm = self.pixel_landmarks
        fingers.append(1 if lm[4][0] < lm[3][0] else 0)
        for tip, pip in zip(FINGER_TIPS[1:], FINGER_PIPS[1:]):
            fingers.append(1 if lm[tip][1] < lm[pip][1] else 0)
        return fingers

    def distance(self, idx_a, idx_b):
        if not self.pixel_landmarks:
            return 0, 0, 0
        ax, ay = self.pixel_landmarks[idx_a]
        bx, by = self.pixel_landmarks[idx_b]
        dist = math.hypot(bx-ax, by-ay)
        mid = ((ax+bx)//2, (ay+by)//2)
        return dist, mid[0], mid[1]

    def get_tip(self, finger_idx):
        if not self.pixel_landmarks:
            return (0, 0)
        return self.pixel_landmarks[finger_idx]

    def get_landmark(self, idx):
        if not self.pixel_landmarks:
            return (0, 0)
        return self.pixel_landmarks[idx]
