"""Generate a periodic 2.56 m ochre soil tile at 1.25 mm per texel."""
import numpy as np
from pathlib import Path
import subprocess
rng=np.random.default_rng(608219)
n=2048
def noise(m):
    tile=rng.standard_normal((m,m)).astype('f4')
    x=np.arange(n)*m/n
    i=x.astype(int)
    j=(i+1)%m
    f=(x-i)**2*(3-2*(x-i))
    rows=tile[:,i]*(1-f)+tile[:,j]*f
    return (rows[i,:]*(1-f[:,None])+rows[j,:]*f[:,None]).astype('f4')
broad=noise(6)
soil=noise(18)
patch=noise(45)
height=.9*noise(64)+.56*noise(155)+.29*noise(430)+.135*noise(966)+.048*noise(n)
tint=.042*broad+.060*soil+.046*patch+.037*noise(110)+.031*noise(480)+.037*noise(n)
rock=np.zeros_like(height)
# Fine gravel and occasional flattened stones with a shallow hollow at the base.
for count,lo,hi in [(13500,.8,2.8),(2400,2.6,6.8),(230,6.3,15.)]:
    for _ in range(count):
        x,y=rng.integers(n,size=2)
        if patch[y,x]+soil[y,x]<rng.uniform(-3.,-.2):continue
        r=rng.uniform(lo,hi)
        d=int(np.ceil(1.48*r))
        b,a=np.mgrid[-d:d+1,-d:d+1]
        X,Y=(a+x)%n,(b+y)%n
        theta=rng.uniform(-np.pi,np.pi)
        c,s=np.cos(theta),np.sin(theta)
        u=(a*c+b*s)/r
        v=(b*c-a*s)/(r*rng.uniform(.46,.99))
        q=(u*u+v*v)*(1+.13*np.sin(5*np.arctan2(v,u)+theta))
        mask=np.clip((1-q)*1.7,0,1)
        peak=r*rng.uniform(.17,.54)*np.sqrt(np.maximum(0.,1.-q))
        rock[Y,X]=np.maximum(rock[Y,X],peak)
        tint[Y,X]+=mask*rng.uniform(-.30,.26)-.12*np.exp(-((q-1.)/.40)**2)
height+=rock
# Light comes from the far side of the path. Compute slopes and short shadows.
dy,dx=np.gradient(height)
tint+=np.clip(.41*(dx-dy),-.29,.29)
shade=np.zeros_like(rock)
for k in range(1,11):
    shade=np.maximum(shade,np.roll(rock,(k,-k),(0,1))-rock-.67*k)
tint-=.34*np.clip(shade,0,1)
base=np.array([180.,114.,67.])
rgb=base+(tint-tint.mean())[...,None]*np.array([155.,113.,81.])
rgb+=rock[...,None].clip(0,1)*np.array([-6.,2.,9.])
# Small broken pieces of dry grass lie at different angles in the dust.
for _ in range(560):
    x,y=rng.integers(n,size=2)
    direction=rng.uniform(-np.pi,np.pi)
    length=rng.uniform(6.,59.)
    t=np.arange(0,length,.48)
    side=rng.uniform(-.085,.085)*t*(1-t/length)
    u=x+t*np.cos(direction)-side*np.sin(direction)
    v=y+t*np.sin(direction)+side*np.cos(direction)
    color=np.array([212.,164.,94.])+rng.uniform(-48.,33.)
    for ox,oy,value in [(-1,1,np.array([90.,51.,30.])),(0,0,color)]:
        i=np.rint(v+oy).astype(int)%n
        j=np.rint(u+ox).astype(int)%n
        rgb[i,j]=.41*rgb[i,j]+.59*value
out=Path(__file__).resolve().parents[1]/'natural/savanna.png'
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{n}x{n}','-i','-','-frames:v','1',str(out)],input=np.clip(rgb,0,255).astype('u1').tobytes(),check=True)
