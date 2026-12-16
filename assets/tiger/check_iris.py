"""Check matched eye footage. Compression noise can differ between halves."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name("iris.mp4")
with subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
                       "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                      stdout=subprocess.PIPE) as video:
    counts = []
    for i in range(150):
        pair = np.frombuffer(video.stdout.read(1632*510), np.uint8).reshape(510,1632)
        left, right = np.split(pair,2,axis=1)
        delta = right.astype(np.int16)-left
        counts.append(int(np.count_nonzero(delta>20)))
    assert not video.stdout.read(1)
    assert video.wait()==0
for clip, part in [("Stalk",counts[:54]),("LookAround",counts[54:])]:
    print(clip, "pixels brighter by >20, min/median/max", np.percentile(part,[0,50,100]))
    assert np.median(part)>100
# Frames 124 and 127 still expose a narrow strip of iris.
print("closure",counts[122:129])
assert max(counts[125:127])==0

# Optional full-size Godot captures, 150 frames before then 150 after.
# Crop a fixed window around the tracked eye in each 1440 x 900 frame.
import sys
for path in sys.argv[1:]:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", path,
        "-vf", "crop=544:288:448:306", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    before, after = np.frombuffer(raw, np.uint8).reshape(2,150,288,544)
    diff = after.astype(np.int16) - before
    changed = (diff > 20).sum(axis=(1,2))
    peak = np.abs(diff[125:127]).max()
    print(path, "median pixels per clip", np.median(changed[:54]),
          np.median(changed[54:]), "peak closed difference", peak)
    assert np.median(changed[:54]) > 1000 and np.median(changed[54:]) > 1000
    assert peak <= 20
