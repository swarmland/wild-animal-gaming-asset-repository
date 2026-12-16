"""Measure the horizontal crease at the trunk texture boundary, in frontal views."""
from pathlib import Path
import numpy as np
import subprocess

film = Path(__file__).with_name("shaft-skin.mp4")
filters = "split[a][b];[a]crop=180:420:252:240[x];[b]crop=180:420:936:240[y];[x][y]hstack"
raw = subprocess.check_output(["ffmpeg","-v","error","-xerror","-i",str(film),
    "-filter_complex",filters,"-f","rawvideo","-pix_fmt","gray","-"])
pair = np.frombuffer(raw,"u1").reshape(144,420,2,180).astype(float)
for name, start, frames in [("Walk",0,48),("EarFan",48,96)]:
    # The orbit sweeps from a profile behind the tusk to a frontal view.
    a = .69+.71*np.sin(2*np.pi*np.arange(frames)/frames)
    view = pair[start:start+frames][np.abs(a)<.40]
    rows = view.mean(3)
    diff = np.abs(rows[:,10:]-rows[:,:-10])
    crease = diff[:,155:255].max(1).mean(0)
    peak = diff.max(1).mean(0)
    detail = np.abs(view[:,:,:,5:]-view[:,:,:,:-5]).mean((0,1,3))
    print(name, len(view), "central step", crease, "full crop peak", peak, "horizontal contrast", detail)
    assert crease[1] < crease[0] and peak[1] < peak[0]
    assert detail[1] > .90*detail[0]
