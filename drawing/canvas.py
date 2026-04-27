"""
Canvas — manages the drawing surface, undo, erase, move, stroke cache.
"""
import os
import logging
import numpy as np
import cv2

from utils import config_loader as cfg
from drawing.stroke import Stroke, save_strokes, load_strokes
from drawing.renderer import draw_neon_stroke

logger = logging.getLogger(__name__)


class Canvas:
    def __init__(self):
        w = cfg.get("canvas", "width", 1280)
        h = cfg.get("canvas", "height", 720)
        self._w = w
        self._h = h
        self.surface = np.zeros((h, w, 3), dtype=np.uint8)
        self.strokes: list[Stroke] = []
        self._redo_stack: list[Stroke] = []
        self._use_cache = cfg.get("performance", "stroke_cache", True)

    # ── Commit stroke ────────────────────────────────────────────────────
    def commit_stroke(self, points, core, mid, glow):
        if len(points) < 2:
            return
        stroke = Stroke(points, core, mid, glow)
        self.strokes.append(stroke)
        self._redo_stack.clear()
        draw_neon_stroke(self.surface, stroke.points,
                         stroke.core, stroke.mid, stroke.glow)

    # ── Undo / Redo ──────────────────────────────────────────────────────
    def undo(self):
        if not self.strokes:
            return False
        stroke = self.strokes.pop()
        self._redo_stack.append(stroke)
        self._rebuild()
        logger.info("Undo (remaining: %d, redo: %d)", len(self.strokes), len(self._redo_stack))
        return True

    def redo(self):
        if not self._redo_stack:
            return False
        stroke = self._redo_stack.pop()
        self.strokes.append(stroke)
        draw_neon_stroke(self.surface, stroke.points,
                         stroke.core, stroke.mid, stroke.glow)
        logger.info("Redo (total: %d, redo left: %d)", len(self.strokes), len(self._redo_stack))
        return True

    def clear(self):
        self.strokes.clear()
        self._redo_stack.clear()
        self.surface[:] = 0
        logger.info("Canvas cleared.")

    # ── Erase ────────────────────────────────────────────────────────────
    def erase_at(self, tip, radius=None):
        r = radius if radius is not None else cfg.get("drawing", "erase_radius", 35)
        cv2.circle(self.surface, tip, r, (0, 0, 0), -1)
        r2 = r * r
        self.strokes = [
            Stroke(
                [p for p in s.points if (p[0]-tip[0])**2 + (p[1]-tip[1])**2 > r2],
                s.core, s.mid, s.glow,
            )
            for s in self.strokes
            if sum(1 for p in s.points if (p[0]-tip[0])**2 + (p[1]-tip[1])**2 > r2) > 1
        ]

    # ── Move (pan) ───────────────────────────────────────────────────────
    def pan(self, dx, dy, snapshot):
        self.surface = cv2.warpAffine(
            snapshot, np.float32([[1, 0, dx], [0, 1, dy]]),
            (self._w, self._h),
        )

    def snapshot(self):
        return self.surface.copy()

    # ── Rebuild (for undo) ───────────────────────────────────────────────
    def _rebuild(self):
        self.surface[:] = 0
        for stroke in self.strokes:
            draw_neon_stroke(self.surface, stroke.points,
                             stroke.core, stroke.mid, stroke.glow)

    # ── Save / Load ──────────────────────────────────────────────────────
    def save_image(self, path=None):
        save_dir = cfg.get("save", "default_dir", "saved")
        os.makedirs(save_dir, exist_ok=True)
        if path is None:
            import time
            ts = time.strftime("%Y%m%d_%H%M%S")
            fmt = cfg.get("save", "image_format", "png")
            path = os.path.join(save_dir, f"drawing_{ts}.{fmt}")
        cv2.imwrite(path, self.surface)
        logger.info("Canvas saved → %s", path)
        return path

    def save_strokes_json(self, path=None):
        save_dir = cfg.get("save", "default_dir", "saved")
        os.makedirs(save_dir, exist_ok=True)
        if path is None:
            import time
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(save_dir, f"strokes_{ts}.json")
        save_strokes(self.strokes, path)
        return path

    def load_strokes_json(self, path):
        self.strokes = load_strokes(path)
        self._rebuild()
