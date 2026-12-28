"""Track foreground detail during a still pose with a moving camera."""
from pathlib import Path
import numpy as np,sys,subprocess

def sample(f,x,y):
    i,j=x.astype(int),y.astype(int)
    dx,dy=x-i,y-j
    return (f[j,i]*(1-dx)+f[j,i+1]*dx)*(1-dy)+(f[j+1,i]*(1-dx)+f[j+1,i+1]*dx)*dy

def report(frames):
    y,x=np.mgrid[780:855:2,140:1300:3]
    z=.088/np.hypot(1,.088)
    depth=((y+.5-450)/1440-.18/np.hypot(1,.088))/z
    u=(x+.5-720)/1440
    def score(k):
        c,s=np.cos(-k*.15),np.sin(-k*.15)
        def project(x):
            lat=(x+.5-720)/1440
            return 719.5+1440*(lat*c+depth*s),y+1440*z*(depth*(c-1)-lat*s)
        pairs=[project(x+i) for i in [-20,0,20]]
        valid=np.logical_and.reduce([(a>6)&(a<1433)&(b>777)&(b<892) for a,b in pairs])
        assert valid.sum()>300
        values=[]
        for j in range(21-k):
            left,mid,right=[sample(frames[j+k],a[valid],b[valid]) for a,b in pairs]
            ref=frames[j,y,x].astype(float)-.5*(frames[j,y,x-20].astype(float)+frames[j,y,x+20])
            values.append(np.corrcoef(ref[valid],mid-.5*(left+right))[0,1])
        return np.round(np.percentile(values,[0,50]),3)
    print('min/median',score(1),score(3))
for folder in sys.argv[1:]:
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(Path(folder)/'%04d.jpg'),'-frames:v','63','-pix_fmt','gray','-f','rawvideo','-'])
    for name,f in zip(['elephant','tiger','wild-dog'],np.frombuffer(data,'u1').reshape(3,21,900,1440)):
        print(folder,name,end=' ')
        report(f)
