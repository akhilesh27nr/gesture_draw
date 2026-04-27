"""
Neon Stroke Renderer — smooth continuous gradient + dense Catmull-Rom spline.

Uses cv2.polylines for seamless joints (no cuts between segments).
"""
import cv2
import numpy as np
import logging
from utils import config_loader as cfg

logger = logging.getLogger(__name__)


def _cr_segment(p0, p1, p2, p3, steps=8):
    """Catmull-Rom spline for one segment with high density."""
    out = []
    for i in range(steps + 1):
        t = i / steps; t2 = t*t; t3 = t2*t
        x = 0.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
        y = 0.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
        out.append((int(round(x)), int(round(y))))
    return out


def spline(pts, steps=None):
    """Full Catmull-Rom spline through control points → dense point list."""
    if steps is None:
        steps = cfg.get("drawing", "spline_steps", 8)
    if len(pts) < 2:
        return list(pts)
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        out.extend(_cr_segment(p[i-1], p[i], p[i+1], p[i+2], steps))
    # Remove consecutive duplicates to avoid zero-length segments
    if out:
        deduped = [out[0]]
        for pt in out[1:]:
            if pt != deduped[-1]:
                deduped.append(pt)
        return deduped
    return out


def draw_neon_stroke(canvas, pts, core, mid, glow):
    """
    Smooth continuous neon stroke using cv2.polylines (no segment cuts).
      Layer 1: dim glow halo
      Layer 2: saturated mid
      Layer 3: bright crisp core
    """
    if len(pts) < 2:
        return
    glow_off = cfg.get("drawing", "glow_offset", 2)
    mid_off = cfg.get("drawing", "mid_offset", 1)
    dense = spline(pts)
    if len(dense) < 2:
        return

    # Convert to numpy array for cv2.polylines (seamless joins)
    arr = np.array(dense, dtype=np.int32).reshape((-1, 1, 2))

    # Layer 1: outer glow halo
    cv2.polylines(canvas, [arr], False, tuple(glow),
                  1 + glow_off, cv2.LINE_AA)
    # Layer 2: saturated mid
    cv2.polylines(canvas, [arr], False, tuple(mid),
                  max(1, 1 + mid_off), cv2.LINE_AA)
    # Layer 3: bright crisp core — always 1px
    cv2.polylines(canvas, [arr], False, tuple(core),
                  1, cv2.LINE_AA)


def draw_neon_stroke_live(canvas, pts, core, mid, glow):
    """
    Draw the in-progress stroke as a smooth temporary overlay.
    Same as draw_neon_stroke but designed for per-frame live preview.
    Uses polylines for seamless rendering without cuts.
    """
    if len(pts) < 2:
        return
    glow_off = cfg.get("drawing", "glow_offset", 2)
    mid_off = cfg.get("drawing", "mid_offset", 1)

    # For short strokes, interpolate directly without full spline
    if len(pts) < 4:
        arr = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
    else:
        dense = spline(pts)
        if len(dense) < 2:
            return
        arr = np.array(dense, dtype=np.int32).reshape((-1, 1, 2))

    cv2.polylines(canvas, [arr], False, tuple(glow),
                  1 + glow_off, cv2.LINE_AA)
    cv2.polylines(canvas, [arr], False, tuple(mid),
                  max(1, 1 + mid_off), cv2.LINE_AA)
    cv2.polylines(canvas, [arr], False, tuple(core),
                  1, cv2.LINE_AA)
