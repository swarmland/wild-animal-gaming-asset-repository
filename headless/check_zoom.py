"""Measure the vertical source-map slope through each camera movement."""
import numpy as np

def smooth(a,b,t):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)

p=np.linspace(0.,1.,901)
for name,width,close,target in [('elephant',8.56,4.38,2.46),('tiger',3.76,1.40,1.045),('wild-dog',2.89,1.14,.799)]:
    f=np.linspace(0.,1.,201)[:,None]
    rise=(target/width-.18)*1.6*f
    scale=1.+f*(close/width-1.)
    ground=(p-.5)*scale+.5-rise
    far=(p-.5)*(.95-.39*f)+.5
    for start,k in [(.49,.48),(.25,1.)]:
        t=smooth(start,.625,ground)
        y=(far-k*rise)*(1.-t)+ground*t
        slope=(np.diff(y,axis=1)*900)[ground[:,1:]<.687]
        print(name,start,'min vertical slope',slope.min(),'reversed rows',(slope<0).sum())
        if k==1.:
            assert slope.min()>.20 and y.min()>0.
