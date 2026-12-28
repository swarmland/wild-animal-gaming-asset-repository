"""Relax wild dog thigh texture scale inside the original UV boundary."""
from pathlib import Path
import json, subprocess
import numpy as np

def balance(v,faces,uv,tail):
    x,y,z=v.T
    u,w=uv.T*2048
    keep=(x<-.18)&(y>.31)&(y<.77)&(u>430)&(u<825)&(w<322)&~tail
    sel=keep[faces].all(1)
    tri=faces[sel]
    ids,inv=np.unique(tri,return_inverse=True)
    t=inv.reshape(-1,3)
    _,index,count=np.unique(v,axis=0,return_counts=True,return_inverse=True)
    fixed=(count[index.ravel()[ids]]>1)|np.isin(ids,faces[~sel])
    src=uv[ids].astype(float)*2048
    ab,ac=(v[tri][:,1:]-v[tri][:,:1]).astype(float).transpose(1,0,2)
    d=np.linalg.norm(ab,axis=1)
    area=np.linalg.norm(np.cross(ab,ac),axis=1)
    basis=np.stack([d,np.zeros_like(d),(ab*ac).sum(1)/d,area/d],axis=1).reshape(-1,2,2)
    inv=np.linalg.inv(basis)/360.
    base=np.linalg.det(src[t][:,1:]-src[t][:,:1])
    weight=np.clip(np.sqrt(area/.001),.28,2.)
    def energy(q):
        st=q[t]
        m=inv@(st[:,1:]-st[:,:1])
        det=np.linalg.det(m)
        if (det*base<=0).any():return np.inf,None
        norm=(m*m).sum((1,2))
        # Combined forward and inverse stretch with a weak registration term.
        k=.012
        loss=weight@(norm*(1+det**-2))+k*np.sum((q-src)**2)
        co=m[:,::-1,::-1]*[[1,-1],[-1,1]]
        jac=2*weight[:,None,None]*(m*(1+det**-2)[:,None,None]-co*(norm/det**3)[:,None,None])
        e=inv.transpose(0,2,1)@jac
        grad=2*k*(q-src)
        np.add.at(grad,t,np.concatenate([-e.sum(1,keepdims=True),e],axis=1))
        grad[fixed]=0
        return loss,grad
    q=src.copy()
    val,g=energy(q)
    init=val
    history=[]
    dot=lambda a,b:np.sum(a*b)
    for i in range(600):
        h=g.copy()
        alphas=[]
        for dx,dg,rho in reversed(history):
            alpha=rho*dot(dx,h)
            alphas.append(alpha)
            h-=alpha*dg
        if history:h*=dot(dx,dg)/dot(dg,dg)
        for (dx,dg,rho),a in zip(history,reversed(alphas)):
            h+=dx*(a-rho*dot(dg,h))
        step=1.
        while step>1e-12:
            dest=q-step*h
            new,ng=energy(dest)
            if new<val-1e-4*step*dot(h,g):break
            step*=.5
        if step<=1e-12 or val-new<1e-8:break
        dx,dg=dest-q,ng-g
        if dot(dx,dg)>1e-12:history=(history+[(dx,dg,1/dot(dx,dg))])[-12:]
        q,val,g=dest,new,ng
    change=np.linalg.norm(q-src,axis=1)
    print('energy',round(init),round(val),'free',sum(~fixed),'max shift',change.max(),'median shift',np.median(change[~fixed]))
    uv[ids]=q/2048

for level in range(3):
    path=Path('assets/wild-dog')/f'wild-dog-lod{level}.glb'
    data=bytearray(subprocess.check_output(['git','-C','wild-dog-review','show','f8080fa:'+str(path)]))
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    prim=doc['meshes'][0]['primitives'][0]
    def read(key,k,dtype='<f4'):
        a=doc['accessors'][key]
        b=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(data,dtype,k*a['count'],end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    v=read(prim['attributes']['POSITION'],3)
    uv=read(prim['attributes']['TEXCOORD_0'],2)
    f=read(prim['indices'],1,'<u2').reshape(-1,3)
    joints=read(prim['attributes']['JOINTS_0'],4,'u1')
    weights=read(prim['attributes']['WEIGHTS_0'],4)
    balance(v,f,uv,((joints>=17)&(weights>0)).any(1))
    (Path('natural')/path).write_bytes(data)
