"""Check hind leg projection bounds and the directional contrast in matched Godot views."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from crown_uv import read, fade

root=Path(__file__).resolve().parent
for level in range(3):
    vertices,_,triangles=read((root/f'elephant-lod{level}.glb').read_bytes())
    tri=vertices[triangles]
    tri=tri[(tri[:,:,0].min(1)<-.7)&(tri[:,:,1].min(1)<1.316)]
    weights=np.array([(i,j,10-i-j) for i in range(11) for j in range(11-i)])/10
    X,h,Z=np.einsum('ij,kjl->ikl',weights,tri).reshape(-1,3).T
    use=(X<-.7)&(X>-1.78)&(h>.21)&(h<1.316)&(abs(Z)>.075)
    X,h,Z=X[use],h[use],Z[use]
    z=abs(Z)-.50
    x=X+1.30-.12*fade(.72,1.21,h)-.093*(1.-fade(.19,.62,h))
    face=fade(.23,.93,abs(x)/np.maximum(.06,np.hypot(x,z)))
    u=607+92*(x*(1-face)+z*face)+5*np.sin(11*h)
    v=768-112*h+7*np.sin(7*x+5*z)
    print(level,len(u),np.round([u.min(),u.max(),v.min(),v.max()],2))
    assert u.min()>555 and u.max()<650 and v.min()>605 and v.max()<773
for film in sys.argv[1:] or [root/'hind-hide.mp4']:
    cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-vf','crop=2280:240:0:280',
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
        old,new = stretch.mean(0)
        assert new<old*.65, "Hind leg streaks still dominate the center patch"
        assert abs(np.diff(avg(patch).mean(0))[0])<6, "Large brightness shift"
        assert b[:,1].mean()+a[:,1].mean()>10, "Texture detail missing"
