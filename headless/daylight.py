"""Compare 12 controlled views at each mesh level against the prior lighting."""
import numpy as np
import subprocess
from pathlib import Path

def read_frames(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(path/'%04d.jpg'),
        '-frames:v','12','-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(raw,np.uint8).reshape(3,4,900,1440)

for i in range(3):
    a,b = [read_frames(Path('/private/tmp')/(key+'finallight'+str(i))) for key in ('rimcatcoat','overhead')]
    for name,old,new in zip(['elephant','tiger','wild-dog'],a,b):
        # Includes the grounding change. Exclude unchanged background pixels.
        delta = new.astype(np.int16)-old
        changed = abs(delta)>8
        assert np.all(changed.sum((1,2))>1000)
        print(i,name,'changed pixels',changed.sum((1,2)), 'mean gray',round(old[changed].mean(),2),round(new[changed].mean(),2),
              '>=250 before/after',int((old>=250).sum()),int((new>=250).sum()))
