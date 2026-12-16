"""Regression check for the top edge of the neck in the matched Stalk view."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from hock_flex import Leg

for level in range(3):
    mesh = Leg(Path(__file__).with_name(f'tiger-lod{level}.glb').read_bytes())
    u = mesh.uv[:,0]*2048
    x,y,z = mesh.v.T
    top = (u>1542)&(x>.49)&(y>1.09)&(abs(z)<.076)
    print(level, top.sum(), np.unique(mesh.v[top],axis=0).shape[0])
    assert (top&(u<1550)).any() and (top&(u>2040)).any()

for film in sys.argv[1:] or [Path(__file__).with_name('crest.mp4')]:
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(film),'-frames:v','1',
                                   '-pix_fmt','rgb24','-f','rawvideo','-'])
    halves = np.split(np.frombuffer(raw,np.uint8).reshape(840,2400,3),2,axis=1)
    scores=[]
    for frame in halves:
        # From green background to orange hair. Stay clear of both ears.
        patch = frame[215:360,380:624].astype(float)
        orange = patch[:,:,0]-patch[:,:,1]>12
        assert orange.any(axis=0).all() and not orange[0].any()
        edge = orange.argmax(axis=0)
        scores.append(abs(np.diff(edge)).mean())
    print(film, 'mean adjacent height step in pixels', *scores)
    assert scores[1]<scores[0]
