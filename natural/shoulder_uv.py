"""Relax directional coat stretch on the tiger and wild dog forelegs."""
import numpy as np


def remap(vertices, faces, uv, dog=False):
    colors = uv.astype(float)*2048
    v = vertices.astype(float)
    x,y,_ = v.T
    u,w = colors.T
    # Restrict to the leg island on the original profile sheet. Shared rim
    # positions have distinct UVs on the torso and need to stay registered.
    keep = (x>.1)&(x<.75)&(y>.22)&(y<1.14)&(u>845)&(u<1250)&(w<390)
    if dog:
        keep=(x>.145)&(x<.515)&(y>.275)&(y<.755)&(u<1350)&(w<480)
    tri = faces[keep[faces].all(1)]
    ix, local = np.unique(tri, return_inverse=True)
    local=local.reshape(-1,3)
    boundary=np.unique(faces[~keep[faces].all(1)])
    paired=np.unique(v,axis=0,return_inverse=True,return_counts=True)
    shared=paired[2][paired[1].flatten()[ix]]>1
    hold=shared | np.isin(ix,boundary)
    # Solve for per-triangle tangent coordinates, then iterate between
    # bounded singular values and shared vertex estimates.
    xyz=v[tri]
    ab,ac=(xyz[:,1:]-xyz[:,:1]).transpose(1,0,2)
    d=np.linalg.norm(ab,axis=1)
    tangent=np.stack([d,np.zeros_like(d),(ac*ab).sum(1)/d,
                      np.linalg.norm(np.cross(ab,ac),axis=1)/d],axis=1).reshape(-1,2,2)
    plane=np.concatenate([np.zeros((len(tri),1,2)),tangent],axis=1)
    plane-=plane.mean(1,keepdims=True)
    inv=np.linalg.inv(tangent)
    source=colors[ix]
    current=source.copy()
    weights=np.sqrt(np.linalg.det(tangent))[:,None,None]
    count=np.bincount(local.ravel(), weights=np.repeat(weights.ravel(),3))[:,None]
    original=np.linalg.det(source[local][:,1:]-source[local][:,:1])
    winding=np.sign(original)
    floor=np.abs(original)*.18
    if dog:
        # Minimum signed area scales with the local physical area. Avoid
        # collapsing already pinched triangles on the inner shoulder.
        floor=np.maximum(np.abs(original)*.5,np.linalg.det(tangent)*95**2)
    def protect():
        # Project any triangle approaching a fold onto a small positive
        # signed area, with the original seam vertices held fixed.
        for _ in range(6 if dog else 32):
            coords=current[local]
            area=np.linalg.det(coords[:,1:]-coords[:,:1])*winding
            bad=np.flatnonzero(area<floor)
            if not len(bad):break
            for j in bad:
                ids=local[j]
                poly=current[ids]
                edge=np.roll(poly,-1,axis=0)-np.roll(poly,1,axis=0)
                grad=edge[:,::-1]*[1.,-1.]*winding[j]
                grad[hold[ids]]=0.
                diff=floor[j]*1.03-np.linalg.det(poly[1:]-poly[:1])*winding[j]
                current[ids]+=grad*max(0.,diff)/max(1e-10,(grad*grad).sum())
    for step in range(90):
        q=current[local]
        grad=inv@(q[:,1:]-q[:,:1])
        left,s,right=np.linalg.svd(grad)
        limited=np.clip(s,(300. if dog else 210.),(470. if dog else 510.))
        desired=(left*limited[:,None,:])@right
        estimate=q.mean(1,keepdims=True)+plane@desired
        total=np.zeros_like(current)
        np.add.at(total,local,weights*estimate)
        current=.985*total/count+.015*source
        current[hold]=source[hold]
        protect()
    if dog:
        for _ in range(10):protect()
    if dog:
        # Minimize squared conformal distortion with a light anchor to
        # the original patches. Backtrack before any change of winding.
        def energy(q, gradient=False):
            t=q[local]
            mat=inv@(t[:,1:]-t[:,:1])
            signed=np.linalg.det(mat)
            if np.min(signed*winding)<=0:return np.inf
            ratio=(mat**2).sum((1,2))/abs(signed)
            if not gradient:return ratio@ratio+.09*((q-source)**2).sum()
            cofactor=mat[:,::-1,::-1]*np.array([[1.,-1.],[-1.,1.]])
            jac=2*mat/abs(signed)[:,None,None]-(ratio/signed)[:,None,None]*cofactor
            edges=inv.transpose(0,2,1)@(2*ratio[:,None,None]*jac)
            g=.18*(q-source)
            np.add.at(g,local,np.concatenate([-edges.sum(1,keepdims=True),edges],axis=1))
            g[hold]=0
            return g
        step=.25
        for _ in range(180):
            g=energy(current,True)
            direction=g/np.maximum(1.,np.linalg.norm(g,axis=1,keepdims=True))
            base=energy(current)
            while step>1.e-7 and energy(current-step*direction)>=base:step*=.5
            if step<=1.e-7:break
            current-=step*direction
            step=min(.4,step*1.35)

    rescaled=np.linalg.det(current[local][:,1:]-current[local][:,:1])*winding
    assert (rescaled>0).all()
    colors[ix]=current
    return colors/2048


