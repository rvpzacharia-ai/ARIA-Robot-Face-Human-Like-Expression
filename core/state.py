# ─────────────────────────────────────────────────────────────────
#  core/state.py  —  Robot state machine (single source of truth)
# ─────────────────────────────────────────────────────────────────
import time
from enum import Enum, auto


class RobotState(Enum):
    IDLE      = auto()   # no one present, slow eye pan
    LISTENING = auto()   # person detected / mic active
    SPEAKING  = auto()   # TTS playing / mouth animates
    THINKING  = auto()   # processing (eyes look up-left)
    BLINKING  = auto()   # mid-blink (overlaid on any state)


class StateManager:
    """
    Lightweight state machine.
    Other modules read `.state` and call `.set()` to transition.
    """

    def __init__(self):
        self.state: RobotState      = RobotState.IDLE
        self.prev_state: RobotState = RobotState.IDLE
        self._changed_at: float     = time.time()
        self._pending_blink: bool   = False   # blink queued on top of current state

    # ── public API ──────────────────────────────────────────────

    def set(self, new_state: RobotState) -> None:
        if new_state != self.state:
            self.prev_state  = self.state
            self.state       = new_state
            self._changed_at = time.time()

    def time_in_state(self) -> float:
        """Seconds elapsed since last state transition."""
        return time.time() - self._changed_at

    def queue_blink(self) -> None:
        self._pending_blink = True

    def consume_blink(self) -> bool:
        """Returns True once, then resets the flag."""
        if self._pending_blink:
            self._pending_blink = False
            return True
        return False

    # ── convenience booleans ────────────────────────────────────

    @property
    def is_idle(self)      -> bool: return self.state == RobotState.IDLE
    @property
    def is_listening(self) -> bool: return self.state == RobotState.LISTENING
    @property
    def is_speaking(self)  -> bool: return self.state == RobotState.SPEAKING
    @property
    def is_thinking(self)  -> bool: return self.state == RobotState.THINKING
