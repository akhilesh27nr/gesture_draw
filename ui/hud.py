"""
HUD — heads-up display overlay with color palette and eraser size indicator.
"""
import cv2
from core.gesture import MODE_COLOR, DRAW, ERASE, MOVE, IDLE
from utils import config_loader as cfg


HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (0,9),(9,10),(10,11),(11,12),
    (0,13),(13,14),(14,15),(15,16),
    (0,17),(17,18),(18,19),(19,20),
    (5,9),(9,13),(13,17),
]
TIPS = {4, 8, 12, 16, 20}


def draw_skeleton(canvas, lm):
    """Draw hand skeleton overlay."""
    for a, b in HAND_CONNECTIONS:
        cv2.line(canvas, lm[a], lm[b], (20, 140, 50), 1, cv2.LINE_AA)
    for i, pt in enumerate(lm):
        r = 5 if i in TIPS else 3
        col = (50, 240, 100) if i in TIPS else (20, 120, 45)
        cv2.circle(canvas, pt, r, col, -1, cv2.LINE_AA)


def draw_color_palette(frame, color_names, active_idx):
    """
    Draw a vertical color palette strip on the left side.
    Each swatch is a small filled circle showing the mid colour.
    The active one gets a bright ring.
    """
    colors_cfg = cfg.get("colors")
    x = 18
    start_y = 70
    spacing = 28
    swatch_r = 9

    # Background bar
    bar_h = len(color_names) * spacing + 16
    cv2.rectangle(frame, (4, start_y - 14), (34, start_y + bar_h - 20),
                  (12, 12, 12), -1)
    cv2.rectangle(frame, (4, start_y - 14), (34, start_y + bar_h - 20),
                  (40, 40, 40), 1)

    for i, name in enumerate(color_names):
        pal = colors_cfg.get(name)
        if not pal:
            continue
        y = start_y + i * spacing
        mid_col = tuple(pal["mid"])
        core_col = tuple(pal["core"])

        # Swatch fill
        cv2.circle(frame, (x, y), swatch_r, mid_col, -1, cv2.LINE_AA)

        # Active indicator
        if i == active_idx:
            cv2.circle(frame, (x, y), swatch_r + 3, core_col, 2, cv2.LINE_AA)

        # Number label
        cv2.putText(frame, str(i + 1), (x + 14, y + 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.3, (70, 70, 70), 1, cv2.LINE_AA)


def draw_eraser_size_indicator(frame, erase_radius):
    """Show current eraser radius in top-right area."""
    cw = cfg.get("canvas", "width", 1280)
    x = cw - 50
    y = 90
    # Background
    cv2.rectangle(frame, (x - 25, y - 25), (x + 25, y + 25), (12, 12, 12), -1)
    cv2.rectangle(frame, (x - 25, y - 25), (x + 25, y + 25), (50, 50, 50), 1)
    # Eraser circle preview (scaled to fit)
    preview_r = min(20, erase_radius // 2)
    cv2.circle(frame, (x, y), preview_r, (120, 90, 210), 1, cv2.LINE_AA)
    # Size text
    cv2.putText(frame, f"{erase_radius}px", (x - 20, y + 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.35, (100, 80, 180), 1, cv2.LINE_AA)


def draw_hud(frame, mode, fps, fingers, pd, vote_counts, show_skel,
             stroke_count=0, color_names=None, active_color_idx=0,
             erase_radius=35):
    """Draw HUD info panel."""
    cw = cfg.get("canvas", "width", 1280)
    ch = cfg.get("canvas", "height", 720)
    mc = MODE_COLOR[mode]
    vote_need = cfg.get("gesture", "vote_need", 4)
    vote_win = cfg.get("gesture", "vote_window", 6)

    # Mode badge
    cv2.rectangle(frame, (6, 6), (220, 48), (12, 12, 12), -1)
    cv2.rectangle(frame, (6, 6), (220, 48), mc, 1)
    cv2.putText(frame, f"  {mode}", (10, 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, mc, 2, cv2.LINE_AA)

    # FPS
    cv2.putText(frame, f"{fps:.0f}fps", (cw - 80, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (80, 80, 80), 1, cv2.LINE_AA)

    # Stroke count
    cv2.putText(frame, f"Strokes: {stroke_count}", (cw - 160, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 80, 80), 1, cv2.LINE_AA)

    # Color palette
    if color_names:
        draw_color_palette(frame, color_names, active_color_idx)

    # Eraser size indicator (show when in ERASE mode)
    if mode == ERASE:
        draw_eraser_size_indicator(frame, erase_radius)

    # Debug lines
    idx, mid, rng, pnk = fingers
    vc = vote_counts
    lines = [
        f"idx={int(idx)} mid={int(mid)} rng={int(rng)} pnk={int(pnk)}  pinch={pd:.0f}px",
        f"D={vc.get(DRAW,0)} E={vc.get(ERASE,0)} M={vc.get(MOVE,0)} I={vc.get(IDLE,0)}  need {vote_need}/{vote_win}",
        f"S=skel  U=undo  R=redo  C=clear  P=save  K/L=color  +/-=eraser  Q=quit",
    ]
    for i, ln in enumerate(lines):
        cv2.putText(frame, ln, (12, ch - 85 + i * 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.44, (105, 105, 105), 1, cv2.LINE_AA)


def draw_cursor(canvas, tip, mode, erase_radius=35):
    """Draw mode-appropriate cursor at fingertip."""
    if not tip:
        return
    mc = MODE_COLOR[mode]
    if mode == ERASE:
        cv2.circle(canvas, tip, erase_radius, (120, 90, 210), 2, cv2.LINE_AA)
        cv2.circle(canvas, tip, 3, (150, 110, 240), -1, cv2.LINE_AA)
    elif mode == DRAW:
        cv2.circle(canvas, tip, 3, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, tip, 7, mc, 1, cv2.LINE_AA)
        cv2.circle(canvas, tip, 12, tuple(c // 5 for c in mc), 1, cv2.LINE_AA)
    else:
        cv2.circle(canvas, tip, 6, mc, -1, cv2.LINE_AA)
        cv2.circle(canvas, tip, 10, mc, 1, cv2.LINE_AA)


def draw_notification(canvas, text, duration_left, max_duration=2.0):
    """Show a brief notification (e.g. 'Saved!') centered on screen."""
    if duration_left <= 0:
        return
    alpha = min(1.0, duration_left / 0.5)  # fade out
    cw = cfg.get("canvas", "width", 1280)
    ch = cfg.get("canvas", "height", 720)
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.8
    (tw, th), _ = cv2.getTextSize(text, font, scale, 2)
    x = (cw - tw) // 2
    y = ch // 2
    col = (int(200 * alpha), int(255 * alpha), int(200 * alpha))
    cv2.putText(canvas, text, (x, y), font, scale, col, 2, cv2.LINE_AA)
