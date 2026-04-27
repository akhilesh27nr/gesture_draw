"""
Config Loader — loads config.yaml and provides typed access.
"""
import os
import yaml
import logging

logger = logging.getLogger(__name__)

_CFG = None
_CFG_PATH = None


def _find_config():
    """Walk upward from this file to find config.yaml."""
    here = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        candidate = os.path.join(here, "config.yaml")
        if os.path.isfile(candidate):
            return candidate
        here = os.path.dirname(here)
    return None


def load_config(path=None):
    """Load (or reload) configuration from YAML."""
    global _CFG, _CFG_PATH
    if path is None:
        path = _find_config()
    if path is None:
        raise FileNotFoundError("config.yaml not found")
    _CFG_PATH = path
    with open(path, "r", encoding="utf-8") as f:
        _CFG = yaml.safe_load(f)
    logger.info("Configuration loaded from %s", path)
    return _CFG


def get(section, key=None, default=None):
    """
    Get a config value.
      get("gesture", "pinch_threshold")  →  58
      get("canvas")                      →  {"width": 1280, "height": 720}
    """
    global _CFG
    if _CFG is None:
        load_config()
    val = _CFG.get(section, default)
    if key is not None and isinstance(val, dict):
        return val.get(key, default)
    return val


def cfg():
    """Return the entire config dict (lazy-load)."""
    global _CFG
    if _CFG is None:
        load_config()
    return _CFG
