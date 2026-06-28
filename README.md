# ARIA — Humanoid Robot Face 🤖
**Feature #9 · Human-Like Expression**  
*Animated robot face with real-time gaze tracking, natural blinking, and state-driven expressions*

---

## What This Does

| Behaviour | How It Works |
|---|---|
| 👁️ **Gaze tracking** | MediaPipe FaceMesh detects your face → pupils follow you in real time |
| 😑 **Natural blinking** | Random blinks every 2.5–5.5 s, 130 ms duration |
| 🔄 **State machine** | IDLE / LISTENING / SPEAKING / THINKING — each changes eye shape & mouth |
| 💬 **Mouth animation** | Oscillates open when SPEAKING, thin line at IDLE |
| ✨ **Micro-saccades** | Tiny random pupil jumps for biological realism |
| 🖥️ **Webcam PiP** | Live camera preview inset top-right so you can verify face tracking |
| 🎮 **Keyboard demo** | Press keys to force states — perfect for tutor demo |

---

## Tech Stack

| Layer | Tool | Why |
|---|---|---|
| **Face detection** | MediaPipe FaceMesh 0.10 | 468 landmarks + iris, runs at 30 fps on CPU alone |
| **Rendering** | OpenCV 4.9 | Pure CPU draw calls, zero GPU required, Pi 5 safe |
| **Numerics** | NumPy 1.26 | Canvas array ops |
| **Language** | Python 3.11+ | Standard on Pi 5 OS |

**No heavy models. No internet. No GPU required.** Runs on laptop and Pi 5 identically.

---

## Project Structure

```
robot_face/
├── main.py               ← entry point, main loop
├── requirements.txt      ← pip deps
├── config/
│   ├── __init__.py
│   └── settings.py       ← ALL tunable constants (colours, sizes, timing)
└── core/
    ├── __init__.py
    ├── state.py           ← RobotState enum + StateManager
    ├── gaze.py            ← MediaPipe FaceMesh → (gx, gy) gaze vector
    ├── blink.py           ← blink scheduler + animation progress
    └── renderer.py        ← draws face onto OpenCV canvas each frame
```

---

## Setup & Run

### 1 — Prerequisites
- Python 3.11 or newer ([python.org](https://python.org))
- A working webcam (built-in is fine)

### 2 — Clone / create folder
```bash
git clone https://github.com/<your-username>/aria-robot-face.git
cd aria-robot-face
```

### 3 — Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Pi 5
source venv/bin/activate
```

### 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### 5 — Run
```bash
python main.py
```

A window titled **ARIA — Humanoid Robot Face** opens.  
Move your face in front of the webcam — the eyes will follow you.

---

## Keyboard Controls (while window is focused)

| Key | Action |
|---|---|
| `Q` | Quit |
| `I` | Force **IDLE** state |
| `L` | Force **LISTENING** state |
| `S` | Force **SPEAKING** state |
| `T` | Force **THINKING** state |
| `B` | Trigger an immediate blink |
| `D` | Resume auto-demo cycle |

Auto-demo cycles through all 4 states every 4 seconds by default — great for a tutor demo with no input needed.

---

## Tuning (config/settings.py)

| Constant | Default | Effect |
|---|---|---|
| `BLINK_INTERVAL_MIN/MAX` | 2.5 / 5.5 s | How often the robot blinks |
| `BLINK_DURATION` | 0.13 s | How fast the blink is |
| `GAZE_SMOOTH` | 0.08 | Pupil tracking speed (lower = slower/smoother) |
| `GAZE_MAX_OFFSET` | 28 px | How far pupils can move |
| `SACCADE_CHANCE` | 0.003 | Frequency of micro-saccades |
| `IRIS_COLOR` | amber | Change eye colour |
| `DEMO_SECONDS` (main.py) | 4 s | Auto-demo state hold duration |

---

## Pi 5 Integration Notes

1. Install same deps: `pip install -r requirements.txt` (MediaPipe has an ARM wheel)
2. Connect LCD display and USB webcam
3. Set `WINDOW_W / WINDOW_H` in `settings.py` to match your display resolution
4. Run `python main.py` — identical behaviour

MediaPipe FaceMesh runs at ~15–20 fps on Pi 5, which is smooth enough for real-time gaze.

---

## Roadmap (next features to add)

- [ ] **#10 Greetings** — plug in face recognition → say name on detection
- [ ] **#1 Voice Commands** — Vosk offline STT → state transitions on speech
- [ ] **#2 Conversation** — LLM API → talking robot with mouth sync
- [ ] **#5 Emotion Recognition** — MobileNetV2 TFLite → eye shape reacts to user emotion

---

## GitHub Push (first time)

```bash
git init
git add .
git commit -m "feat: ARIA robot face — Feature #9 Human-Like Expression"
git branch -M main
git remote add origin https://github.com/<your-username>/aria-robot-face.git
git push -u origin main
```

---

## Author
Rifa V P — M.Tech Data Science, RGI Kottayam (KTU)  
Humanoid Robot Project · 2026
