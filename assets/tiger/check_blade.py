"""Measure the scale of contrast in paired, aligned shoulder films."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def inspect(path):
    raw = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(path), '-vf', 'scale=900:385:flags=area',
        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
    frames = np.frombuffer(raw, np.uint8).reshape(168, 385, 2, 450)
    # Compare a fixed central patch of the shoulder. The camera switches
    # sides at the start of LookAround. Each pair shares one camera pose.
    for loop, clip in [('Stalk', frames[:72]), ('LookAround', frames[72:])]:
        patch = clip[:, 55:235, :, 133:317].astype(np.float32)
        mean = patch.mean(axis=(0, 1, 3))
        # Compare fine grain with wider streaks after 8x8 area averaging.
        coarse = patch[:, :176].reshape(len(patch), 22, 8, 2, 23, 8).mean((2, 5))
        grain = np.abs(np.diff(patch, axis=3)).mean((0, 1, 3))
        bars = np.abs(np.diff(coarse, axis=3)).mean((0, 1, 3))
        print(path.name, loop, 'mean', mean, 'grain', grain, 'bars', bars)
        assert np.isfinite(grain).all() and min(grain) > 0
        assert abs(mean[0] - mean[1]) < 10


for film in sys.argv[1:] or [Path(__file__).with_name('shoulder-fur.mp4')]:
    inspect(Path(film))
