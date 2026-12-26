# 🎄 Python Christmas Animations

Two cozy, retro-style Christmas visual animations built with **Python**, **Pygame**, **NumPy**, and **Pillow**:

1. **3D ASCII Christmas Tree (`christmas_tree.py`)** — A rotating 3D Christmas tree rendered with ASCII characters, complete with falling snow, tinsel garland, twinkling fairy lights, baubles, gift boxes, a glowing star, and a holiday message.
2. **Dot-Matrix Cozy Living Room (`livingroom.py` + `music.py`)** — A nostalgic dot-matrix living room scene featuring a flickering fireplace, falling snow outside the window, twinkling tree lights, a breathing sleeping cat, steaming cocoa, and a synthesized music box melody generated directly in Python (no external audio files required).

## ✨ Features

- **Real-time 3D Projection (ASCII):** Depth-sorted 3D Christmas tree with perspective rotation.
- **Procedural Audio (`music.py`):** Synthesized music box tune using NumPy sine wave harmonics and exponential decay.
- **Interactive Controls:** Pause, restart, and exit with keyboard shortcuts.
- **Optional Background Song:** Supports loading your own `.mp3` track for `christmas_tree.py`.

## 🛠️ Requirements

- Python 3.10 or higher
- `numpy`
- `pygame`
- `pillow`

## 🚀 Getting Started

1. **Clone the repository**
   ```bash
   git clone [https://github.com/](https://github.com/)oshadhaharusha/python-christmas-animations.git
   cd python-christmas-animations
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the 3D ASCII Christmas Tree**
   ```bash
   python christmas_tree.py
   ```
   **Controls:**
   - `Space` — Pause / Resume
   - `R` — Restart animation
   - `Esc` — Quit

   *(Optional)* To play a background song with `christmas_tree.py`, place an `.mp3` file in the project folder and update `SONG_FILE = None` to `SONG_FILE = "your_song.mp3"`.

4. **Run the Dot-Matrix Living Room**
   ```bash
   python livingroom.py
   ```
   *(Make sure `music.py` is in the same folder. Press `Esc` to quit.)*

## 📁 Project Structure

```text
├── christmas_tree.py   # 3D rotating ASCII Christmas tree animation
├── livingroom.py       # Dot-matrix living room animation
├── music.py            # Procedural music box audio synthesizer
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
