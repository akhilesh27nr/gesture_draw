"""
Neon Gesture Drawing — Main Orchestrator
=========================================
GESTURES:
  DRAW   -> index finger only          -> neon gradient stroke + sparks
  ERASE  -> index + middle fingers up  -> circular eraser
  MOVE   -> pinch (index + thumb)      -> pan canvas

Keys:
  U = undo   R = redo   C = clear   S = skeleton toggle
  K = next colour   L = prev colour   +/- = eraser size
  P = save PNG   J = save JSON   Q/ESC = quit
"""
import sys
import os
import time
import logging

import cv2
import numpy as np

from utils import config_loader as cfg
from core.tracker import HandTracker
from core.gesture import (
    GestureVoter, fingers_state, pinch_distance,
    IDLE, DRAW, MOVE, ERASE, IDX_TIP,
)
from core.smoother import Smoother
from drawing.canvas import Canvas
from drawing.renderer import draw_neon_stroke_live
from drawing.sparks import SparkSystem
from ui.hud import draw_skeleton, draw_hud, draw_cursor, draw_notification
from ui.controls import process_key, KeyAction


def _setup_logging():
    level_str = cfg.get("logging", "level", "INFO")
    level = getattr(logging, level_str.upper(), logging.INFO)
    log_file = cfg.get("logging", "file")
    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
    )


def _build_color_names():
    """Build ordered list of available palette names from config."""
    colors = cfg.get("colors")
    # Exclude 'active' key — everything else is a palette
    return [k for k in colors if k != "active" and isinstance(colors[k], dict)]


def _get_palette(name):
    """Return (core, mid, glow) tuples for a palette name."""
    pal = cfg.get("colors").get(name)
    return tuple(pal["core"]), tuple(pal["mid"]), tuple(pal["glow"])


