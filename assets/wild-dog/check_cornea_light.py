"""Compare the broad reflected band and point highlights in paired eye footage."""
from pathlib import Path
import sys
import subprocess
import numpy as np

def measure(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
                                 '-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,'u1').reshape(120,320,2,544).transpose(0,2,1,3).astype(float)
    # A head-tracked window shared by the two settings. Measure the
    # steepest downward drop in a 70-pixel-wide strip near the pupil.
    window=frames[:,:,110:184,237:307]
    rows=window.mean(3)
    drop=(rows[:,:,:-8]-rows[:,:,8:]).max(2)
    glint=frames[:,:,72:188,165:379].max((2,3))
    for clip,part in [('Trot',slice(24)),('Listen',slice(24,None))]:
        before,after=np.median(drop[part],axis=0)
        peaks=np.median(glint[part],axis=0)
        assert after<before and abs(peaks[0]-peaks[1])<8
        print(clip,'median drop',np.median(drop[part],axis=0),'peak',np.median(glint[part],axis=0))
    assert np.mean(abs(frames[101:103,0]-frames[101:103,1]),axis=(1,2)).max()<1.5
    print('closed frames' ,np.mean(abs(frames[101:103,0]-frames[101:103,1]),axis=(1,2)))
for path in sys.argv[1:] or [Path(__file__).with_name("cornea-light.mp4")]:
    measure(path)
