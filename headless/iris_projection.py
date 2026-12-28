"""Measure the projected width of the central UV disc in dogfocus renders."""
import subprocess
import sys

import numpy as np


def measure(movie):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", movie, "-vf",
        r"select=lt(mod(n\,126)\,6),crop=1440:300:0:300",
        "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    frames = np.frombuffer(raw, np.uint8).reshape(2, 6, 300, 1440, 3)
    r, g, b = frames.transpose(4, 0, 1, 2, 3)
    disc = (r > 178) & (g < 75) & (b > 178)
    ratios = np.empty((2, 6, 2))
    centers = np.empty_like(ratios)
    for i, views in enumerate(disc):
        for j, mask in enumerate(views):
            for k, eye in enumerate(np.split(mask, 2, axis=1)):
                y, x = np.where(eye)
                assert len(x) > 100, (movie, i, j, k)
                ratios[i,j,k] = (np.ptp(x)+1)/(np.ptp(y)+1)
                centers[i,j,k] = x.mean() + 720*k
    print(movie, "frontal ratio", ratios[:,0,:].round(3),
          "frontal spacing px", np.diff(centers[:,0,:]).ravel().round(2),
          "oblique min", ratios[:,3:5,:].min(axis=(1,2)).round(3))
    assert np.all(abs(1-ratios[1,0]) < abs(1-ratios[0,0]))
    assert np.min(ratios[1,3:5]) > np.min(ratios[0,3:5])
    assert np.max(abs(centers[:,0]-centers[:,5])) < 1


for name in sys.argv[1:]:
    measure(name)
