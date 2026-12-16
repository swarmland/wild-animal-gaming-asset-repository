"""Check muzzle coverage and the head-tracked Godot comparison."""
import subprocess
from check_hock import Leg, root
import numpy as np

for path in sorted(root.glob('wild-dog-lod?.glb')):
    m = Leg(path.read_bytes())
    u,y = (m.uv*2048).T
    x = abs(u-768.)
    t = np.clip((x-104.)/49.,0,1)
    mid = np.clip((x-22.)/38.,0,1)
    first = 1415.+17.*mid*mid*(3.-2.*mid)-89.*t*t*(3.-2.*t)
    mask = (y>first)&(y<1750)&(x<209)&(np.hypot((x-144.)/83.,(y-1640.)/102.)>1.)
    changes = np.any([(a!=0).any(1) for a in m.morph],axis=0)
    print(path.name,mask.sum(),m.v[mask].min(0),m.v[mask].max(0),'overlap', (mask&changes).sum())
    travel = max(np.linalg.norm(a[mask],axis=1).max() for a in m.morph)*1000
    print('maximum morph offset in mm',travel)
    assert travel<.008 and m.v[mask,0].max()<.904 and m.v[mask,1].min()>.75

cmd = ['ffmpeg','-v','error','-xerror','-i',str(root/'snout.mp4'),
       '-pix_fmt','gray','-f','rawvideo','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for clip, count in [('Trot',24),('Listen',96)]:
        samples = []
        for _ in range(count):
            frame = np.frombuffer(proc.stdout.read(1920*600),'u1').reshape(600,1920)
            a,b = np.split(frame,2,axis=1)
            delta = b.astype(float)-a
            center = delta[210:390,390:570]
            samples.append([delta.mean(),np.abs(center).mean()])
        mean, effect = np.array(samples).T
        peak = abs(np.diff(mean)).max()
        print(clip,'central mean absolute change',effect.mean(),'max step in mean change',peak)
        assert peak<1. and effect.mean()>1.
    assert not proc.stdout.read(1) and proc.wait()==0
