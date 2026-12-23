# ASCII Halftone Eye Video Generator

Turn any video into a warm, retro halftone dot-matrix animation using Python, OpenCV, NumPy, and Pillow.

![Preview comparison showing the reference look, full-frame dot-matrix output, and letterboxed eye-strip output](comparison.png)

If you came here from the comments looking to try it yourself — follow the steps below and you will have your first render running in a couple of minutes.

---

## What's Inside

| File | Description |
| :--- | :--- |
| `ascii_video.py` | Main Python script that converts a video into a 5-tone halftone dot animation. |
| `band.mp4` | Sample input video (`1080×1920`, 30 fps, 450 frames / ~15s). |
| `output_ascii.mp4` | Example full-frame rendered output (`1080×1920`, 30 fps, 450 frames). |
| `output_ascii_band.mp4` | Example letterboxed eye-strip output (`1080×1920`, 30 fps, 450 frames). |
| `comparison.png` | Side-by-side preview of the reference look vs. full-frame vs. eye-strip output. |

---

## Requirements

- **Python 3.9+** (tested with Python 3.12)
- Python packages: `opencv-python`, `numpy`, `pillow`
- **FFmpeg** *(optional, recommended)* — keeps the original audio and outputs widely compatible H.264 MP4 (`yuv420p` with `+faststart`). Without FFmpeg, the script still works using OpenCV's `mp4v` encoder, just **without audio**.

---

## Step-by-Step Setup

### 1. Download the code

**Option A — Download ZIP (easiest):**
1. Click the green **Code** button on GitHub.
2. Click **Download ZIP** and extract it to a folder.

**Option B — Clone with Git:**
```bash
git clone https://github.com/vaghelakrishna/files.git
cd files
```

### 2. Open a terminal inside the project folder

- **Windows:** Open the folder in File Explorer, click the address bar, type `cmd` (or `powershell`), and press **Enter**.
- **macOS / Linux:** Right-click inside the folder and open Terminal, or `cd` into it.

Verify Python is installed:
```bash
python --version
```
> On macOS/Linux you may need `python3` instead of `python` (and `pip3` instead of `pip`). On Windows, `py` also works if `python` is not on your PATH.

### 3. Install Python dependencies

*(Optional, recommended)* Create and activate a virtual environment first:
```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv .venv
.venv\Scripts\activate.bat

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

Install the required libraries:
```bash
pip install opencv-python numpy pillow
```

### 4. Install FFmpeg *(optional, for audio & H.264 output)*

- **Windows (winget):**
  ```bash
  winget install Gyan.FFmpeg
  ```
- **macOS (Homebrew):**
  ```bash
  brew install ffmpeg
  ```
- **Ubuntu / Debian:**
  ```bash
  sudo apt update && sudo apt install ffmpeg
  ```

After installing on Windows, **close and reopen your terminal**, then confirm:
```bash
ffmpeg -version
```

---

## How to Run

### Quick test with the included sample video
```bash
python ascii_video.py band.mp4 -o my_output.mp4
```

### Convert your own video
Put your video file in the same folder (or pass its full path in quotes):
```bash
python ascii_video.py "your_video.mp4" -o result.mp4
```

### Rotate a sideways video
If your source video is rotated, fix its orientation before converting:
```bash
# Rotate 90° clockwise
python ascii_video.py "your_video.mp4" --rotate cw -o result.mp4

