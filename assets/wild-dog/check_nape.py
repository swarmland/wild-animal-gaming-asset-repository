"""Verify crown coverage and exclude ear triangles at each detail level."""
from pathlib import Path
import subprocess
import sys

import numpy as np
from check_hock import Leg, root

for level in range(3):
    mesh=Leg((root/f'wild-dog-lod{level}.glb').read_bytes())
    x,y,z=mesh.v.T
    u,v=mesh.uv.T*2048
    col=abs(u[:,None]-768)*np.array([104,64],dtype='f4')/1482
    skin=(u>=1542)|(abs(col-np.round(col)).min(1)<.00005)
    neck=skin&(x>.42)&(x<.667)&(y>.743)&(abs(z)<.113)
    crown=(x>.51)&(x<.69)&(y>.920)&(abs(z)<.091)
    selected=(v>1100)&(neck|crown)
    top=(y>.95)&(x>.6)&(x<.66)&(abs(z)<.042)&(v>2000)
    assert top.sum()==[411,251,123][level] and selected[top].all()
    # A duplicated vertex on the center seam must have coverage on both charts.
    _, group=np.unique(mesh.v,axis=0,return_inverse=True)
    group=group.ravel()
    assert not np.intersect1d(group[selected],group[~selected]).size
    assert np.all(mesh.j[top,0]==8) and np.all(mesh.w[top,0]==1)
    tri=mesh.faces[selected[mesh.faces].any(1)]
    joints=mesh.j[tri][mesh.w[tri]>0]
    assert not np.isin(joints,[9,10]).any()
    assert (v[tri]>1000).all()
    assert set(mesh.j[selected][mesh.w[selected]>0])=={1,8}
    assert not any(delta[selected].any() for delta in mesh.morph)
    print(level,selected.sum(),'vertices including',top.sum(),'cap vertices,',len(tri),'triangles')

# Compare the center of the nape across the two synchronized views.
# Track fine detail separately from brightness to catch a flat color patch.
for film in sys.argv[1:] or [root/'nape.mp4']:
    cmd=['ffmpeg','-v','error','-xerror','-i',str(film),'-vf',
         'crop=1880:168:0:292','-f','rawvideo','-pix_fmt','gray','-']
    data=np.frombuffer(subprocess.check_output(cmd),'u1').reshape(120,168,2,940)
    for name,frames in [('Trot',data[:24]),('Listen',data[24:])]:
        patch=frames[:,:,:,368:572].astype(float)
        detail=np.abs(patch[:,:,:,3:]-patch[:,:,:,:-3]).mean((0,1,3))
        brightness=patch.mean((0,1,3))
        print(Path(film).name,name,'horizontal contrast',detail.round(2),
              'mean gray',brightness.round(2))
        assert detail[1]>detail[0]
