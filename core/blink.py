# ──────────────────────────────────────────────────────────────────
#  core/blink.py  —  Natural blink scheduler & animation progress
# ──────────────────────────────────────────────────────────────────
import time
import random
from config.settings import (
    BLINK_INTERVAL_MIN, BLINK_INTERVAL_MAX, BLINK_DURATION
)


class BlinkController:
    """
    Schedules random blinks and exposes `progress` in [0, 1]
    where 0.5 = fully closed, 0 = fully open.

    Usage:
        bc = BlinkController()
        while True:
            bc.tick()
            if bc.is_blinking:
                eyelid_close = bc.progress   # 0→1→0 over blink
    """

    def __init__(self):
        self._next_blink: float = self._schedule()
        self._blink_start: float | None = None
        self.is_blinking: bool = False
        self.progress: float = 0.0   # 0 = open, 1 = fully closed

    # ── public ──────────────────────────────────────────────────

    def tick(self) -> None:
        now = time.time()

        # Trigger new blink
        if not self.is_blinking and now >= self._next_blink:
            self.is_blinking = True
            self._blink_start = now

        # Animate blink
        if self.is_blinking and self._blink_start is not None:
            elapsed = now - self._blink_start
            half    = BLINK_DURATION / 2.0

            if elapsed < half:
                # closing: 0 → 1
                self.progress = elapsed / half
            elif elapsed < BLINK_DURATION:
                # opening: 1 → 0
                self.progress = 1.0 - (elapsed - half) / half
            else:
                # done
                self.progress   = 0.0
                self.is_blinking = False
                self._next_blink = self._schedule()

    def force_blink(self) -> None:
        """Trigger an immediate blink regardless of schedule."""
        if not self.is_blinking:
            self.is_blinking = True
            self._blink_start = time.time()

    # ── private ─────────────────────────────────────────────────

    @staticmethod
    def _schedule() -> float:
        interval = random.uniform(BLINK_INTERVAL_MIN, BLINK_INTERVAL_MAX)
        return time.time() + interval
