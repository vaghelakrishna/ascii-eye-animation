import argparse, shutil, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw

# tones measured from the reference artwork (RGB, dark -> light) and their area share
PALETTE = np.array([[36,23,24],[114,72,64],[167,120,109],[228,185,172],[247,238,229]], np.uint8)
SHARES  = [0.22, 0.20, 0.27, 0.15, 0.16]
BG      = (14, 13, 12)      # RGB, warm near-black
CELL    = 5                 # dot pitch in output pixels
RADIUS  = 0.54              # dot radius / cell
GAMMA   = 0.90              # <1 darkens midtones, >1 lifts them
CLIP    = 1.6               # CLAHE local contrast
OUT_W   = 1080              # height follows the source ratio

def dot_mask(cell, radius):
    s = 8
    im = Image.new("L", (cell*s, cell*s), 0)
    c, r = cell*s/2, radius*cell*s
    ImageDraw.Draw(im).ellipse((c-r, c-r, c+r, c+r), fill=255)
    return np.asarray(im.resize((cell, cell), Image.LANCZOS), np.float32)/255

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("-o", "--output", default="output_ascii.mp4")
    ap.add_argument("--rotate", choices=["none","cw","ccw"], default="none")
    ap.add_argument("--band", help="x,y,w,h fractions (after rotation): letterboxed strip")
    a = ap.parse_args()
    rot = {"cw": cv2.ROTATE_90_CLOCKWISE, "ccw": cv2.ROTATE_90_COUNTERCLOCKWISE}.get(a.rotate)
    band = [float(v) for v in a.band.split(",")] if a.band else None

    def prep(f):
        if rot is not None: f = cv2.rotate(f, rot)
        if band:
            h, w = f.shape[:2]; x, y, bw, bh = band
            f = f[int(y*h):int((y+bh)*h), int(x*w):int((x+bw)*w)]
        return f

    cap = cv2.VideoCapture(a.input)
    if not cap.isOpened(): raise SystemExit("cannot open " + a.input)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = int(cap.get(3)), int(cap.get(4))
    ow, oh = OUT_W, int(round(OUT_W*H/W/CELL))*CELL
    cols = ow//CELL
    ok, first = cap.read()
    fh, fw = prep(first).shape[:2]
    rows = min(oh//CELL, round(cols*fh/fw))
    top = (oh//CELL - rows)//2*CELL

    clahe = cv2.createCLAHE(clipLimit=CLIP, tileGridSize=(8,8))
    lut = np.array([255*(i/255)**(1/GAMMA) for i in range(256)], np.uint8)
    def tone(f):
        s = cv2.resize(prep(f), (cols, rows), interpolation=cv2.INTER_AREA)
        s = cv2.bilateralFilter(s, 5, 30, 3)   # flatter poster patches
        return cv2.LUT(clahe.apply(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)), lut)

    # one set of thresholds for the whole clip, so tones do not flicker
    samples = []
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    for i in np.linspace(0, n-1, 30).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, f = cap.read()
        if ok: samples.append(tone(f))
    thresholds = np.quantile(np.stack(samples), np.cumsum(SHARES)[:-1])
    cap.release(); cap = cv2.VideoCapture(a.input)

    mask = np.tile(dot_mask(CELL, RADIUS), (rows, cols))[..., None]
    bg = np.array(BG, np.float32)
    ff = shutil.which("ffmpeg")
    if ff:
        cmd = [ff,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{ow}x{oh}",
               "-r",str(fps),"-i","-","-i",a.input,"-map","0:v","-map","1:a?","-c:a","copy",
               "-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p",
               "-movflags","+faststart",a.output]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    else:
        vw = cv2.VideoWriter(a.output, cv2.VideoWriter_fourcc(*"mp4v"), fps, (ow, oh))
        print("ffmpeg not found: output will have no audio")

    canvas = np.empty((oh, ow, 3), np.uint8)
    count = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        col = PALETTE[np.digitize(tone(f), thresholds)]
        big = col.repeat(CELL,0).repeat(CELL,1).astype(np.float32)
        canvas[:] = BG
        canvas[top:top+rows*CELL] = (bg + (big-bg)*mask + .5).astype(np.uint8)
        if ff: enc.stdin.write(canvas.tobytes())
        else: vw.write(canvas[..., ::-1])
        count += 1
    if ff:
        enc.stdin.close()
        if enc.wait(): raise SystemExit("ffmpeg failed")
    else: vw.release()
    print(count, "frames ->", a.output, f"{ow}x{oh} @ {fps}")

if __name__ == "__main__": main()
