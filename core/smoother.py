"""
Adaptive Smoother — exponential filter with velocity-based alpha.

Fast movements use lower alpha (smoother path).
Slow movements use higher alpha (tighter tracking).
"""
import logging
from utils import config_loader as cfg

logger = logging.getLogger(__name__)


class Smoother:
    """
    One-euro-inspired adaptive EMA smoother for fingertip tracking.
    """

    def __init__(self):
        self.prev = None
        self.vx = 0.0
        self.vy = 0.0

    def update(self, pt):
        """
        Smooth point *pt* (x, y) or None (lost tracking).
        Returns smoothed (x, y) or None.
        """
        if pt is None:
            self.prev = None
            return None

        if self.prev is None:
            self.prev = pt
            return pt

        alpha_fast = cfg.get("smoothing", "alpha_fast", 0.60)
        alpha_slow = cfg.get("smoothing", "alpha_slow", 0.25)
        vel_thresh = cfg.get("smoothing", "velocity_threshold", 30)

        self.vx = pt[0] - self.prev[0]
        self.vy = pt[1] - self.prev[1]
        vel = (self.vx ** 2 + self.vy ** 2) ** 0.5
        alpha = alpha_slow if vel > vel_thresh else alpha_fast

        sx = int(alpha * pt[0] + (1 - alpha) * self.prev[0])
        sy = int(alpha * pt[1] + (1 - alpha) * self.prev[1])
        self.prev = (sx, sy)
        return (sx, sy)

    def reset(self):
        """Clear state (e.g., on mode change)."""
        self.prev = None
        self.vx = 0.0
        self.vy = 0.0
