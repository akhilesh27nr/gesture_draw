# Neon Gesture Drawing ✨

> **Draw in the air with your hand** — a real-time gesture-powered neon drawing system using MediaPipe hand tracking and OpenCV.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎨 **Neon Drawing** | 3-layer glow strokes (core → mid → halo) with Catmull-Rom spline smoothing |
| ✌️ **Gesture Control** | Draw, Erase, Move — all hands-free via hand tracking |
| 🌈 **10 Color Palettes** | Cyan, Pink, Yellow, Green, Red, Purple, Orange, White, Blue, Lime |
| ✨ **Spark Particles** | Real-time sparks at fingertip (NumPy-vectorised) |
| ↩️ **Undo / Redo** | Full stroke-level undo & redo |
| 🔄 **Adjustable Eraser** | Resize eraser in real-time with `+`/`-` keys |
| 💾 **Save / Export** | PNG image + JSON stroke data |
| ⚙️ **Config System** | All parameters in `config.yaml` |
| 📊 **Logging** | Professional `logging` module |
| 🧪 **Tested** | 20 unit tests passing |

---

## 🏗️ Architecture

```
gesture_draw/
├── main.py                  # Orchestrator
├── config.yaml              # Configuration
├── core/
│   ├── gesture.py           # Gesture classification + voting
│   ├── smoother.py          # Adaptive fingertip smoother
│   └── tracker.py           # MediaPipe wrapper
├── drawing/
│   ├── stroke.py            # Stroke data model + JSON
│   ├── renderer.py          # Neon renderer (polylines + spline)
│   ├── canvas.py            # Canvas ops (undo/redo/erase/pan)
│   └── sparks.py            # Particle system
├── ui/
│   ├── hud.py               # HUD, palette, cursor
│   └── controls.py          # Key bindings
├── utils/
│   ├── config_loader.py     # YAML config loader
│   └── math_utils.py        # Geometry helpers
└── tests/
    └── test_core.py         # Unit tests
```

---

## 🚀 Quick Start

### 1. Clone

```bash
git clone https://github.com/YOUR_USERNAME/gesture_draw.git
cd gesture_draw
```

### 2. Install

```bash
pip install -r requirements.txt
```

### 3. Run

```bash
python main.py
```

> The hand landmark model downloads automatically on first run (~7.5 MB).

### 4. Run Tests

```bash
python -m unittest tests.test_core -v
```

---

## 🎮 Controls

| Input | Action |
|-------|--------|
| ☝️ Index finger only | **DRAW** — neon stroke |
| ✌️ Index + Middle | **ERASE** — circular eraser |
| 🤏 Pinch (index + thumb) | **MOVE** — pan canvas |
| `K` | Next color |
| `L` | Previous color |
| `+` / `=` | Eraser bigger |
| `-` / `_` | Eraser smaller |
| `U` / `Ctrl+Z` | Undo |
| `R` | Redo |
| `C` | Clear canvas |
| `S` | Toggle skeleton overlay |
| `P` | Save canvas as PNG |
| `J` | Save strokes as JSON |
| `Q` / `ESC` | Quit |

---

## 🛠️ Tech Stack

- **Python 3.9+** — core language
- **MediaPipe** — real-time hand landmark detection
- **OpenCV** — image processing & rendering
- **NumPy** — vectorised computations
- **PyYAML** — configuration

---

## 📄 License

MIT © Akhilesh N R

---

## 📖 Full Usage Guide

See **[USAGE.md](USAGE.md)** for a complete feature guide with all controls.
