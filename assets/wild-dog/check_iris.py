"""Compare iris texture and lid closure in the paired head-tracking movie."""
from pathlib import Path
import sys
import subprocess
import numpy as np

film = sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('iris.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(film),'-pix_fmt','rgb24','-f','rawvideo','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    stats=[]
    for i in range(120):
        data=proc.stdout.read(2*544*320*3)
        a,b=np.split(np.frombuffer(data,np.uint8).reshape(320,1088,3).astype(float),2,axis=1)
        # Identify saturated amber pixels in the earlier render, then
        # compare the same area under the revised shader. Exclude lashes.
        r,g,blue=a.transpose(2,0,1)
        y,x=np.ogrid[-160:160,-272:272]
        iris=(r>90)&(r>1.45*g)&(g>1.75*blue)&(abs(x)<145)&(abs(y)<91)
        left,right=[im@np.array([.2126,.7152,.0722]) for im in (a,b)]
        diff=right-left
        levels=[abs(im-np.roll(im,3,axis=1))[iris].mean() if iris.sum()>500 else np.nan
                for im in [left,right]]
        stats.append([*levels,diff.mean(),(abs(diff)>12).sum(),abs(diff).mean()])
    assert not proc.stdout.read(1) and proc.wait()==0
for name,rows in [('Trot',stats[:24]),('Listen',stats[24:])]:
    old,new,mean,active,change=np.array(rows).T
    print(name,'amber samples',np.isfinite(new).sum(),'median contrast',np.nanmedian(old),
          np.nanmedian(new),'median pixels changed',np.median(active),'mean step',abs(np.diff(mean)).max())
    assert np.isfinite(new).sum()>len(rows)*.65 and np.median(active)>500
    assert abs(np.diff(mean)).max()<1
print('closed frames',np.array(stats[101:103])[:,3:])
assert max(row[4] for row in stats[101:103])<1.5
