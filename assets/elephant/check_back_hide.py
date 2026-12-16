"""Measure directional stretching and check skin samples in the two source patches."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from crown_uv import read

root = Path(__file__).resolve().parent
for level in range(3):
    points, uv, faces = read((root/f'elephant-lod{level}.glb').read_bytes())
    tri = points[faces]
    # Sample the triangle interiors as well as the vertices.
    weights = np.array([(i,j,12-i-j) for i in range(13) for j in range(13-i)])/12
    tri = tri[(tri[:,:,1].max(1)>2.28)&(tri[:,:,0].min(1)<1.03)]
    x,y,z = np.einsum('ij,kjl->ikl',weights,tri).reshape(-1,3).T
    selected = (x<1.03)&(y>2.28)&(abs(z)<.52)
    x,y,z = x[selected],y[selected],z[selected]
    t = np.clip((x+1.84)/.81,0,1)
    s = x+(1-t*t*(3-2*t))*.79*(y-3.05)
    a = s+.042*np.sin(6*z+1.5*s)
    b = z+.045*np.sin(4*s+2*z)
    u = 602+68*b+4*np.sin(5*a)
    v = 656-42*a
    # Stay above the notch in the lower edge of the second skin patch.
    print(level,len(x),'samples, secondary patch bounds',np.round([u.min(),u.max(),v.min(),v.max()],2))
    assert u.min()>555 and u.max()<650 and v.min()>605 and v.max()<773

for film in sys.argv[1:] or [root/'back-hide.mp4']:
    cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-vf','crop=2280:240:0:256',
           '-f','rawvideo','-pix_fmt','gray','-']
    frames = np.frombuffer(subprocess.check_output(cmd),'u1').reshape(144,240,2,1140)
    for label,clip in [('Walk',frames[:48]),('EarFan',frames[48:])]:
        patch = clip[:,:,:,450:690].astype(float)
        dx = patch[:,2:-2,:,4:] - patch[:,2:-2,:,:-4]
        dy = patch[:,4:,:,2:-2] - patch[:,:-4,:,2:-2]
        def avg(x):
            return x.mean(axis=(1,3))
        # Orientation-independent anisotropy of the gradient tensor.
        a,b,c = avg(dx*dx),avg(dy*dy),avg(dx*dy)
        stretch = np.hypot(a-b,2*c)/(a+b)
        print(label,'mean anisotropy',stretch.mean(0).round(3),
              'mean gray',avg(patch).mean(0).round(2))
