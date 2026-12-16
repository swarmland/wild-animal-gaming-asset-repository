"""Check the bridge coat in matched Godot frames and on the three UV layouts."""
from pathlib import Path
import subprocess
import numpy as np
from hock_flex import Leg

root = Path(__file__).parent
for path in sorted(root.glob('tiger-lod?.glb')):
    mesh = Leg(path.read_bytes())
    u,v = (mesh.uv*2048).T
    x = abs(u-768.)
    socket = np.hypot((x-92.)/44., (v-1687.-.31*(x-92.))/52.)
    mask = (x<147.) & (socket>.93) & (v>1434.) & (v<1952.)
    p = mesh.v[mask]
    print(path.stem,len(p),'vertices, bounds',p.min(0),p.max(0))
    assert (p[:,0]>.75).all() and (p[:,1]>.98).all()
    assert not any(delta[mask].any() for delta in mesh.shapes)

cmd = ['ffmpeg','-v','error','-xerror','-i',str(root/'bridge.mp4'),
       '-pix_fmt','gray','-f','rawvideo','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for clip, count in [('Stalk',54),('LookAround',96)]:
        delta = []
        for _ in range(count):
            frame = np.frombuffer(proc.stdout.read(1920*600),'u1').reshape(600,1920)
            a,b = np.split(frame,2,axis=1)
            change = b.astype(float)-a
            delta.append([change.mean(), np.abs(change[190:410,380:580]).mean()])
        mean, center = np.array(delta).T
        peak = abs(np.diff(mean)).max()
        print(clip,'average center difference',center.mean(),'max step',peak)
        assert peak<1 and center.mean()>2.
    assert not proc.stdout.read(1) and proc.wait()==0
