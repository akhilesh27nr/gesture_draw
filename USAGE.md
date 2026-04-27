# 📖 Complete Usage Guide — Neon Gesture Drawing

Everything you need to use every feature, from scratch.

---

## 📋 Table of Contents

1. [Installation](#-1-installation)
2. [Starting the App](#-2-starting-the-app)
3. [Hand Gestures](#-3-hand-gestures--drawing)
4. [Drawing](#-4-drawing-mode)
5. [Erasing](#-5-erasing)
6. [Moving the Canvas](#-6-moving-the-canvas)
7. [Color Selection](#-7-color-selection-10-palettes)
8. [Eraser Size Adjustment](#-8-eraser-size-adjustment)
9. [Undo & Redo](#-9-undo--redo)
10. [Saving Your Work](#-10-saving-your-work)
11. [Skeleton Overlay](#-11-skeleton-overlay)
12. [Reading the HUD](#-12-reading-the-hud)
13. [Configuration](#-13-configuration)
14. [Running Tests](#-14-running-tests)
15. [Troubleshooting](#-15-troubleshooting)
16. [All Keyboard Shortcuts](#-all-keyboard-shortcuts)

---

## 📦 1. Installation

### Prerequisites
- **Python 3.9 or higher** installed on your system
- A **webcam** (built-in or USB)
- Windows / macOS / Linux

### Step-by-step

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/gesture_draw.git
cd gesture_draw

# 2. (Recommended) Create a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

That's it. No manual model downloads needed — it auto-downloads on first run.

---

## 🚀 2. Starting the App

```bash
python main.py
```

A window titled **"Neon Gesture Drawing"** opens showing your webcam feed.  
Hold your hand up in front of the camera. You'll see:
- A **green skeleton** overlay on your hand
- A **mode badge** in the top-left (IDLE / DRAW / ERASE / MOVE)
- A **color palette** strip on the left side
- **FPS counter** in the top-right

---

## ✋ 3. Hand Gestures — Drawing

The system recognises **3 gestures + idle**:

### ☝️ DRAW — Index finger only
- Raise **only your index finger** (middle, ring, pinky curled down)
- The mode badge turns **cyan** and shows **DRAW**
- Move your index finger to draw neon strokes in the air

### ✌️ ERASE — Index + middle fingers
- Raise **index + middle fingers** (ring and pinky curled down)
- The mode badge turns **purple** and shows **ERASE**
- A purple circle cursor appears — move it over strokes to erase

### 🤏 MOVE — Pinch gesture
- **Pinch your index finger and thumb together**
- The mode badge turns **green** and shows **MOVE**
- Move your hand to pan/drag the entire canvas

### 🤚 IDLE — All fingers down or open hand
- No action is performed
- The mode badge shows **IDLE** in grey

> **Tip:** Hold a gesture for a moment. The system uses **temporal voting** (needs 4 out of 6 frames to agree) to prevent accidental mode switches.

---

## 🎨 4. Drawing Mode

Once in DRAW mode:

1. Move your index finger — a **neon stroke** follows your fingertip
2. The stroke has 3 layers:
   - **Outer glow** (dim halo)
   - **Saturated mid** (vivid colour)
   - **Bright core** (1px sharp centre)
3. **Sparks** fly from your fingertip as you draw
4. The stroke is **spline-smoothed** — wobbly hand movements become smooth curves
5. When you stop drawing (change gesture), the stroke is **committed** to the canvas

> **Tip:** Draw slowly for precise lines. Fast movements are automatically smoothed.

---

## 🧹 5. Erasing

Once in ERASE mode:

1. A **purple circle** shows the eraser area around your fingertip
2. Move your finger over any stroke to erase it
3. The eraser removes portions of strokes that fall inside the circle
4. Use **`+`** / **`-`** keys to resize the eraser (see Section 8)

---

## 🔄 6. Moving the Canvas

Once in MOVE mode (pinch):

1. The canvas "grabs" at your pinch position
2. Move your hand to **pan/drag** the entire drawing
3. Release the pinch (open hand) to stop moving

---

## 🌈 7. Color Selection (10 Palettes)

The left sidebar shows **10 colour swatches**. The active one has a bright ring.

| Key | Action |
|-----|--------|
| **`K`** | Next colour (cycle forward) |
| **`L`** | Previous colour (cycle backward) |

### Available colours:

| # | Name | Appearance |
|---|------|------------|
| 1 | **Cyan** | Electric blue-white |
| 2 | **Pink** | Hot magenta neon |
| 3 | **Yellow** | Warm amber-gold |
| 4 | **Green** | Vivid emerald |
| 5 | **Red** | Pure red neon |
| 6 | **Purple** | Deep violet |
| 7 | **Orange** | Fiery orange |
| 8 | **White** | Clean white |
| 9 | **Blue** | Deep ocean blue |
| 10 | **Lime** | Bright lime green |

> A notification appears on screen confirming the colour change.

---

## 📏 8. Eraser Size Adjustment

| Key | Action |
|-----|--------|
| **`+`** or **`=`** | Make eraser **bigger** (+5px) |
| **`-`** or **`_`** | Make eraser **smaller** (−5px) |

- **Minimum size:** 10px
- **Maximum size:** 120px
- **Default:** 35px
- The purple eraser circle cursor resizes in real-time
- When in ERASE mode, the HUD shows the current size in the top-right

---

## ↩️ 9. Undo & Redo

| Key | Action |
|-----|--------|
| **`U`** or **`Ctrl+Z`** | **Undo** last stroke |
| **`R`** | **Redo** last undone stroke |

- Undo removes strokes one at a time (most recent first)
- Redo replays undone strokes
- The redo stack clears when you draw a new stroke
- The canvas redraws completely after undo for a clean result

---

## 💾 10. Saving Your Work

### Save as Image (PNG)

| Key | Action |
|-----|--------|
| **`P`** | Save canvas as PNG |

- Saves to `saved/drawing_YYYYMMDD_HHMMSS.png`
- A notification appears confirming the save

### Save Strokes (JSON)

| Key | Action |
|-----|--------|
| **`J`** | Save stroke data as JSON |

- Saves to `saved/strokes_YYYYMMDD_HHMMSS.json`
- Contains all stroke points and colour data
- Can be loaded back for replay or editing

---

## 💀 11. Skeleton Overlay

| Key | Action |
|-----|--------|
| **`S`** | Toggle hand skeleton on/off |

- Shows/hides the green hand landmark skeleton
- Useful for debugging gesture detection
- Default: **ON**

---

## 📊 12. Reading the HUD

The heads-up display shows:

| Location | Information |
|----------|-------------|
| **Top-left** | Current mode badge (DRAW / ERASE / MOVE / IDLE) |
| **Top-right** | FPS counter and stroke count |
| **Left sidebar** | Colour palette with active indicator |
| **Top-right** (ERASE mode) | Eraser size preview |
| **Bottom** | Finger states, vote counts, keyboard shortcuts |
| **Centre** | Notifications (saves, colour changes, etc.) |

---

## ⚙️ 13. Configuration

All parameters are in **`config.yaml`**. Edit and restart the app.

### Key settings you might want to change:

```yaml
# Camera — change index if wrong webcam is selected
camera:
  index: 0          # try 1 if your webcam doesn't work

# Drawing feel
drawing:
  min_draw_dist: 3  # lower = denser points, higher = smoother
  glow_offset: 3    # glow width (bigger = more bloom)
  mid_offset: 1     # mid layer width

# Smoothing — affects tracking responsiveness
smoothing:
  alpha_fast: 0.65  # higher = tighter tracking (slow moves)
  alpha_slow: 0.30  # higher = smoother path (fast moves)

# Gesture sensitivity
gesture:
  pinch_threshold: 58   # lower = easier pinch
  vote_window: 6        # frames to vote over
  vote_need: 4          # votes needed to switch mode
```

---

## 🧪 14. Running Tests

```bash
# From the project root (gesture_draw/)
python -m unittest tests.test_core -v
```

This runs 20 tests covering:
- Gesture classification (DRAW, ERASE, MOVE, IDLE)
- Temporal voting (noise resistance)
- Adaptive smoother
- Math utilities (distance, circle fit, path length)
- Stroke model serialisation

---

## 🔧 15. Troubleshooting

| Problem | Solution |
|---------|----------|
| **"No webcam found"** | Change `camera.index` in `config.yaml` from `0` to `1` |
| **Gesture not detected** | Make sure your full hand is visible, well-lit, and close to the camera |
| **Drawing is laggy** | Set `performance.frame_skip: 2` in config |
| **Strokes are too thick/thin** | Adjust `drawing.glow_offset` and `drawing.mid_offset` |
| **Mode keeps switching** | Increase `gesture.vote_need` (e.g. 5) |
| **Model download fails** | Download manually from the URL in config and place as `hand_landmarker.task` |

---

## ⌨️ All Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `K` | Next colour |
| `L` | Previous colour |
| `+` / `=` | Eraser bigger |
| `-` / `_` | Eraser smaller |
| `U` / `Ctrl+Z` | Undo |
| `R` | Redo |
| `C` | Clear canvas |
| `S` | Toggle skeleton |
| `P` | Save PNG |
| `J` | Save JSON strokes |
| `Q` / `ESC` | Quit |

---

**Happy drawing! ✨**
