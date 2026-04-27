"""
Hand Tracker — MediaPipe wrapper.

Handles model download, detector creation, and landmark extraction.
"""
import os
import logging
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)

from utils import config_loader as cfg

logger = logging.getLogger(__name__)


def ensure_model():
    """Download the hand-landmarker task model if missing."""
    path = cfg.get("model", "path", "hand_landmarker.task")
    url  = cfg.get("model", "url")
    if not os.path.exists(path):
        logger.info("Downloading %s ...", path)
        urllib.request.urlretrieve(url, path)
        logger.info("Model downloaded → %s", path)


class HandTracker:
    """
    Wraps MediaPipe HandLandmarker for VIDEO running mode.
    """

    def __init__(self):
        ensure_model()
        model_cfg = cfg.get("model")
        opts = HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(
                model_asset_path=model_cfg["path"]
            ),
            num_hands=model_cfg.get("num_hands", 1),
            min_hand_detection_confidence=model_cfg.get("min_detection_confidence", 0.50),
            min_tracking_confidence=model_cfg.get("min_tracking_confidence", 0.45),
            running_mode=RunningMode.VIDEO,
        )
        self._detector = HandLandmarker.create_from_options(opts)
        logger.info("HandTracker initialised (num_hands=%d)", model_cfg.get("num_hands", 1))

    def detect(self, frame_bgr, timestamp_ms):
        """
        Run detection on a BGR frame.
        Returns raw MediaPipe result.
        """
        mp_img = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB),
        )
        return self._detector.detect_for_video(mp_img, timestamp_ms)

    @staticmethod
    def extract_landmarks(result, frame_w, frame_h):
        """
        Convert raw result to list of (x, y) pixel coords scaled to canvas.
        Returns empty list if no hand detected.
        """
        if not result or not result.hand_landmarks:
            return []
        canvas_w = cfg.get("canvas", "width", 1280)
        canvas_h = cfg.get("canvas", "height", 720)
        sx = canvas_w / frame_w
        sy = canvas_h / frame_h
        return [
            (int(p.x * frame_w * sx), int(p.y * frame_h * sy))
            for p in result.hand_landmarks[0]
        ]

    def close(self):
        """Release detector resources."""
        self._detector.close()
        logger.info("HandTracker closed.")
