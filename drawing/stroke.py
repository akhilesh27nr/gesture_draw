"""
Stroke Data Model — immutable record of a completed stroke.

Stores raw points and colour info.  Optionally caches a rendered image.
"""
import json
import logging
import numpy as np

logger = logging.getLogger(__name__)


class Stroke:
    """
    A single completed drawing stroke.

    Attributes
    ----------
    points : list[tuple[int,int]]
    core   : tuple  – BGR colour for hot core
    mid    : tuple  – BGR colour for saturated mid
    glow   : tuple  – BGR colour for dim halo
    cache  : np.ndarray | None – pre-rendered BGRA image (optional)
    recognized_shape : str | None – "circle", "line", "rectangle", or None
    """

    __slots__ = ("points", "core", "mid", "glow", "cache", "recognized_shape")

    def __init__(self, points, core, mid, glow, recognized_shape=None):
        self.points = list(points)
        self.core = tuple(core)
        self.mid = tuple(mid)
        self.glow = tuple(glow)
        self.cache = None
        self.recognized_shape = recognized_shape

    # ── Serialisation ────────────────────────────────────────────────────────

    def to_dict(self):
        return {
            "points": self.points,
            "core": list(self.core),
            "mid": list(self.mid),
            "glow": list(self.glow),
            "shape": self.recognized_shape,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            points=[tuple(p) for p in d["points"]],
            core=tuple(d["core"]),
            mid=tuple(d["mid"]),
            glow=tuple(d["glow"]),
            recognized_shape=d.get("shape"),
        )


def save_strokes(strokes, path):
    """Save list of Stroke to JSON."""
    data = [s.to_dict() for s in strokes]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Saved %d strokes → %s", len(strokes), path)


def load_strokes(path):
    """Load list of Stroke from JSON."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    strokes = [Stroke.from_dict(d) for d in data]
    logger.info("Loaded %d strokes ← %s", len(strokes), path)
    return strokes
