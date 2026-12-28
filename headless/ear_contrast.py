"""Compare adjacent shadowed and sunlit skin patches in earshade frame zero."""
import subprocess
import sys

import numpy as np

for movie in sys.argv[1:]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", movie, "-vf", r"select=eq(n\,0)+eq(n\,144)",
        "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    frames = np.frombuffer(raw, np.uint8).reshape(2, 900, 1440)
    # Side view at the start of Walk, below the outer edge of the ear.
    shadow = frames[:, 414:478, 904:996].mean(axis=(1, 2))
    lit = frames[:, 414:478, 1214:1306].mean(axis=(1, 2))
    print(movie, "shaded", shadow.round(1), "lit", lit.round(1),
          "contrast", (1 - shadow / lit).round(3))
    assert shadow[0] < shadow[1] < lit[1]
    assert abs(lit[1] - lit[0]) < 5
