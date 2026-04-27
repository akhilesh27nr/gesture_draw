"""
Gesture Classification — rule-based + temporal voting.

Classifies hand landmark poses into one of:
  IDLE, DRAW, ERASE, MOVE
"""
import logging
from collections import deque

from utils import config_loader as cfg

logger = logging.getLogger(__name__)

# ── Gesture mode constants ────────────────────────────────────────────────────
IDLE  = "IDLE"
DRAW  = "DRAW"
MOVE  = "MOVE"
ERASE = "ERASE"

MODE_COLOR = {
    IDLE:  ( 70,  70,  70),
    DRAW:  (255, 230,   0),
    MOVE:  (  0, 210, 130),
    ERASE: (150, 100, 240),
}

# ── Landmark indices ──────────────────────────────────────────────────────────
IDX_TIP, IDX_PIP = 8,  6
MID_TIP, MID_PIP = 12, 10
RNG_TIP, RNG_PIP = 16, 14
PNK_TIP, PNK_PIP = 20, 18
THB_TIP           = 4


def fingers_state(lm):
    """
    Return [index_up, middle_up, ring_up, pinky_up] booleans.
    A finger is "up" when its tip is above (lower y) its PIP joint.
    """
    return [
        lm[IDX_TIP][1] < lm[IDX_PIP][1],
        lm[MID_TIP][1] < lm[MID_PIP][1],
        lm[RNG_TIP][1] < lm[RNG_PIP][1],
        lm[PNK_TIP][1] < lm[PNK_PIP][1],
    ]


def pinch_distance(lm):
    """Euclidean distance between index tip and thumb tip."""
    dx = lm[IDX_TIP][0] - lm[THB_TIP][0]
    dy = lm[IDX_TIP][1] - lm[THB_TIP][1]
    return (dx * dx + dy * dy) ** 0.5


def classify_single(lm):
    """Classify a single frame's landmarks into a gesture mode."""
    if not lm:
        return IDLE
    pinch_px = cfg.get("gesture", "pinch_threshold", 58)
    idx, mid, rng, pnk = fingers_state(lm)
    pd = pinch_distance(lm)
    if idx and pd < pinch_px:
        return MOVE
    if idx and mid and not rng and not pnk:
        return ERASE
    if idx and not mid:
        return DRAW
    return IDLE


class GestureVoter:
    """
    Temporal voting filter — requires VOTE_NEED out of VOTE_WIN frames
    to agree before switching gesture mode.  Prevents jitter.
    """

    def __init__(self):
        win  = cfg.get("gesture", "vote_window", 6)
        self._need = cfg.get("gesture", "vote_need", 4)
        self._buf  = deque(maxlen=win)
        self.mode  = IDLE

    def vote(self, lm):
        """
        Feed new landmarks, return (new_mode, changed, vote_counts).
        """
        raw = classify_single(lm)
        self._buf.append(raw)

        counts = {IDLE: 0, DRAW: 0, MOVE: 0, ERASE: 0}
        for g in self._buf:
            counts[g] += 1

        winner = max(counts, key=counts.get)
        changed = False

        if counts[winner] >= self._need and winner != self.mode:
            logger.debug("Gesture changed: %s → %s (votes: %s)", self.mode, winner, counts)
            self.mode = winner
            changed = True

        return self.mode, changed, counts
