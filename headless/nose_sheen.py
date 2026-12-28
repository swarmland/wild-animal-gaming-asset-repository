"""Compare central nostril windows and upper nose in matched dogleather footage."""
import subprocess
import sys

import numpy as np

for name in sys.argv[1:]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", name, "-vf", "scale=720:450",
        "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    frames = np.frombuffer(raw, np.uint8).reshape(240, 450, 720)
    delta = frames[120:].astype(float) - frames[:120]
    for col in [268, 447]:
        region = delta[48, 218:238, col-9:col+9]
        print(name, "nostril", col, "mean abs and max", abs(region).mean(), abs(region).max())
        assert abs(region).mean() < 1 and abs(region).max() <= 5
    for clip in (delta[:24], delta[24:]):
        marks = (clip[:, 80:218, 125:595] > 10).sum(axis=(1, 2))
        print("median brightened pixels", np.median(marks))
        assert np.median(marks) > 20
