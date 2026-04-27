"""
Controls — keyboard input handler.
"""
import logging

logger = logging.getLogger(__name__)


class KeyAction:
    NONE = "none"
    QUIT = "quit"
    UNDO = "undo"
    REDO = "redo"
    CLEAR = "clear"
    TOGGLE_SKELETON = "toggle_skeleton"
    SAVE_IMAGE = "save_image"
    SAVE_STROKES = "save_strokes"
    CYCLE_COLOR = "cycle_color"
    PREV_COLOR = "prev_color"
    ERASER_BIGGER = "eraser_bigger"
    ERASER_SMALLER = "eraser_smaller"


# Key bindings  (cv2.waitKey returns 0-255)
_BINDINGS = {
    ord('q'): KeyAction.QUIT,
    ord('Q'): KeyAction.QUIT,
    27:       KeyAction.QUIT,          # ESC
    ord('u'): KeyAction.UNDO,
    ord('U'): KeyAction.UNDO,
    26:       KeyAction.UNDO,          # Ctrl+Z
    ord('r'): KeyAction.REDO,
    ord('R'): KeyAction.REDO,
    ord('c'): KeyAction.CLEAR,
    ord('C'): KeyAction.CLEAR,
    ord('s'): KeyAction.TOGGLE_SKELETON,
    ord('S'): KeyAction.TOGGLE_SKELETON,
    ord('p'): KeyAction.SAVE_IMAGE,
    ord('P'): KeyAction.SAVE_IMAGE,
    ord('j'): KeyAction.SAVE_STROKES,
    ord('J'): KeyAction.SAVE_STROKES,
    ord('k'): KeyAction.CYCLE_COLOR,
    ord('K'): KeyAction.CYCLE_COLOR,
    ord('l'): KeyAction.PREV_COLOR,
    ord('L'): KeyAction.PREV_COLOR,
    ord('='): KeyAction.ERASER_BIGGER,     # + key (=/+)
    ord('+'): KeyAction.ERASER_BIGGER,
    ord('-'): KeyAction.ERASER_SMALLER,
    ord('_'): KeyAction.ERASER_SMALLER,
}


def process_key(key_code):
    """Map raw cv2 key code to a KeyAction."""
    if key_code < 0 or key_code == 255:
        return KeyAction.NONE
    code = key_code & 0xFF
    action = _BINDINGS.get(code, KeyAction.NONE)
    if action != KeyAction.NONE:
        logger.debug("Key %d → %s", code, action)
    return action
