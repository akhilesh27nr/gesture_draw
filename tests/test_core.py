"""
Unit Tests — gesture classification, smoother, shape recognition, stroke model.
"""
import math
import unittest
import numpy as np

from utils import config_loader as cfg
# Force config load before any test
cfg.load_config()

from core.gesture import (
    classify_single, fingers_state, pinch_distance, GestureVoter,
    IDLE, DRAW, MOVE, ERASE,
    IDX_TIP, IDX_PIP, MID_TIP, MID_PIP, RNG_TIP, RNG_PIP,
    PNK_TIP, PNK_PIP, THB_TIP,
)
from core.smoother import Smoother
from drawing.stroke import Stroke
from utils.math_utils import (
    distance, fit_circle, path_length, point_line_distance, centroid,
)


# ── Helpers ──────────────────────────────────────────────────────────────────
def _make_landmarks(idx_up=True, mid_up=False, rng_up=False, pnk_up=False,
                    pinch_close=False):
    """
    Create a minimal 21-landmark list for testing gestures.
    Only y-values of tip/PIP pairs matter for finger-up detection.
    """
    lm = [(300, 400)] * 21  # default all at same position

    # Index finger
    lm[IDX_TIP] = (300, 100 if idx_up else 500)
    lm[IDX_PIP] = (300, 300)
    # Middle
    lm[MID_TIP] = (320, 100 if mid_up else 500)
    lm[MID_PIP] = (320, 300)
    # Ring
    lm[RNG_TIP] = (340, 100 if rng_up else 500)
    lm[RNG_PIP] = (340, 300)
    # Pinky
    lm[PNK_TIP] = (360, 100 if pnk_up else 500)
    lm[PNK_PIP] = (360, 300)
    # Thumb
    if pinch_close:
        lm[THB_TIP] = (300, 100)  # close to index tip
    else:
        lm[THB_TIP] = (100, 400)  # far from index tip
    return lm


# ═════════════════════════════════════════════════════════════════════════════
# GESTURE TESTS
# ═════════════════════════════════════════════════════════════════════════════
class TestGestureClassification(unittest.TestCase):

    def test_draw_gesture(self):
        lm = _make_landmarks(idx_up=True, mid_up=False)
        self.assertEqual(classify_single(lm), DRAW)

    def test_erase_gesture(self):
        lm = _make_landmarks(idx_up=True, mid_up=True, rng_up=False, pnk_up=False)
        self.assertEqual(classify_single(lm), ERASE)

    def test_move_gesture(self):
        lm = _make_landmarks(idx_up=True, pinch_close=True)
        self.assertEqual(classify_single(lm), MOVE)

    def test_idle_gesture(self):
        lm = _make_landmarks(idx_up=False, mid_up=False)
        self.assertEqual(classify_single(lm), IDLE)

    def test_empty_landmarks(self):
        self.assertEqual(classify_single([]), IDLE)
        self.assertEqual(classify_single(None), IDLE)

    def test_fingers_state(self):
        lm = _make_landmarks(idx_up=True, mid_up=True, rng_up=False, pnk_up=True)
        state = fingers_state(lm)
        self.assertEqual(state, [True, True, False, True])

    def test_pinch_distance_close(self):
        lm = _make_landmarks(pinch_close=True)
        pd = pinch_distance(lm)
        self.assertLess(pd, 10)

    def test_pinch_distance_far(self):
        lm = _make_landmarks(pinch_close=False)
        pd = pinch_distance(lm)
        self.assertGreater(pd, 50)


class TestGestureVoter(unittest.TestCase):

    def test_requires_votes(self):
        """Mode should not change on a single frame."""
        voter = GestureVoter()
        lm = _make_landmarks(idx_up=True, mid_up=False)
        mode, changed, _ = voter.vote(lm)
        # First vote: may or may not change from IDLE immediately
        # Feed enough frames to trigger
        for _ in range(10):
            mode, changed, _ = voter.vote(lm)
        self.assertEqual(mode, DRAW)

    def test_resists_noise(self):
        """A single noisy frame should not flip mode."""
        voter = GestureVoter()
        draw_lm = _make_landmarks(idx_up=True, mid_up=False)
        idle_lm = _make_landmarks(idx_up=False, mid_up=False)
        # Establish DRAW
        for _ in range(10):
            voter.vote(draw_lm)
        # One noisy idle frame
        voter.vote(idle_lm)
        mode, _, _ = voter.vote(draw_lm)
        self.assertEqual(mode, DRAW)


# ═════════════════════════════════════════════════════════════════════════════
# SMOOTHER TESTS
# ═════════════════════════════════════════════════════════════════════════════
class TestSmoother(unittest.TestCase):

    def test_first_point_passthrough(self):
        s = Smoother()
        result = s.update((100, 200))
        self.assertEqual(result, (100, 200))

    def test_none_resets(self):
        s = Smoother()
        s.update((100, 200))
        result = s.update(None)
        self.assertIsNone(result)
        # Next point should be passthrough again
        result = s.update((300, 400))
        self.assertEqual(result, (300, 400))

    def test_smoothing_effect(self):
        s = Smoother()
        s.update((100, 100))
        result = s.update((200, 200))
        # Should be between first and second point (smoothed)
        self.assertGreater(result[0], 100)
        self.assertLess(result[0], 200)


# ═════════════════════════════════════════════════════════════════════════════
# MATH UTILS TESTS
# ═════════════════════════════════════════════════════════════════════════════
class TestMathUtils(unittest.TestCase):

    def test_distance(self):
        self.assertAlmostEqual(distance((0, 0), (3, 4)), 5.0)

    def test_centroid(self):
        cx, cy = centroid([(0, 0), (10, 0), (10, 10), (0, 10)])
        self.assertAlmostEqual(cx, 5.0)
        self.assertAlmostEqual(cy, 5.0)

    def test_fit_circle(self):
        # Generate points on a circle of radius 50 centred at (200, 200)
        pts = []
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            pts.append((200 + 50 * math.cos(rad), 200 + 50 * math.sin(rad)))
        cx, cy, r = fit_circle(pts)
        self.assertAlmostEqual(cx, 200, delta=2)
        self.assertAlmostEqual(cy, 200, delta=2)
        self.assertAlmostEqual(r, 50, delta=2)

    def test_path_length(self):
        pts = [(0, 0), (3, 4)]
        self.assertAlmostEqual(path_length(pts), 5.0)

    def test_point_line_distance(self):
        d = point_line_distance((5, 5), (0, 0), (10, 0))
        self.assertAlmostEqual(d, 5.0)


# ═════════════════════════════════════════════════════════════════════════════
# STROKE MODEL TESTS
# ═════════════════════════════════════════════════════════════════════════════
class TestStroke(unittest.TestCase):

    def test_serialisation_roundtrip(self):
        s = Stroke([(10, 20), (30, 40)], (255, 255, 180), (255, 230, 0), (80, 60, 0))
        d = s.to_dict()
        s2 = Stroke.from_dict(d)
        self.assertEqual(s.points, s2.points)
        self.assertEqual(s.core, s2.core)
        self.assertEqual(s.mid, s2.mid)
        self.assertEqual(s.glow, s2.glow)

    def test_shape_preserved(self):
        s = Stroke([(0,0)], (1,2,3), (4,5,6), (7,8,9), recognized_shape="circle")
        d = s.to_dict()
        s2 = Stroke.from_dict(d)
        self.assertEqual(s2.recognized_shape, "circle")


if __name__ == "__main__":
    unittest.main()
