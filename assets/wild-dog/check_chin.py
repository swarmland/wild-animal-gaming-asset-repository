"""Compare effective chin coverage at 24 head-tracked Listen poses."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name('chin-outline.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-pix_fmt','rgb24','-f','rawvideo','-']
frames = []
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for _ in range(24):
        frame = np.frombuffer(proc.stdout.read(1440*1140*3),'u1').reshape(3,380,1440,3).astype('f')
        green = frame[...,1]-np.maximum(frame[...,0],frame[...,2])
        coverage = 1.-np.clip(green/255.,0.,1.)
        widths = coverage.sum(1)*206./1440.
        if 7 <= len(frames) <= 17:
            widths = widths[:,::-1]
        widths = widths[:,400:1100]
        frames.append(widths)
    assert not proc.stdout.read(1) and proc.wait()==0

ref,old,new = np.stack(frames,axis=1)
for label,ids in [('profile',[0,12]),('all',range(24))]:
    a,b = [abs(ref[ids]-w[ids]) for w in (old,new)]
    print(label,'mean absolute gap mm',a.mean(),b.mean(),'P95',np.percentile(a,95),np.percentile(b,95))
    assert b.mean()<a.mean() and np.percentile(b,95)<np.percentile(a,95)
