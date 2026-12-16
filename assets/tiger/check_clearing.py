"""Check matched eye footage. Compression noise can differ between halves."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name("clearing.mp4")
with subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
                       "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                      stdout=subprocess.PIPE) as video:
    counts = []
    for i in range(150):
        pair = np.frombuffer(video.stdout.read(1632*510), np.uint8).reshape(510,1632)
        left, right = np.split(pair,2,axis=1)
        delta = right.astype(np.int16)-left
        counts.append(int(np.count_nonzero(delta>48)))
    assert not video.stdout.read(1)
    assert video.wait()==0
for clip, part in [("Stalk",counts[:54]),("LookAround",counts[54:])]:
    print(clip, "pixels brighter by >48, min/median/max", np.percentile(part,[0,50,100]))
    assert np.median(part)>10
# The upper lid covers the reflection during LookAround.
print("closure",counts[122:129])
assert max(counts[124:128])==0
