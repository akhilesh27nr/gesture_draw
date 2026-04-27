"""
Spark System — particle effects spawned while drawing.

Vectorised with NumPy for performance.
"""
import math
import random
import logging
import numpy as np
import cv2

logger = logging.getLogger(__name__)


class SparkSystem:
    """
    Manages spark particles using NumPy arrays for batch update/render.
    """

    def __init__(self, max_sparks=500):
        self._max = max_sparks
        # Columns: x, y, vx, vy, life, r, g, b
        self._data = np.zeros((0, 8), dtype=np.float32)

    def spawn(self, x, y, vx, vy, core, mid, n=5):
        new = np.zeros((n, 8), dtype=np.float32)
        for i in range(n):
            angle = random.uniform(-math.pi, math.pi)
            speed = random.uniform(1.5, 5.0)
            col = core if random.random() < 0.4 else mid
            new[i] = [
                float(x), float(y),
                vx * 0.4 + math.cos(angle) * speed,
                vy * 0.4 + math.sin(angle) * speed,
                random.uniform(0.6, 1.0),
                col[0], col[1], col[2],
            ]
        self._data = np.vstack([self._data, new]) if len(self._data) else new
        # Cap total
        if len(self._data) > self._max:
            self._data = self._data[-self._max:]

    def update_and_render(self, canvas):
        if len(self._data) == 0:
            return
        d = self._data
        # Physics update (vectorised)
        d[:, 0] += d[:, 2]          # x += vx
        d[:, 1] += d[:, 3]          # y += vy
        d[:, 2] *= 0.88             # drag
        d[:, 3] *= 0.88
        d[:, 3] += 0.12             # gravity
        d[:, 4] -= 0.055            # life decay

        # Cull dead
        alive = d[:, 4] > 0
        d = d[alive]
        self._data = d

        # Render
        for i in range(len(d)):
            alpha = d[i, 4]
            r, g, b = d[i, 5], d[i, 6], d[i, 7]
            col = (int(b * alpha), int(g * alpha), int(r * alpha))
            x1, y1 = int(d[i, 0]), int(d[i, 1])
            x2 = int(d[i, 0] - d[i, 2] * 2.5)
            y2 = int(d[i, 1] - d[i, 3] * 2.5)
            cv2.line(canvas, (x1, y1), (x2, y2), col, 1, cv2.LINE_AA)
            bright = (min(255, int(b*alpha*1.6)),
                      min(255, int(g*alpha*1.6)),
                      min(255, int(r*alpha*1.6)))
            cv2.circle(canvas, (x1, y1), 1, bright, -1, cv2.LINE_AA)

    def clear(self):
        self._data = np.zeros((0, 8), dtype=np.float32)

    @property
    def count(self):
        return len(self._data)
