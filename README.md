
# Realistic ASCII Eye 👁️

A real-time interactive eye simulation built with **Python, Pygame, and NumPy**.

The project transforms a procedurally generated realistic eye into animated ASCII art, combining mathematical rendering, spring-based physics, and interactive mouse tracking.

## ✨ Features

- **Realistic Eye Rendering:** Procedural eye geometry with detailed iris fibers, sclera, pupil, shadows, and reflections.
- **Mouse Tracking:** The eye smoothly follows the mouse cursor in real time.
- **Dynamic Pupil:** Pupil size changes according to cursor proximity.
- **Spring Physics:** Smooth and natural movement using a spring-damper simulation.
- **Automatic Blinking:** Natural blinking animation approximately every 4.5 seconds.
- **Procedural Graphics:** Mathematical generation of eye details without external image assets.
- **ASCII Rendering:** Multiple character densities create realistic shading.
- **Performance Optimization:** NumPy vectorization, RGB quantization, glyph caching, and active-cell rendering.
- **FPS Monitoring:** Real-time performance information displayed on screen.

## 🛠️ Technologies

| Technology | Purpose |
|---|---|
| Python 3 | Core application |
| Pygame | Graphics and window management |
| NumPy | Vectorized calculations |
| Math | Mathematical operations and physics |

## 📋 Requirements

- Python 3.10+
- NumPy
- Pygame
- Desktop environment supporting Pygame

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/realistic-ascii-eye.git
```

### 2. Enter the project directory

```bash
cd realistic-ascii-eye
```

### 3. Install dependencies

```bash
python -m pip install numpy pygame
```

### 4. Run the application

```bash
python main.py
```

## 🎮 Controls

| Input | Action |
|---|---|
| Mouse Movement | Control eye direction |
| Mouse Position | Influence pupil size |
| ESC | Exit application |
| Close Window | Exit application |

## ⚙️ Configuration

You can modify the main rendering parameters directly in the source code.

| Parameter | Default | Description |
|---|---:|---|
| COLS | 140 | Horizontal grid resolution |
| ROWS | 74 | Vertical grid resolution |
| CELL_W | 8 | ASCII cell width |
| CELL_H | 12 | ASCII cell height |
| TARGET_FPS | 120 | Target frame rate |
| ASCII_CHARS | ` .:-=+*#%@` | ASCII shading characters |

## 🧠 How It Works

### 1. Spring Physics
The `Spring1D` class implements a spring-damper system to create smooth eye movement and pupil transitions.

### 2. Procedural Eye Rendering
The `render_realistic_eye()` function generates the eye using mathematical functions and NumPy arrays.

It calculates:
- Eye geometry and eyelid boundaries.
- Iris radial fibers and color gradients.
- Pupil shape and position.
- Directional lighting and shadows.
- Corneal reflections.

### 3. Interactive System
The `main()` function handles mouse input, animation timing, physics updates, and real-time ASCII rendering.

## 📁 Project Structure

```text
realistic-ascii-eye/
│
├── main.py
├── requirements.txt
└── README.md
```

## ⚡ Performance

The application uses several optimization techniques:

- Precomputed coordinate grids.
- NumPy vectorized operations.
- RGB color quantization.
- Cached colored ASCII glyphs.
- Rendering only active cells.
- Pygame double buffering.

The target frame rate is 120 FPS. Actual performance depends on the hardware and display environment.

## 🔮 Future Improvements

- [ ] Multiple iris color presets.
- [ ] Adjustable eye dimensions.
- [ ] Configurable animation speed.
- [ ] Advanced eyelid animations.
- [ ] Improved lighting and reflections.
- [ ] Customizable ASCII resolution.
- [ ] Additional eye expressions.
- [ ] Further rendering optimizations.

## 📌 Project Status

**Version:** 1.0.0

**Status:** Functional prototype.

## 📄 License

Choose an open-source license before distributing or publishing the project.

---

**Built with Python, NumPy, Pygame, and mathematics.** 👁️