def main():
    # Load config first
    cfg.load_config()
    _setup_logging()
    logger = logging.getLogger("gesture_draw.main")

    # Color system
    color_names = _build_color_names()
    active_name = cfg.get("colors", "active", "cyan")
    color_idx = color_names.index(active_name) if active_name in color_names else 0
    active_core, active_mid, active_glow = _get_palette(color_names[color_idx])

    # Eraser size (mutable at runtime)
    erase_radius = cfg.get("drawing", "erase_radius", 35)
    erase_min = cfg.get("drawing", "erase_radius_min", 10)
    erase_max = cfg.get("drawing", "erase_radius_max", 120)
    erase_step = cfg.get("drawing", "erase_radius_step", 5)

    # Systems
    tracker = HandTracker()
    voter = GestureVoter()
    smoother = Smoother()
    canvas = Canvas()
    sparks = SparkSystem()

    # Camera
    cam_cfg = cfg.get("camera")
    cap = cv2.VideoCapture(cam_cfg.get("index", 0))
    if not cap.isOpened():
        logger.error("No webcam found. Try changing camera.index in config.yaml.")
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cam_cfg.get("frame_width", 640))
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cam_cfg.get("frame_height", 480))
    cap.set(cv2.CAP_PROP_FPS, cam_cfg.get("fps", 30))
    cap.set(cv2.CAP_PROP_BUFFERSIZE, cam_cfg.get("buffer_size", 1))
    cap.set(cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*cam_cfg.get("codec", "MJPG")))

    # Drawing config
    draw_cfg = cfg.get("drawing")
    min_dist = draw_cfg.get("min_draw_dist", 2)
    max_dist = draw_cfg.get("max_draw_dist", 80)
    spark_interval = draw_cfg.get("spark_interval", 8)
    sparks_per = draw_cfg.get("sparks_per_spawn", 5)

    # Performance
    frame_skip = cfg.get("performance", "frame_skip", 1)

    # State
    cur_pts = []
    prev_draw_pt = None
    move_anchor = None
    canvas_snap = None
    spark_acc = 0.0
    show_skel = cfg.get("ui", "show_skeleton", True)
    notification = ("", 0.0)  # (text, expire_time)

    t0 = time.time()
    prev_time = time.time()
    frame_count = 0

    logger.info("=" * 56)
    logger.info("  Neon Gesture Drawing — Smooth Continuous Strokes")
    logger.info("=" * 56)
    logger.info("  ☝  Index only        → DRAW")
    logger.info("  ✌  Index + Middle    → ERASE")
    logger.info("  🤏 Pinch              → MOVE")
    logger.info("  K/L=color  +/-=eraser  U=undo  R=redo  C=clear  Q=quit")
    logger.info("  Colors: %s", ", ".join(c.upper() for c in color_names))
    logger.info("=" * 56)

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1

        # Frame skip for performance
        if frame_count % frame_skip != 0:
            continue

        frame = cv2.flip(frame, 1)
        fh, fw = frame.shape[:2]

        # ── Detection ────────────────────────────────────────────────────
        ts_ms = int((time.time() - t0) * 1000)
        result = tracker.detect(frame, ts_ms)
        lm = tracker.extract_landmarks(result, fw, fh)

        # ── Smooth fingertip ─────────────────────────────────────────────
        tip = smoother.update(lm[IDX_TIP] if lm else None)
        vx, vy = smoother.vx, smoother.vy

        # ── Gesture voting ───────────────────────────────────────────────
        mode, changed, vote_counts = voter.vote(lm)

        if changed:
            if len(cur_pts) > 1:
                canvas.commit_stroke(cur_pts, active_core, active_mid, active_glow)
            cur_pts.clear()
            prev_draw_pt = None

            if mode == MOVE:
                move_anchor = tip
                canvas_snap = canvas.snapshot()
            else:
                move_anchor = None
                canvas_snap = None

        # ── DRAW ─────────────────────────────────────────────────────────
        # Points are collected silently — NO permanent marks during live draw.
        # The current stroke is rendered as a smooth overlay each frame.
        if mode == DRAW and tip:
            if prev_draw_pt is None:
                prev_draw_pt = tip
                cur_pts = [tip]
            else:
                dx = tip[0] - prev_draw_pt[0]
                dy = tip[1] - prev_draw_pt[1]
                d = (dx*dx + dy*dy) ** 0.5

                if d > max_dist:
                    # Jump → commit current stroke, start new one
                    if len(cur_pts) > 1:
                        canvas.commit_stroke(cur_pts, active_core, active_mid, active_glow)
                    cur_pts = [tip]
                    prev_draw_pt = tip
                elif d >= min_dist:
                    # Just collect the point — don't draw on canvas yet
                    cur_pts.append(tip)
                    prev_draw_pt = tip

                    # Sparks
                    spark_acc += d
                    if spark_acc >= spark_interval:
                        spark_acc = 0.0
                        sparks.spawn(tip[0], tip[1], vx, vy,
                                     active_core, active_mid, n=sparks_per)

        # ── MOVE ─────────────────────────────────────────────────────────
        elif mode == MOVE and tip and move_anchor and canvas_snap is not None:
            dx = tip[0] - move_anchor[0]
            dy = tip[1] - move_anchor[1]
            canvas.pan(dx, dy, canvas_snap)

        # ── ERASE ────────────────────────────────────────────────────────
        elif mode == ERASE and tip:
            canvas.erase_at(tip, radius=erase_radius)

        # ── RENDER ───────────────────────────────────────────────────────
        out = canvas.surface.copy()

        # Draw the current in-progress stroke as a smooth temporary overlay
        if cur_pts and len(cur_pts) >= 2:
            draw_neon_stroke_live(out, cur_pts,
                                  active_core, active_mid, active_glow)

        sparks.update_and_render(out)

        if show_skel and lm:
            draw_skeleton(out, lm)

        draw_cursor(out, tip, mode, erase_radius=erase_radius)

        # FPS
        now = time.time()
        fps = 1.0 / max(now - prev_time, 1e-6)
        prev_time = now
        fingers = fingers_state(lm) if lm else [False] * 4
        pd = pinch_distance(lm) if lm else 0.0
        draw_hud(out, mode, fps, fingers, pd, vote_counts, show_skel,
                 stroke_count=len(canvas.strokes),
                 color_names=color_names,
                 active_color_idx=color_idx,
                 erase_radius=erase_radius)

        # Notification
        if notification[1] > now:
            draw_notification(out, notification[0], notification[1] - now)

        cv2.imshow("Neon Gesture Drawing", out)

        # ── Keys ─────────────────────────────────────────────────────────
        action = process_key(cv2.waitKey(1))

        if action == KeyAction.QUIT:
            break
        elif action == KeyAction.UNDO:
            if len(cur_pts) > 1:
                canvas.commit_stroke(cur_pts, active_core, active_mid, active_glow)
                cur_pts.clear()
                prev_draw_pt = None
            canvas.undo()
        elif action == KeyAction.REDO:
            canvas.redo()
        elif action == KeyAction.CLEAR:
            canvas.clear()
            cur_pts.clear()
            prev_draw_pt = None
            sparks.clear()
        elif action == KeyAction.TOGGLE_SKELETON:
            show_skel = not show_skel

        # ── Color selection ──────────────────────────────────────────────
        elif action == KeyAction.CYCLE_COLOR:
            color_idx = (color_idx + 1) % len(color_names)
            name = color_names[color_idx]
            active_core, active_mid, active_glow = _get_palette(name)
            notification = (f"Color: {name.upper()}", time.time() + 1.5)
            logger.info("Colour → %s", name)
        elif action == KeyAction.PREV_COLOR:
            color_idx = (color_idx - 1) % len(color_names)
            name = color_names[color_idx]
            active_core, active_mid, active_glow = _get_palette(name)
            notification = (f"Color: {name.upper()}", time.time() + 1.5)
            logger.info("Colour → %s", name)

        # ── Eraser size ──────────────────────────────────────────────────
        elif action == KeyAction.ERASER_BIGGER:
            erase_radius = min(erase_max, erase_radius + erase_step)
            notification = (f"Eraser: {erase_radius}px", time.time() + 1.0)
            logger.info("Eraser size → %dpx", erase_radius)
        elif action == KeyAction.ERASER_SMALLER:
            erase_radius = max(erase_min, erase_radius - erase_step)
            notification = (f"Eraser: {erase_radius}px", time.time() + 1.0)
            logger.info("Eraser size → %dpx", erase_radius)

        # ── Save ─────────────────────────────────────────────────────────
        elif action == KeyAction.SAVE_IMAGE:
            path = canvas.save_image()
            notification = (f"Saved: {os.path.basename(path)}", time.time() + 2.0)
        elif action == KeyAction.SAVE_STROKES:
            if len(cur_pts) > 1:
                canvas.commit_stroke(cur_pts, active_core, active_mid, active_glow)
                cur_pts.clear()
                prev_draw_pt = None
            path = canvas.save_strokes_json()
            notification = (f"Strokes saved: {os.path.basename(path)}", time.time() + 2.0)

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    tracker.close()
    logger.info("Done.")


if __name__ == "__main__":
    main()
