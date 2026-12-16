"""Measure stripe direction changes in synchronized Godot upper hip crops."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def box(a,r,axis):
    pad=((r+1,r),(0,0)) if axis==0 else ((0,0),(r+1,r))
    c=np.cumsum(np.pad(a,pad,mode='edge'),axis=axis)
    return (c[2*r+1:]-c[:-2*r-1])/(2*r+1) if axis==0 else (c[:,2*r+1:]-c[:,:-2*r-1])/(2*r+1)


def measure(frame):
    # Average out individual strands, then estimate local edge directions
    # from the image structure tensor. Weight by horizontal contrast.
    y,x=np.gradient(box(box(frame,3,0),3,1))
    def smooth(v):
        return box(box(v,7,1),7,0)
    theta=.5*np.arctan2(smooth(2*x*y),smooth(x*x-y*y))
    delta=np.abs(np.sin(theta[18:]-theta[:-18]))
    weight=smooth(x*x)[9:-9]
    return np.sum(delta*weight)/weight.sum(),np.sqrt(weight.mean())


film=sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('hip-wrap.mp4')
cmd=['ffmpeg','-v','error','-xerror','-i',str(film),'-filter_complex',
     'split[a][b];[a]crop=560:320:200:104,scale=280:160[x];[b]crop=560:320:1160:104,scale=280:160[y];[x][y]hstack',
     '-pix_fmt','gray','-f','rawvideo','-']
data=np.frombuffer(subprocess.check_output(cmd),'u1').reshape(150,160,560)
for label,frames in [('Stalk',data[:54]),('LookAround',data[54:])]:
    before,after=[np.mean([measure(im) for im in half],axis=0)
                  for half in np.split(frames,2,axis=2)]
    print(label,'direction variation and RMS horizontal gradient',before,after)
    assert after[0]<before[0] and after[1]>.85*before[1]
