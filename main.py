"""
Sorting Race - the same shuffled rainbow, 3 sorting algorithms
Every ring is a rainbow that was shuffled. The algorithms swap two colours at a time until the rainbow is back in order.
Who finishes first? Saves ONE vertical video (sorting_race.mp4) in this same folder.
Run:  python main.py
Needs: pip install numpy pillow imageio imageio-ffmpeg
"""
import colorsys
import math
import os

import numpy as np
from PIL import Image, ImageDraw
import imageio.v2 as imageio

import recorder                         # footer text and font

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # IDLE / Jupyter have no __file__
    HERE = os.getcwd()

# ---------- settings ----------
FPS = 30
N = 120                                 # colours in every ring
SWAPS_PER_FRAME = 10                    # every algorithm may swap this many times per video frame
HOLD_FRAMES = 75                        # how long the finished picture stays on screen
START_FRAMES = 24                       # how long the shuffled rainbow is shown before the race starts
rng = np.random.default_rng(4)
shuffled = list(rng.permutation(N))


# ---------- the 3 algorithms: each one returns the list of swaps it makes ----------
def bubble_sort(a):
    a, swaps = a[:], []
    for end in range(len(a) - 1, 0, -1):
        for i in range(end):
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                swaps.append((i, i + 1))
    return swaps


def quick_sort(a):
    a, swaps = a[:], []

    def sort(lo, hi):
        if lo >= hi:
            return
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            if a[j] < pivot:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    swaps.append((i, j))
                i += 1
        if i != hi:
            a[i], a[hi] = a[hi], a[i]
            swaps.append((i, hi))
        sort(lo, i - 1)
        sort(i + 1, hi)

    sort(0, len(a) - 1)
    return swaps


def heap_sort(a):
    a, swaps = a[:], []

    def sift(root, end):
        while 2 * root + 1 <= end:
            child = 2 * root + 1
            if child + 1 <= end and a[child] < a[child + 1]:
                child += 1
            if a[root] < a[child]:
                a[root], a[child] = a[child], a[root]
                swaps.append((root, child))
                root = child
            else:
                return

    for start in range(len(a) // 2 - 1, -1, -1):
        sift(start, len(a) - 1)
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        swaps.append((0, end))
        sift(0, end - 1)
    return swaps


RACERS = [("QUICK SORT", quick_sort(shuffled)), ("HEAP SORT", heap_sort(shuffled)), ("BUBBLE SORT", bubble_sort(shuffled))]
state = [list(shuffled) for _ in RACERS]                 # the current colour order of every ring
done_at = [None] * len(RACERS)                           # frame at which each ring was finished
last = [(-1, -1)] * len(RACERS)                          # the two colours swapped most recently

# ---------- drawing ----------
SS = 2                                                   # draw at double size, then shrink (smooth edges)
W, H = 1080, 1920
CENTERS = [485, 950, 1415]
R_OUT, R_IN = 238, 126
BG = (6, 3, 18)
HUE_COLORS = [tuple(int(255 * c) for c in colorsys.hsv_to_rgb(0.92 - 0.88 * v / (N - 1), 0.82, 1.0)) for v in range(N)]


def picture(frame_no, swaps_done):
    img = Image.new("RGB", (W * SS, H * SS), BG)
    draw = ImageDraw.Draw(img)
    for r, (name, swaps) in enumerate(RACERS):
        cx, cy = W / 2 * SS, CENTERS[r] * SS
        box = (cx - R_OUT * SS, cy - R_OUT * SS, cx + R_OUT * SS, cy + R_OUT * SS)
        for i, value in enumerate(state[r]):
            a0, a1 = -90 + 360 * i / N, -90 + 360 * (i + 1) / N
            color = (255, 255, 255) if i in last[r] and done_at[r] is None else HUE_COLORS[value]
            draw.pieslice(box, a0 - 0.35, a1 + 0.35, fill=color)
        hole = R_IN * SS
        draw.ellipse((cx - hole, cy - hole, cx + hole, cy + hole), fill=BG)
        draw.ellipse((cx - R_OUT * SS - 6, cy - R_OUT * SS - 6, cx + R_OUT * SS + 6, cy + R_OUT * SS + 6),
                     outline=(40, 30, 70), width=3)
        n = min(swaps_done, len(swaps))
        draw.text((cx, cy - 30 * SS), name, font=recorder._font(31 * SS), fill=(255, 255, 255), anchor="mm")
        if done_at[r] is None:
            draw.text((cx, cy + 26 * SS), f"{n:,} swaps", font=recorder._font(27 * SS), fill=(190, 195, 230), anchor="mm")
        else:
            draw.text((cx, cy + 26 * SS), f"SORTED  {len(swaps):,}", font=recorder._font(27 * SS), fill=(120, 255, 190),
                      anchor="mm")
    img = img.resize((W, H), Image.LANCZOS)
    draw = ImageDraw.Draw(img)
    draw.text((W / 2, 118), "S O R T I N G   R A C E", font=recorder._font(40), fill=(255, 255, 255), anchor="mm")
    draw.text((W / 2, 178), "same rainbow  ·  3 algorithms", font=recorder._font(31), fill=(190, 195, 230), anchor="mm")
    return np.asarray(img)


# ---------- run the race and record it ----------
out = os.path.join(HERE, "sorting_race.mp4")
writer = imageio.get_writer(out, fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                            pixelformat="yuv420p",
                            ffmpeg_params=["-crf", "22", "-maxrate", "10M", "-bufsize", "20M",
                                           "-preset", "medium", "-movflags", "+faststart"])
try:
    swaps_done = 0
    frame_no = 0
    finished_since = None
    while True:
        if frame_no >= START_FRAMES:
            for _ in range(SWAPS_PER_FRAME):
                swaps_done += 1
                for r, (_, swaps) in enumerate(RACERS):
                    if swaps_done <= len(swaps):
                        i, j = swaps[swaps_done - 1]
                        state[r][i], state[r][j] = state[r][j], state[r][i]
                        last[r] = (i, j)
                    elif done_at[r] is None:
                        done_at[r] = frame_no
        writer.append_data(recorder.footer_array(picture(frame_no, swaps_done), backdrop=False))
        frame_no += 1
        if all(d is not None for d in done_at):
            finished_since = finished_since if finished_since is not None else frame_no
            if frame_no - finished_since > HOLD_FRAMES:
                break
        if frame_no % 30 == 0:
            print(f"Rendering frame {frame_no} ...", flush=True)
finally:
    writer.close()
assert all(s == sorted(s) for s in state), "a ring is not sorted!"
print("Done ->", out)
