# ─────────────────────────────────────────────
#  config/settings.py  —  all tunable constants
# ─────────────────────────────────────────────

# Window
WINDOW_TITLE   = "ARIA — Humanoid Robot Face"
WINDOW_W       = 800
WINDOW_H       = 600

# ── Colours (BGR) ──────────────────────────────
BG_COLOR         = (10,  10,  18)    # near-black navy
IRIS_COLOR       = (220, 160,  40)   # amber iris
PUPIL_COLOR      = (5,    5,  10)    # near-black pupil
SCLERA_COLOR     = (230, 230, 240)   # off-white sclera
EYELID_COLOR     = (18,  18,  28)    # dark eyelid
GLOW_COLOR       = (180, 100,  20)   # iris glow ring
MOUTH_COLOR      = (100, 200, 255)   # cyan mouth
PANEL_COLOR      = (20,  20,  35)    # HUD panel bg
TEXT_COLOR       = (100, 220, 255)   # cyan text
ACCENT_COLOR     = (220, 160,  40)   # amber accent

# ── Eye geometry ───────────────────────────────
EYE_W            = 120   # half-width of eye opening
EYE_H            = 70    # half-height of eye opening
EYE_Y            = 220   # vertical centre of both eyes
LEFT_EYE_X       = 260   # centre-x of left eye
RIGHT_EYE_X      = 540   # centre-x of right eye

IRIS_RADIUS      = 46
PUPIL_RADIUS     = 22
GLOW_RADIUS      = 54

# ── Blink timing ───────────────────────────────
BLINK_INTERVAL_MIN = 2.5   # seconds between blinks (min)
BLINK_INTERVAL_MAX = 5.5   # seconds between blinks (max)
BLINK_DURATION     = 0.13  # seconds for one blink

# ── Gaze ───────────────────────────────────────
GAZE_SMOOTH        = 0.08   # lerp factor — lower = smoother/slower
GAZE_MAX_OFFSET    = 28     # max pixel offset of iris from centre
SACCADE_CHANCE     = 0.003  # per-frame chance of random saccade

# ── Mouth ──────────────────────────────────────
MOUTH_Y            = 400
MOUTH_W            = 110
MOUTH_H_IDLE       = 6
MOUTH_H_SPEAK      = 28

# ── State machine ──────────────────────────────
# States: IDLE | LISTENING | SPEAKING | THINKING | BLINKING
IDLE_SCAN_SPEED    = 0.4   # rad/s for slow idle eye pan
