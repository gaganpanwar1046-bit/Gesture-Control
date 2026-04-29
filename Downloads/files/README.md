# ✋ Real-Time Hand Gesture Control System

Control your mouse cursor, click, scroll, and adjust volume using nothing but your hand and a webcam.

---

## 📁 Project Structure

```
hand_gesture_control/
├── main.py               ← Entry point — run this
├── hand_tracker.py       ← MediaPipe hand detection & landmark logic
├── gesture_recognizer.py ← Translates finger states into gesture names
├── controller.py         ← OS actions (mouse move, click, scroll, volume)
├── overlay.py            ← HUD / visual feedback drawn on the camera frame
└── requirements.txt      ← Python dependencies
```

---

## ⚙️ Installation

### 1. Python version
Python **3.10+** is recommended.

### 2. Create a virtual environment (optional but tidy)
```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

**Platform notes:**
- **macOS** – No extra steps needed for volume control.
- **Linux** – Install `amixer`: `sudo apt install alsa-utils`
- **Windows** – For volume control install pycaw: `pip install pycaw`

---

## ▶️ Running

```bash
cd hand_gesture_control
python main.py
```

A preview window will open showing your webcam feed with hand landmarks drawn.  
Press **Q** (or **Esc**) to quit, or move your mouse to the top-left corner of the screen.

---

## 🖐 Gesture Reference

| Gesture | What to do | Action |
|---|---|---|
| **Cursor** | ☝ Only index finger up | Move mouse cursor |
| **Left Click** | 🤏 Pinch thumb + index finger | Left click |
| **Right Click** | 🤏 Pinch thumb + middle finger | Right click |
| **Scroll** | ✌ Index + middle fingers up | Move hand up/down to scroll |
| **Volume** | 🤙 Thumb + pinky only | Spread/close to change volume |

---

## 🔧 Tuning

Open `gesture_recognizer.py` to tweak thresholds:

```python
CLICK_DISTANCE = 40   # smaller = harder pinch needed for click
VOLUME_MAX     = 220  # larger = wider spread for max volume
```

Open `controller.py` to adjust feel:

```python
SMOOTHING      = 0.18  # lower = smoother cursor (but laggier)
CLICK_COOLDOWN = 0.4   # seconds between clicks
```

---

## 🚀 How It Works — Step by Step

1. **Capture** – OpenCV grabs a 640×480 frame from the webcam at ~30 FPS.
2. **Detect** – MediaPipe Hands finds 21 3D landmarks on your hand (wrist, knuckles, fingertips).
3. **Classify fingers** – We check whether each fingertip is above its second knuckle (y-axis comparison) to determine which fingers are "up".
4. **Recognise gesture** – A priority list in `GestureRecognizer.classify()` maps the finger pattern and pinch distances to a gesture name.
5. **Act** – `SystemController` calls PyAutoGUI to move the mouse or click, and a shell command to adjust volume.
6. **Display** – `Overlay` draws fingertip dots, the gesture label badge, click flash, FPS, and a volume bar on the frame.

---

## 💡 Improvement Ideas

| Idea | Approach |
|---|---|
| Double-click | Track two left-clicks within 300 ms |
| Drag & drop | Hold pinch and track movement |
| Multi-hand support | Set `max_num_hands=2` and assign roles per hand |
| Gesture calibration UI | Let the user set thresholds via sliders (`cv2.createTrackbar`) |
| Config file | Move all constants to a `config.yaml` loaded at startup |
| Virtual keyboard | Map gesture combos to keyboard shortcuts |
| Zoom | Two-hand spread gesture → Ctrl+scroll |
| Undo / Redo | Swipe gestures → Ctrl+Z / Ctrl+Y |
