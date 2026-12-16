"""Compare outer brow edges and the eye center in synchronized Godot crops."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np

paths=sorted(Path(__file__).parent.glob('wild-dog-lod?.glb'))
assert len(paths)==3
for path in paths:
    data=path.read_bytes()
    end=20+int.from_bytes(data[12:16],'little')
    g=json.loads(data[20:end])
    def read(key,n):
        a=g['accessors'][g['meshes'][0]['primitives'][0]['attributes'][key]]
        return np.frombuffer(data,'<f4',a['count']*n,end+8+g['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1,n)
    uv=read('TEXCOORD_0',2)*2048
    u,w=uv.T
    v=read('POSITION',3)*1000
    x,y,z=v.T
    h=abs(z)-77.8
    t=y-837-.135*h
    dist=np.hypot(.87*h,t)
    fold=(u>24)&(u<196)&(np.min(abs(w[:,None]-[139,146.29,154.39]),1)<.0002)
    cheek=(w>1400)&(w<1800)&(abs(u-768)<255)
    active=(x>680)&(dist<39)&(dist>8)
    lod=int(path.stem[-1])
    assert (active&fold).sum()==[276,180,132][lod]
    assert (active&cheek).sum()==[262,92,18][lod]
    excluded=active&(w>1400)&~cheek
    assert excluded.sum()==[0,4,0][lod]
    print(path.stem,'fold',(active&fold).sum(),'cheek',(active&cheek).sum(),'excluded',excluded.sum())

film=sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('lid-join.mp4')
cmd=['ffmpeg','-v','error','-xerror','-i',str(film),'-pix_fmt','gray','-f','rawvideo','-']
y,x=np.ogrid[-160:160,-272:272]
center=x*x+y*y<32**2
brow=(y<-85)&(y>-138)&(abs(x)<175)
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for name,count in [('Trot',24),('Listen',96)]:
        stats=[]
        for i in range(count):
            data=proc.stdout.read(1088*320)
            a,b=np.split(np.frombuffer(data,np.uint8).reshape(320,1088).astype(float),2,axis=1)
            # Revisit the strongest 3 percent of vertical changes at the
            # same coordinates. This includes the outer fold and brow hairs.
            old,new=[abs(im-np.roll(im,1,axis=0))[brow] for im in (a,b)]
            edge=old>=np.percentile(old,97)
            stats.append([old[edge].mean(),new[edge].mean(),abs(b-a)[center].mean(),(b-a).mean()])
        old,new,core,mean=np.array(stats).T
        step=abs(np.diff(mean)).max()
        print(name,'original brow edges',old.mean(),new.mean(),'peak center MAE',core.max(),'peak mean step',step)
        assert new.mean()<old.mean() and core.max()<3
    assert not proc.stdout.read(1) and proc.wait()==0
