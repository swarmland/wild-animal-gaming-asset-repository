"""Compare two synchronized halves of the ear undercoat preview."""
from pathlib import Path
import subprocess
import numpy as np

movie=Path(__file__).with_name("earcoat.mp4")
cmd=["ffmpeg","-v","error","-i",str(movie),"-vf","scale=1024:320","-pix_fmt","gray","-f","rawvideo","pipe:1"]
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for clip,n in [("Trot",54), ("Listen",96)]:
        frames=np.frombuffer(proc.stdout.read(n*1024*320),np.uint8).reshape(n,320,1024)
        left,right=np.split(frames,2,axis=2)
        delta=right.astype(np.float32)-left
        mean=delta.mean(axis=(1,2))
        steps=np.abs(np.diff(mean))
        print(clip, "mean absolute luma difference", np.abs(delta).mean(),
              "peak change in average contribution", steps.max())
        assert np.isfinite(steps).all() and np.abs(delta).mean()>0 and steps.max()<1.
    assert not proc.stdout.read(1) and proc.wait()==0
