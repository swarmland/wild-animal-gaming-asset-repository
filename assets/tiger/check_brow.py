"""Check the rendered brow effect across synchronized pairs, allowing for H.264 noise."""
from pathlib import Path
import subprocess

import numpy as np

film = Path(__file__).with_name("brow.mp4")
with subprocess.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(film),
                       "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                      stdout=subprocess.PIPE) as video:
    y,x = np.ogrid[-255:255,-408:408]
    center = (x*x+y*y)<35**2
    surround = (x*x+y*y)>215**2
    for clip,count in [("Stalk",54),("LookAround",96)]:
        samples = []
        for _ in range(count):
            pair = np.frombuffer(video.stdout.read(1632*510), np.uint8).reshape(510,1632)
            a,b = np.split(pair,2,axis=1)
            delta = b.astype(np.float32)-a
            samples.append([np.abs(delta[center]).mean(),np.abs(delta[surround]).mean(),delta.mean()])
        core,outer,mean = np.array(samples).T
        print(clip,"peak center MAE",core.max(),"minimum outer MAE",outer.min(),
              "peak step in mean difference",np.abs(np.diff(mean)).max())
        assert core.max()<3. and outer.min()>4.
        assert np.abs(np.diff(mean)).max()<.5
    assert not video.stdout.read(1)
    assert video.wait()==0
