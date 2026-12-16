"""Fit the two middle rings of each coarse digit to LOD0 in bind space."""
import numpy as np

def components(m, claw=False):
    u,v=(m.uv*2048).T
    y=m.v[:,1]
    mask=((u>1010)&(u<1110)&(v>330)&(v<440)&(y<.06))|((u<448)&(v>734)&(v<960)&(y<.005))
    if claw:
        mask=(u>1135)&(u<1210)&(v>330)&(v<410)&(y<.06)
    f=m.faces[mask[m.faces].all(1)]
    keys=np.unique(m.v,axis=0,return_inverse=True)[1].flatten()[f]
    groups=[]
    while len(f):
        inside=np.zeros(len(f),bool)
        inside[0]=True
        while True:
            more=np.isin(keys,keys[inside]).any(1)
            if np.array_equal(more,inside): break
            inside=more
        groups.append(f[inside])
        f,keys=f[~inside],keys[~inside]
    return sorted(groups,key=lambda t:(m.j[t[0,0],0],m.v[t,2].mean()))

def directions(n):
    k=np.arange(n)+.5
    y=2*k/n-1
    r=np.sqrt(1-y*y)
    return np.array([r*np.cos(k*2.39996323), y, r*np.sin(k*2.39996323)])


def fit(mesh, reference):
    dirs=directions(1500)
    shells,targets=components(mesh),components(reference)
    assert len(shells)==len(targets)==16
    for shell, target in zip(shells,targets):
        ids=np.unique(shell)
        points,inv=np.unique(mesh.v[ids],axis=0,return_inverse=True)
        inv=inv.flatten()
        start=points.astype(float)*1000
        current=start.copy()
        levels=np.unique(start[:,1])
        free=np.isin(start[:,1],levels[1:3])
        assert free.sum()==10
        goal=(reference.v[np.unique(target)].astype(float)*1000@dirs).max(0)
        # Each extremal vertex fits its winning directions with a penalty
        # for leaving its original position. Limit motion to 2 mm per axis.
        for _ in range(32):
            projected=current@dirs
            error=goal-projected.max(0)
            winners=projected.argmax(0)
            for i in np.flatnonzero(free):
                mask=winners==i
                a=dirs[:,mask]
                d=current[i]-start[i]
                step=np.linalg.solve(a@a.T+3*np.eye(3),a@error[mask]-3*d)
                current[i]=start[i]+np.clip(d+.56*step,-2.,2.)
        mesh.v[ids]=(start+np.round(current-start,3))[inv]/1000
        # Transport each smooth normal through a local affine fit.
        for i in range(len(start)):
            near=np.linalg.norm(start-start[i],axis=1)<27
            a=start[near]-start[i]
            b=current[near]-current[i]
            transform=np.linalg.solve(a.T@a+160*np.eye(3),a.T@b+160*np.eye(3))
            selected=ids[inv==i]
            normal=np.linalg.solve(transform,mesh.n[selected].T).T
            normal/=np.linalg.norm(normal,axis=1)[:,None]
            mesh.n[selected]=np.round(normal,6)
    return mesh.data
