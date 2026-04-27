"""
Math Utilities — reusable geometry helpers.
"""
import math
import numpy as np


def distance(p1, p2):
    """Euclidean distance between two 2D points."""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.sqrt(dx * dx + dy * dy)


def distance_sq(p1, p2):
    """Squared Euclidean distance (avoids sqrt)."""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return dx * dx + dy * dy


def centroid(points):
    """Return (cx, cy) centroid of a list of (x,y) points."""
    if not points:
        return (0, 0)
    arr = np.array(points, dtype=np.float64)
    return (float(arr[:, 0].mean()), float(arr[:, 1].mean()))


def bounding_box(points):
    """Return (x_min, y_min, x_max, y_max)."""
    arr = np.array(points, dtype=np.float64)
    return (
        float(arr[:, 0].min()),
        float(arr[:, 1].min()),
        float(arr[:, 0].max()),
        float(arr[:, 1].max()),
    )


def path_length(points):
    """Total arc-length of a polyline."""
    if len(points) < 2:
        return 0.0
    arr = np.array(points, dtype=np.float64)
    diffs = np.diff(arr, axis=0)
    return float(np.sum(np.sqrt(np.sum(diffs ** 2, axis=1))))


def point_line_distance(p, a, b):
    """
    Perpendicular distance from point p to line segment a-b.
    """
    ax, ay = a
    bx, by = b
    px, py = p
    abx, aby = bx - ax, by - ay
    ab_sq = abx * abx + aby * aby
    if ab_sq < 1e-12:
        return distance(p, a)
    t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / ab_sq))
    proj_x = ax + t * abx
    proj_y = ay + t * aby
    return math.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)


def fit_circle(points):
    """
    Least-squares circle fit.
    Returns (cx, cy, radius).
    """
    arr = np.array(points, dtype=np.float64)
    x, y = arr[:, 0], arr[:, 1]
    # Build linear system:  Ax + By + C = -(x^2+y^2)
    A = np.column_stack([x, y, np.ones_like(x)])
    b = -(x ** 2 + y ** 2)
    try:
        result, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    except np.linalg.LinAlgError:
        cx, cy = centroid(points)
        return cx, cy, 1.0
    cx = -result[0] / 2
    cy = -result[1] / 2
    r = math.sqrt(max(0, cx ** 2 + cy ** 2 - result[2]))
    return cx, cy, r


def angle_between(v1, v2):
    """Angle in radians between two 2D vectors."""
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    m1 = math.sqrt(v1[0] ** 2 + v1[1] ** 2)
    m2 = math.sqrt(v2[0] ** 2 + v2[1] ** 2)
    if m1 < 1e-9 or m2 < 1e-9:
        return 0.0
    cos_a = max(-1.0, min(1.0, dot / (m1 * m2)))
    return math.acos(cos_a)
