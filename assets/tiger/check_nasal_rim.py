"""Compare the nasal bridge and nose leather in matched Godot frames."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from hock_flex import Leg

# Include the extra support rows at the edge of the nose. Check all
# affected vertices are on the muzzle and outside the animated eyelids.
for lod,expected in enumerate((150,54,15)):
    mesh=Leg(Path(__file__).with_name(f'tiger-lod{lod}.glb').read_bytes())
    u,v=(mesh.uv*2048).T
    support=(abs(u-768)<102)&(v>1350)&(v<1492)
    points=mesh.v[support]
    assert len(points)==expected
    assert (points[:,0]>1.08).all() and (abs(points[:,2])<.091).all()
    assert not any(delta[support].any() for delta in mesh.shapes)
    print(lod,expected,'vertices on muzzle')

path = sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('nasal-rim.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-']
with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
    for clip,count in [('Stalk',54),('LookAround',96)]:
        contrast,steps,leather,pits = [],[],[],[]
        for i in range(count):
            data=proc.stdout.read(1728*540)
            pair=np.frombuffer(data,np.uint8).reshape(540,1728).astype(np.float32)
            a,b=np.split(pair,2,axis=1)
            steps.append((b-a).mean())
            if abs(.52+.61*np.sin(2*np.pi*i/count))<.08:
                leather.append(np.abs(a-b)[357:392,398:466].mean())
                # Dark pixels inside both nostril regions in the earlier frame.
                for side in (slice(247,368),slice(496,617)):
                    patch=a[338:416,side]
                    keep=patch<38
                    assert keep.sum()>200
                    pits.append(np.abs(patch-b[338:416,side])[keep].mean())
                # Across the short hairs in the pale dip between the nostrils.
                contrast.append([np.abs(im[270:300,379:485]-im[270:300,377:483]).mean()
                                 for im in (a,b)])
        old,new=np.mean(contrast,axis=0)
        step=np.max(np.abs(np.diff(steps)))
        print(clip,'frontal views',len(leather),'contrast',old,new,
              'peak leather MAE',max(leather),'nostrils',max(pits),'peak mean step',step)
        assert len(leather)>=5 and new>old and max(leather+pits)<3 and step<1
    assert not proc.stdout.read(1) and proc.wait()==0