# Rotate 90° counter-clockwise
python ascii_video.py "your_video.mp4" --rotate ccw -o result.mp4
```

### Create the letterboxed eye-strip look (`--band`)
Use `--band x,y,w,h` to crop a rectangular region using **fractions from `0` to `1`** (applied *after* `--rotate`) and center it vertically on the dark canvas:

- `x` — left edge (`0` = far left, `1` = far right)
- `y` — top edge (`0` = top, `1` = bottom)
- `w` — width fraction
- `h` — height fraction

Example (keeps full width, crops a centered 25%-tall strip around the middle of the frame):
```bash
python ascii_video.py band.mp4 --band 0,0.38,1,0.25 -o output_band.mp4
```
Adjust `y` (move the strip up/down) and `h` (make the strip taller/shorter) until the eyes are framed cleanly.

---

## CLI Options

| Flag / Argument | Default | Description |
| :--- | :--- | :--- |
| `input` | *(required)* | Path to the input video file. |
| `-o`, `--output` | `output_ascii.mp4` | Path for the rendered output video. *(Overwrites if it already exists when using FFmpeg.)* |
| `--rotate` | `none` | Rotate input before processing: `none`, `cw` (90° clockwise), or `ccw` (90° counter-clockwise). |
| `--band` | *(none)* | Crop strip as `x,y,w,h` fractions (`0`–`1`) after rotation, centered on the canvas. |

---

## Customize the Look

Open `ascii_video.py` and edit the constants near the top (lines 6–13) to change colors, dot size, and contrast:

```python
PALETTE = np.array([[36,23,24],[114,72,64],[167,120,109],[228,185,172],[247,238,229]], np.uint8)
SHARES  = [0.22, 0.20, 0.27, 0.15, 0.16]
BG      = (14, 13, 12)      # RGB, warm near-black
CELL    = 5                 # dot pitch in output pixels
RADIUS  = 0.54              # dot radius / cell
GAMMA   = 0.90              # <1 darkens midtones, >1 lifts them
CLIP    = 1.6               # CLAHE local contrast
OUT_W   = 1080              # height follows the source ratio
```

| Constant | What it changes | Quick tip |
| :--- | :--- | :--- |
| `PALETTE` | 5 RGB colors mapped from darkest to lightest tone. | Swap these for monochrome, green terminal, or blue cyberpunk colors. |
| `SHARES` | Target percentage of the image assigned to each palette tone (must sum to `1.0`). | Give more share to the first values for a moodier/darker look. |
| `BG` | Canvas background color `(R, G, B)`. | `(0, 0, 0)` for pure black. |
| `CELL` | Size of each dot grid cell in output pixels. | Increase to `8`–`12` for chunkier, more visible dots (also renders faster). |
| `RADIUS` | Dot radius relative to `CELL`. | Try `0.42` for crisp separated dots, or `0.54`+ for denser halftone blending. |
| `GAMMA` | Midtone brightness curve. | `< 1.0` darkens midtones; `> 1.0` lifts shadows/midtones. |
| `CLIP` | Local contrast boost (CLAHE clip limit). | Higher values sharpen edges and eye detail; lower values look softer. |
| `OUT_W` | Output video width in pixels (height keeps input aspect ratio). | Lower to `720` for quicker test renders. |

---

## How It Works

1. **Global tone calibration:** Samples 30 evenly spaced frames across the whole clip and computes quantile thresholds from `SHARES`. Using one shared set of thresholds keeps brightness consistent so the animation **does not flicker** between frames.
2. **Pre-processing per frame:** Applies optional `--rotate` and `--band` crop, downscales the frame to the dot grid (`cols × rows`) with `INTER_AREA`, smooths flat regions with a bilateral filter, converts to grayscale, enhances local detail with CLAHE, and applies the `GAMMA` lookup table.
3. **Posterization & halftone rendering:** Maps each grid cell to one of the 5 `PALETTE` tones, then blends anti-aliased circular dots (8× supersampled and Lanczos-downscaled) onto the `BG` canvas.
4. **Encoding:** Pipes raw RGB frames to `ffmpeg` (`libx264`, CRF 21, `yuv420p`, `+faststart`, copying original audio if present), or falls back to OpenCV `mp4v` if FFmpeg isn't available.

---

## Troubleshooting

- **`python` is not recognized:** Try `py` (Windows) or `python3` (macOS/Linux), or reinstall Python with **"Add python.exe to PATH"** checked.
- **`ModuleNotFoundError: No module named 'cv2'` (or `numpy` / `PIL`):** Run `pip install opencv-python numpy pillow` in the same terminal/virtual environment you use to run the script.
- **`ffmpeg not found: output will have no audio`:** The video will still render, just silently and with OpenCV's `mp4v` codec. Install FFmpeg (Step 4) and restart your terminal to get audio + H.264 output.
- **`cannot open <file>`:** Check the filename spelling, make sure the terminal is in the same folder as the video, and wrap paths containing spaces in quotes `"..."`.
- **Rendering feels slow or output file is large:** Try a higher `CELL` value (e.g. `8`), a smaller `OUT_W` (e.g. `720`), or trim your input video to 10–15 seconds.
