"""Compare the moving sky reflection and eyelid occlusion in Godot Web."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name("forest-eye.mp4")
samples = []
with subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
                       "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                      stdout=subprocess.PIPE) as video:
    for frame in range(150):
        pair = np.frombuffer(video.stdout.read(1632*510), np.uint8).reshape(510,1632)
        before, after = np.split(pair.astype(np.int16),2,axis=1)
        delta = after - before
        samples.append([(delta < -14).sum(), (delta > 14).sum()])
    assert not video.stdout.read(1) and video.wait()==0
for name, clip in [("Stalk",samples[:54]),("LookAround",samples[54:])]:
    typical = np.median(clip,axis=0)
    print(name,"median pixels darker, brighter by over 14",typical)
    assert typical[0] > 50

# Compression changes a few pixels even at closure. Check lossless captures
# for both the fully closed frames and their partially open neighbors.
sheet = film.with_name("forest-blink.png")
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(sheet),
                               "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
eyes = np.frombuffer(raw, np.uint8).reshape(3,2,204,6,480,3)
counts = np.any(eyes[:,0] != eyes[:,1],axis=-1).sum(axis=(1,3))
print("changed pixels in frames 123 through 128 by LOD", counts)
assert (counts[:,2:4] == 0).all()
assert (counts[:,[0,1,4,5]] > 0).all()
