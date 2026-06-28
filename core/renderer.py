# ──────────────────────────────────────────────────────────────────────
#  core/renderer.py  —  Draws the animated robot face using OpenCV
#
#  Everything visual lives here.  Other modules just set state and gaze.
# ──────────────────────────────────────────────────────────────────────
import math
import time
import numpy as np
import cv2

from config.settings import *
from core.state import RobotState


class FaceRenderer:
    """
    Renders one frame of the robot face onto a (WINDOW_H × WINDOW_W) canvas.

    Call:
        canvas = renderer.render(gaze_x, gaze_y, blink_progress, state, fps)
    """

    def __init__(self):
        self._mouth_h: float = MOUTH_H_IDLE   # animated mouth height
        self._speak_phase: float = 0.0
        self._think_phase: float = 0.0
        self._scan_dots: list[tuple[int,int]] = []   # scanning fx in THINKING

    # ── main entry ─────────────────────────────────────────────────────

    def render(
        self,
        gaze_x: float,
        gaze_y: float,
        blink_progress: float,
        state: RobotState,
        fps: float = 0.0,
    ) -> np.ndarray:
        canvas = np.full((WINDOW_H, WINDOW_W, 3), BG_COLOR, dtype=np.uint8)

        self._draw_grid(canvas)
        self._draw_hud(canvas, state, fps)
        self._draw_eyes(canvas, gaze_x, gaze_y, blink_progress, state)
        self._draw_nose_bridge(canvas)
        self._draw_mouth(canvas, state)
        self._draw_status_dot(canvas, state)

        return canvas

    # ── sub-renderers ──────────────────────────────────────────────────

    def _draw_grid(self, c: np.ndarray):
        """Subtle scanline / grid overlay for sci-fi aesthetic."""
        for y in range(0, WINDOW_H, 40):
            cv2.line(c, (0, y), (WINDOW_W, y), (20, 20, 35), 1)
        for x in range(0, WINDOW_W, 40):
            cv2.line(c, (x, 0), (x, WINDOW_H), (20, 20, 35), 1)

    def _draw_hud(self, c: np.ndarray, state: RobotState, fps: float):
        """Top HUD bar — state label + FPS."""
        cv2.rectangle(c, (0, 0), (WINDOW_W, 36), PANEL_COLOR, -1)
        cv2.line(c, (0, 36), (WINDOW_W, 36), ACCENT_COLOR, 1)

        label_map = {
            RobotState.IDLE:      "IDLE",
            RobotState.LISTENING: "LISTENING",
            RobotState.SPEAKING:  "SPEAKING",
            RobotState.THINKING:  "THINKING",
            RobotState.BLINKING:  "BLINKING",
        }
        label = label_map.get(state, "UNKNOWN")
        cv2.putText(c, f"ARIA  |  {label}", (14, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, TEXT_COLOR, 1, cv2.LINE_AA)
        cv2.putText(c, f"{fps:.0f} FPS", (WINDOW_W - 80, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, ACCENT_COLOR, 1, cv2.LINE_AA)

        # corner brackets
        blen = 18
        for (x, y, sx, sy) in [(0,0,1,1),(WINDOW_W,0,-1,1),(0,WINDOW_H,1,-1),(WINDOW_W,WINDOW_H,-1,-1)]:
            cv2.line(c, (x, y), (x + sx*blen, y), ACCENT_COLOR, 2)
            cv2.line(c, (x, y), (x, y + sy*blen), ACCENT_COLOR, 2)

    def _draw_eyes(
        self,
        c: np.ndarray,
        gaze_x: float,
        gaze_y: float,
        blink_progress: float,
        state: RobotState,
    ):
        for cx in (LEFT_EYE_X, RIGHT_EYE_X):
            self._draw_single_eye(c, cx, EYE_Y, gaze_x, gaze_y, blink_progress, state)

    def _draw_single_eye(
        self,
        c: np.ndarray,
        cx: int,
        cy: int,
        gaze_x: float,
        gaze_y: float,
        blink_progress: float,
        state: RobotState,
    ):
        # ── gaze-driven iris offset ─────────────────────────────────
        offset_x = int(gaze_x * GAZE_MAX_OFFSET)
        offset_y = int(gaze_y * GAZE_MAX_OFFSET)

        # thinking: eyes look up-left
        if state == RobotState.THINKING:
            offset_x = int(-GAZE_MAX_OFFSET * 0.7)
            offset_y = int(-GAZE_MAX_OFFSET * 0.5)

        # ── eye opening height (blink collapses it) ─────────────────
        open_h = int(EYE_H * (1.0 - blink_progress))
        open_h = max(open_h, 2)

        # ── eye shape: rounded rectangle mask ──────────────────────
        # draw sclera
        cv2.ellipse(c, (cx, cy), (EYE_W, open_h), 0, 0, 360, SCLERA_COLOR, -1)

        # glow ring
        cv2.ellipse(c, (cx + offset_x, cy + offset_y),
                    (GLOW_RADIUS, GLOW_RADIUS), 0, 0, 360, GLOW_COLOR, 2)

        # iris
        cv2.ellipse(c, (cx + offset_x, cy + offset_y),
                    (IRIS_RADIUS, IRIS_RADIUS), 0, 0, 360, IRIS_COLOR, -1)

        # iris detail rings
        cv2.ellipse(c, (cx + offset_x, cy + offset_y),
                    (IRIS_RADIUS - 10, IRIS_RADIUS - 10), 0, 0, 360,
                    (int(IRIS_COLOR[0]*0.7), int(IRIS_COLOR[1]*0.7), 10), 2)

        # pupil
        cv2.ellipse(c, (cx + offset_x, cy + offset_y),
                    (PUPIL_RADIUS, PUPIL_RADIUS), 0, 0, 360, PUPIL_COLOR, -1)

        # specular highlight
        cv2.ellipse(c, (cx + offset_x - 8, cy + offset_y - 8),
                    (7, 5), 0, 0, 360, (240, 240, 240), -1)

        # ── eyelid overlay (closes eye during blink) ───────────────
        if blink_progress > 0.01:
            lid_h = int((EYE_H + 10) * blink_progress)
            # upper lid
            cv2.ellipse(c, (cx, cy - EYE_H + lid_h),
                        (EYE_W + 4, lid_h + 4), 0, 180, 360, EYELID_COLOR, -1)
            # lower lid
            cv2.ellipse(c, (cx, cy + EYE_H - lid_h),
                        (EYE_W + 4, lid_h + 4), 0, 0, 180, EYELID_COLOR, -1)

        # ── eye border ─────────────────────────────────────────────
        cv2.ellipse(c, (cx, cy), (EYE_W, open_h), 0, 0, 360, ACCENT_COLOR, 2)

    def _draw_nose_bridge(self, c: np.ndarray):
        """Minimal vertical line between eyes — robot nose bridge."""
        x = WINDOW_W // 2
        cv2.line(c, (x, EYE_Y + 20), (x, EYE_Y + 70), (40, 40, 60), 2)
        # nostrils
        for nx in (x - 14, x + 14):
            cv2.ellipse(c, (nx, EYE_Y + 72), (8, 5), 0, 0, 360, (40, 40, 60), -1)

    def _draw_mouth(self, c: np.ndarray, state: RobotState):
        """
        Mouth bar that animates open/closed based on state.
        Speaking  → oscillates open
        Idle/Rest → thin line
        """
        target_h = MOUTH_H_IDLE
        if state == RobotState.SPEAKING:
            self._speak_phase += 0.25
            target_h = MOUTH_H_IDLE + abs(math.sin(self._speak_phase)) * (MOUTH_H_SPEAK - MOUTH_H_IDLE)
        elif state == RobotState.LISTENING:
            # slight parting
            target_h = MOUTH_H_IDLE + 6

        # smooth
        self._mouth_h += (target_h - self._mouth_h) * 0.18

        mh = max(4, int(self._mouth_h))
        mx, my = WINDOW_W // 2, MOUTH_Y

        cv2.ellipse(c, (mx, my), (MOUTH_W, mh), 0, 0, 360, PANEL_COLOR, -1)
        cv2.ellipse(c, (mx, my), (MOUTH_W, mh), 0, 0, 360, MOUTH_COLOR, 2)

        # corner dots
        for dx in (-MOUTH_W, MOUTH_W):
            cv2.circle(c, (mx + dx, my), 5, ACCENT_COLOR, -1)

    def _draw_status_dot(self, c: np.ndarray, state: RobotState):
        """Pulsing dot — colour reflects state."""
        color_map = {
            RobotState.IDLE:      (60,  60, 80),
            RobotState.LISTENING: (20, 200, 100),
            RobotState.SPEAKING:  (100, 180, 255),
            RobotState.THINKING:  (220, 180, 50),
        }
        col = color_map.get(state, TEXT_COLOR)
        pulse = int(127 + 127 * math.sin(time.time() * 4))
        col = tuple(int(c * pulse / 255) for c in col)
        cv2.circle(c, (WINDOW_W - 20, WINDOW_H - 20), 8, col, -1)
