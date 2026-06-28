#!/usr/bin/env python3
# ══════════════════════════════════════════════════════════════════════
#  main.py  —  ARIA Humanoid Robot Face  (Feature #9: Human Expression)
#
#  Workflow:
#    pip install -r requirements.txt
#    python main.py
#
#  Keys (while window is focused):
#    Q  — quit
#    I  — force IDLE state
#    L  — force LISTENING state
#    S  — force SPEAKING state
#    T  — force THINKING state
#    B  — force a blink
# ══════════════════════════════════════════════════════════════════════
import time
import sys
import cv2

from config.settings import WINDOW_TITLE, WINDOW_W, WINDOW_H
from core.state    import StateManager, RobotState
from core.gaze     import GazeTracker
from core.blink    import BlinkController
from core.renderer import FaceRenderer


# ── demo state cycle (auto-advances every N seconds) ─────────────────
DEMO_STATES  = [RobotState.IDLE, RobotState.LISTENING,
                RobotState.SPEAKING, RobotState.THINKING]
DEMO_SECONDS = 4.0   # seconds per state in auto-demo mode


def main():
    # ── open webcam ──────────────────────────────────────────────────
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[main] No webcam found — running in no-camera mode")
        cap = None

    # ── init subsystems ──────────────────────────────────────────────
    state_mgr = StateManager()
    gaze      = GazeTracker()
    blinker   = BlinkController()
    renderer  = FaceRenderer()

    # ── window ───────────────────────────────────────────────────────
    cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_TITLE, WINDOW_W, WINDOW_H)

    # ── FPS tracking ─────────────────────────────────────────────────
    fps        = 0.0
    frame_count = 0
    fps_timer  = time.time()

    # ── auto-demo cycle ──────────────────────────────────────────────
    demo_idx   = 0
    demo_timer = time.time()
    auto_demo  = True   # set False to disable auto cycling

    print("="*55)
    print("  ARIA — Humanoid Robot Face")
    print("  Keys: Q=quit  I=idle  L=listen  S=speak  T=think  B=blink")
    print("="*55)

    while True:
        loop_start = time.time()

        # ── grab webcam frame ─────────────────────────────────────────
        frame = None
        if cap is not None:
            ok, frame = cap.read()
            if not ok:
                frame = None

        # ── gaze from camera ─────────────────────────────────────────
        if frame is not None:
            gx, gy = gaze.update(frame)
            # auto switch to LISTENING when face detected
            if gaze.face_detected and state_mgr.is_idle and not auto_demo:
                state_mgr.set(RobotState.LISTENING)
        else:
            gx, gy = gaze.update(
                __import__("numpy").zeros((480, 640, 3), dtype=__import__("numpy").uint8)
            )

        # ── blink tick ───────────────────────────────────────────────
        blinker.tick()

        # ── auto-demo state cycle ─────────────────────────────────────
        if auto_demo and (time.time() - demo_timer) >= DEMO_SECONDS:
            demo_idx = (demo_idx + 1) % len(DEMO_STATES)
            state_mgr.set(DEMO_STATES[demo_idx])
            demo_timer = time.time()
            print(f"  [demo] → {DEMO_STATES[demo_idx].name}")

        # ── render ────────────────────────────────────────────────────
        canvas = renderer.render(
            gx, gy,
            blinker.progress,
            state_mgr.state,
            fps,
        )

        # ── optional: small webcam PiP (top-right) ───────────────────
        if frame is not None:
            pip = cv2.resize(frame, (160, 120))
            canvas[45:165, WINDOW_W-165:WINDOW_W-5] = pip
            cv2.rectangle(canvas,
                          (WINDOW_W-166, 44), (WINDOW_W-4, 166),
                          (60, 60, 80), 1)

        cv2.imshow(WINDOW_TITLE, canvas)

        # ── keyboard ──────────────────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('i'):
            auto_demo = False; state_mgr.set(RobotState.IDLE)
        elif key == ord('l'):
            auto_demo = False; state_mgr.set(RobotState.LISTENING)
        elif key == ord('s'):
            auto_demo = False; state_mgr.set(RobotState.SPEAKING)
        elif key == ord('t'):
            auto_demo = False; state_mgr.set(RobotState.THINKING)
        elif key == ord('b'):
            blinker.force_blink()
        elif key == ord('d'):
            auto_demo = True;  demo_timer = time.time()
            print("  [demo] auto-cycle ON")

        # ── FPS counter ───────────────────────────────────────────────
        frame_count += 1
        if time.time() - fps_timer >= 1.0:
            fps        = frame_count / (time.time() - fps_timer)
            frame_count = 0
            fps_timer  = time.time()

    # ── cleanup ───────────────────────────────────────────────────────
    if cap is not None:
        cap.release()
    gaze.release()
    cv2.destroyAllWindows()
    print("ARIA shut down cleanly.")


if __name__ == "__main__":
    main()
