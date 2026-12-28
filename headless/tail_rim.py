"""Compare brightest values over the tip and pale rings at the start of Stalk."""
import subprocess
import sys

import numpy as np

for name in sys.argv[1:]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", name, "-vf",
        r"select=eq(n\,0)+eq(n\,150),crop=410:132:252:590",
        "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    frames = np.frombuffer(raw, np.uint8).reshape(2, -1)
    print(name, "99.5th percentile", np.percentile(frames, 99.5, axis=1),
          "over 215", (frames > 215).sum(axis=1))
