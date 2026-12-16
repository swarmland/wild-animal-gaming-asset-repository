"""Verify the coat selection and compare synchronized Godot forehead orbits."""
from pathlib import Path
from hock_flex import Leg
import numpy as np
import subprocess
import sys

for level in range(3):
    mesh = Leg(Path(__file__).with_name(f'tiger-lod{level}.glb').read_bytes())
    u,v = mesh.uv.T*2048
    x,y,z = mesh.v.T
    cap = (y>1.10)&(x>.82)&(v>1736)&(v<2001)&(abs(u-768)<306)
    assert cap.sum()==[774,324,52][level]
    selected = mesh.faces[cap[mesh.faces].any(1)]
    assert (mesh.j[selected,0]==mesh.names.index("head")).all()
    assert (mesh.w[cap,0]==1.).all()
    assert not any(shape[cap].any() for shape in mesh.shapes)
    assert np.ptp(u[selected],axis=1).max()<47
    assert np.sum(cap&(z>0))==np.sum(cap&(z<0))

def texture(frame,mask):
    return (abs(frame-np.roll(frame,2,axis=1))+abs(frame-np.roll(frame,2,axis=0)))[mask].mean()*.5

for film in sys.argv[1:] or [Path(__file__).with_name("forehead.mp4")]:
    cmd = ["ffmpeg","-v","error","-xerror","-i",str(film),"-vf","scale=1600:560",
           "-pix_fmt","gray","-f","rawvideo","-"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for name,length in [('Stalk',54),('LookAround',96)]:
            metrics=[]
            for _ in range(length):
                pixels=np.frombuffer(proc.stdout.read(1600*560),np.uint8).reshape(560,1600)
                off,on=np.split(pixels.astype(np.float32),2,axis=1)
                delta=on-off
                before,after=off[155:290,135:665],on[155:290,135:665]
                pale=before>145
                metrics.append([texture(before,pale),texture(after,pale),delta.mean(),abs(delta[460:]).mean()])
            old,new,change,control=np.array(metrics).T
            print(name,'pale region contrast',old.mean(),new.mean(),'peak step',
                  abs(np.diff(change)).max(),'lower control MAE',control.mean())
            assert new.mean()>old.mean() and abs(np.diff(change)).max()<1.
            assert control.mean()<2.
        assert not proc.stdout.read(1) and proc.wait()==0
