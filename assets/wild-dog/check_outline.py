"""Compare effective foreground widths at 24 head-tracked Listen poses."""
from pathlib import Path
import subprocess
import numpy as np

film = Path(__file__).with_name('outline.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-pix_fmt','rgb24','-f','rawvideo','-']
frames = []
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for _ in range(24):
        frame = np.frombuffer(proc.stdout.read(1440*840*3),'u1').reshape(3,280,1440,3).astype('f')
        green = frame[...,1]-np.maximum(frame[...,0],frame[...,2])
        coverage = 1.-np.clip(green/255.,0.,1.)
        widths = coverage.reshape(3,280,2,720).sum(-1)*445./1440.
        frames.append(widths)
    assert not proc.stdout.read(1) and proc.wait()==0

ref,old,new = np.stack(frames,axis=1)
for label,ids in [('front',[0,12]),('all',range(24))]:
    a,b = [abs(ref[ids]-w[ids]) for w in (old,new)]
    print(label,'mean absolute gap mm',a.mean(),b.mean(),'P95',np.percentile(a,95),np.percentile(b,95))
    assert b.mean()<a.mean() and np.percentile(b,95)<np.percentile(a,95)
