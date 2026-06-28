# ─────────────────────────────────────────────────────────────────────
#  core/gaze.py  —  MediaPipe FaceMesh → normalised gaze vector
#
#  Returns a (gx, gy) in [-1, +1] representing where the robot's
#  eyes should point.  Falls back to idle slow-pan when no face found.
# ─────────────────────────────────────────────────────────────────────
import math
import time
import random
import numpy as np

try:
    import mediapipe as mp
    _MP_AVAILABLE = True
except ImportError:
    _MP_AVAILABLE = False

from config.settings import (
    GAZE_SMOOTH, GAZE_MAX_OFFSET, SACCADE_CHANCE, IDLE_SCAN_SPEED
)


class GazeTracker:
    """
    Tracks a human face via MediaPipe FaceMesh and outputs a
    smoothed gaze direction the renderer uses to move the pupils.

    Landmarks used:
      - Nose tip  (#4)      → face centre proxy
      - Left iris (#468)    → left eye centre
      - Right iris (#473)   → right eye centre
    """

    # FaceMesh landmark indices
    _NOSE_TIP   = 4
    _L_IRIS     = 468
    _R_IRIS     = 473

    def __init__(self):
        self._gx: float = 0.0   # smoothed gaze x  [-1, +1]
        self._gy: float = 0.0   # smoothed gaze y  [-1, +1]
        self._target_gx: float = 0.0
        self._target_gy: float = 0.0
        self._last_face_time: float = 0.0
        self._idle_phase: float = 0.0
        self._face_detected: bool = False

        if _MP_AVAILABLE:
            self._face_mesh = mp.solutions.face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,          # enables iris landmarks
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
        else:
            self._face_mesh = None
            print("[GazeTracker] mediapipe not found — running idle-only mode")

    # ── public ─────────────────────────────────────────────────────

    def update(self, frame_bgr: np.ndarray) -> tuple[float, float]:
        """
        Call once per frame with the raw webcam frame (BGR).
        Returns (gx, gy) in [-1, +1] range.
        """
        if self._face_mesh is not None:
            self._process_mediapipe(frame_bgr)
        else:
            self._face_detected = False

        if not self._face_detected:
            self._do_idle_pan()
        else:
            # smooth toward target using lerp
            self._gx += (self._target_gx - self._gx) * GAZE_SMOOTH
            self._gy += (self._target_gy - self._gy) * GAZE_SMOOTH

        # random micro-saccade for realism
        if random.random() < SACCADE_CHANCE:
            self._gx += random.uniform(-0.15, 0.15)
            self._gy += random.uniform(-0.08, 0.08)

        # clamp
        self._gx = max(-1.0, min(1.0, self._gx))
        self._gy = max(-1.0, min(1.0, self._gy))

        return self._gx, self._gy

    @property
    def face_detected(self) -> bool:
        return self._face_detected

    def pixel_offset(self) -> tuple[int, int]:
        """Convert normalised gaze to pixel offset for the renderer."""
        return (
            int(self._gx * GAZE_MAX_OFFSET),
            int(self._gy * GAZE_MAX_OFFSET),
        )

    def release(self):
        if self._face_mesh is not None:
            self._face_mesh.close()

    # ── private ────────────────────────────────────────────────────

    def _process_mediapipe(self, frame_bgr: np.ndarray):
        import cv2
        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self._face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            self._face_detected = False
            return

        self._face_detected = True
        self._last_face_time = time.time()
        lm = results.multi_face_landmarks[0].landmark

        # Use iris landmarks when available (refine_landmarks=True)
        try:
            lx = (lm[self._L_IRIS].x + lm[self._R_IRIS].x) / 2.0
            ly = (lm[self._L_IRIS].y + lm[self._R_IRIS].y) / 2.0
        except IndexError:
            lx = lm[self._NOSE_TIP].x
            ly = lm[self._NOSE_TIP].y

        # Map face centre to [-1, +1]
        # Face at frame centre → gaze (0, 0); face left → gaze left, etc.
        self._target_gx = (lx - 0.5) * 2.0
        self._target_gy = (ly - 0.5) * 2.0

    def _do_idle_pan(self):
        """Gentle slow eye pan when no face is detected."""
        self._idle_phase += 0.016 * IDLE_SCAN_SPEED   # ~60 fps tick
        self._gx += (math.sin(self._idle_phase) * 0.3 - self._gx) * 0.05
        self._gy += (math.sin(self._idle_phase * 0.4) * 0.15 - self._gy) * 0.05
