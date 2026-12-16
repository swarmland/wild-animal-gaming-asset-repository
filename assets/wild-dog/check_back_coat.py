"""Compare isolated vertical spikes along the back in paired Godot renders."""
from pathlib import Path
import subprocess
import numpy as np

path = Path(__file__).with_name("back-coat.mp4")
counts, detail = [], []
with subprocess.Popen(["ffmpeg","-v","error","-xerror","-i",str(path),
                       "-pix_fmt","gray","-f","rawvideo","-"], stdout=subprocess.PIPE) as proc:
    for _ in range(120):
        pair = np.frombuffer(proc.stdout.read(1440*960), "u1").reshape(2,480,1440).astype(np.int16)
        upper = pair[:,32:296,160:-160]
        # A single bright or dark pixel between two quieter neighbors.
        d = np.diff(upper, axis=1)
        isolated = ((d[:,1:] > 24) & (d[:,:-1] < -24)) | ((d[:,1:] < -24) & (d[:,:-1] > 24))
        counts.append(isolated.sum((1,2)))
        side = pair[:,340:,160:-160]
        detail.append(np.abs(side[:,4:] - side[:,:-4]).mean((1,2)))
    assert not proc.stdout.read(1) and proc.wait() == 0
for label, clip in [("Trot",slice(24)), ("Listen",slice(24,None))]:
    spikes = np.mean(counts[clip],axis=0)
    texture = np.mean(detail[clip],axis=0)
    print(label, "mean isolated pixels", spikes, "lower strip contrast", texture)
    assert spikes[1] < spikes[0] and texture[1] > .9 * texture[0]
