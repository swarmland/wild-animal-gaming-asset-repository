"""Reproject foreground soil in the six-second field orbit, not the studio turntable."""
from pathlib import Path
import subprocess
import numpy as np


def sample(frame,x,y):
    i,j=x.astype(int),y.astype(int)
    dx,dy=x-i,y-j
    return (frame[j,i]*(1-dx)+frame[j,i+1]*dx)*(1-dy)+(frame[j+1,i]*(1-dx)+frame[j+1,i+1]*dx)*dy


def compare(frames,speed,width):
    y,x=np.mgrid[780:855:3,140:1300:4]
    z=.088/np.hypot(1,.088)
    depth=((y+.5-450)/1440-.18/np.hypot(1,.088))/z
    scores=[]
    for start in [0,90]:
        values=[]
        for i in range(start,start+85,2):
            a,b=1.49*np.sin(np.array([i,i+5])*np.pi/90)
            c,s=np.cos(a-b),np.sin(a-b)
            travel=speed*5/(30*width) if start==0 else 0.
            def project(x):
                lat=(x+.5-720)/1440
                u=lat*c+depth*s-travel*np.cos(b)
                v=depth*c-lat*s-travel*np.sin(b)
                return 719.5+1440*u,y+1440*z*(v-depth)
            pairs=[project(x+k) for k in [-20,0,20]]
            valid=np.logical_and.reduce([(px>6)&(px<1433)&(py>777)&(py<892) for px,py in pairs])
            assert valid.sum()>300
            left,mid,right=[sample(frames[i+5],px[valid],py[valid]) for px,py in pairs]
            ref=frames[i,y,x].astype(float)-.5*(frames[i,y,x-20].astype(float)+frames[i,y,x+20])
            values.append(np.corrcoef(ref[valid],mid-.5*(left+right))[0,1])
        assert np.isfinite(values).all()
        assert min(values)>.75, 'Ground detail lost during turn'
        scores.append(np.round(np.percentile(values,[0,50]),3))
    print('minimum and median correlation, travel and rest',*scores)


if __name__=='__main__':
    folder=Path(__file__).parent
    species=folder.name
    speed,width={'elephant':(1.125,8.56),'tiger':(.96/1.8,3.76),'wild-dog':(1.625,2.89)}[species]
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(folder/'orbit.mp4'),'-pix_fmt','gray','-f','rawvideo','-'])
    compare(np.frombuffer(raw,'u1').reshape(180,900,1440),speed,width)
