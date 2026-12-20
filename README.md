# Sorting Race

The same shuffled rainbow, sorted by Quick sort, Heap sort and Bubble sort. Watch who wins, in Python.

Part of the **100 Days of Code** series by **Coding with Vishesh** (@codingwithvishesh).

## Tech
numpy + pillow

## Setup
```bash
pip install pillow numpy imageio imageio-ffmpeg
```

## Run
```bash
python main.py
```

## Video (auto-saved)
When the run finishes, a vertical 1080x1920 (9:16) video named **sorting_race.mp4** is saved in this same folder, ready to upload as an Instagram Reel.
The footer "made with ❤️ codingwithvishesh" is already added at the bottom of the video.
No window opens. Rendering takes about 1 minute and the terminal shows the progress.

## How it works
Three rings hold the same shuffled rainbow. In every video frame each algorithm may swap 10 colors. Quick sort needs only 367 swaps, Heap sort 721, and Bubble sort 3,599. The code records every swap, so the video shows exactly what each algorithm does.

## Settings (top of main.py)
- `N`: number of colors in every ring
- `SWAPS_PER_FRAME`: speed of the race
- `RACERS`: the algorithms in the race (you can add your own function that returns a list of swaps)
- `default_rng(4)`: change the number for a different shuffle
- `START_FRAMES`, `HOLD_FRAMES`: how long the start and the finish stay on screen

## Follow
Instagram: @codingwithvishesh
