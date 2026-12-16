"""Check matched field-light captures. Accept additional LOD pairs as arguments."""
from pathlib import Path
import subprocess
import sys
import numpy as np

for movie in sys.argv[1:] or [Path(__file__).with_name("ear-light.mp4")]:
    raw = subprocess.check_output(["ffmpeg","-v","error","-xerror","-i",str(movie),
        "-vf","scale=640:280","-pix_fmt","rgb24","-f","rawvideo","-"])
    frame = np.frombuffer(raw,"u1").reshape(150,280,640,3)
    off,on = np.split(frame,2,axis=2)
    delta = on.astype(np.int16)-off
    # Compare the red-blue difference to suppress common luminance variation
    # from compression. Warmth must vary with angle during each orbit.
    warmth = delta[:,:,:,0]-delta[:,:,:,2]
    for name,clip in [('Trot',warmth[:54]),('Listen',warmth[54:])]:
        area = (clip>12).mean((1,2))
        peak = np.max(np.abs(np.diff(clip.mean((1,2)))))
        print(Path(movie).name,name,'warm fraction min/max',area.min(),area.max(),
              'largest change in average warmth',peak)
        assert area.min()<.01 and .015<area.max()<.15
        assert peak<1.
