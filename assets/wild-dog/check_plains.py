"""Check matched eye footage. Compression noise can differ between halves."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name("plains.mp4")
with subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
                       "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                      stdout=subprocess.PIPE) as video:
    counts = []
    for i in range(120):
        pair = np.frombuffer(video.stdout.read(1632*510), np.uint8).reshape(510,1632)
        left, right = np.split(pair,2,axis=1)
        delta = right.astype(np.int16)-left
        counts.append(int(np.count_nonzero(delta>12)))
    assert not video.stdout.read(1)
    assert video.wait()==0
for clip, part in [("Trot",counts[:24]),("Listen",counts[24:])]:
    print(clip, "pixels brighter by >12, min/median/max", np.percentile(part,[0,50,100]))
    assert np.median(part)>100
# The eyelids obscure the highlights at frames 101 and 102.
print("closure",counts[98:106])
assert max(counts[101:103])==0

# Optional full-size Godot captures, 120 frames before then 120 after.
# Crop a fixed window around the tracked eye in each 1440 x 900 frame.
import sys
for path in sys.argv[1:]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", path,
        "-vf", "crop=544:288:448:306", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    before, after = np.frombuffer(raw, np.uint8).reshape(2,120,288,544)
    diff = after.astype(np.int16) - before
    changed = (diff > 12).sum(axis=(1,2))
    peak = np.abs(diff[101:103]).max()
    print(path, "median pixels per clip", np.median(changed[:24]),
          np.median(changed[24:]), "peak closed difference", peak)
    assert np.median(changed[:24]) > 500 and np.median(changed[24:]) > 500
    assert peak <= 20
