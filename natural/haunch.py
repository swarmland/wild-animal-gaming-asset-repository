"""Unroll the two thigh transitions between the flank and the lower leg."""
import numpy as np

def chart(m,faces,uv,copies,p):
    coords=[]
    anatomy=np.full((2,480,124,3),np.nan)
    borders=[]
    for side,(rows,angles,rim,body) in enumerate(m.hips):
        n=m.n
        grid=(np.arange(480)+.5)/480
        end=angles/(2*np.pi)
        end[0]=0.
        # Match the exact texels on the original torso and hock edges.
        def sample(indices,knots):
            return np.stack([np.interp(grid,knots,col,period=1.) for col in m.uv[indices].T],1)*2048
        lower=sample(rows[0],np.arange(n)/n)
        upper=sample(body,end)
        coords.append(np.column_stack([lower,upper]))
        lookup={}
        for i,row in enumerate(rows+[rim]):
            for j,idx in enumerate(row):
                lookup[idx]=(i/len(rows),end[j] if i==len(rows) else j/n)
        sel=np.flatnonzero(np.isin(faces,list(lookup)).all(1))
        assert len(sel)==(2*len(rows)-1)*n+len(rim)
        cache={}
        for fi in sel:
            ids=faces[fi]
            wrap=np.ptp([lookup[k][1] for k in ids])>.5
            for j,idx in enumerate(ids.copy()):
                t,a=lookup[idx]
                if wrap and a<.5:
                    assert a==0.
                    a=1.
                    if idx not in cache:
                        cache[idx]=len(uv)
                        copies.append(idx)
                        uv.append(None)
                        m.j.append(m.j[idx])
                        m.w.append(m.w[idx])
                    idx=cache[idx]
                    ids[j]=idx
                uv[idx]=((728+144*side+124*t)/2048,(520+480*a)/2048)
        ix,local=np.unique(faces[sel],return_inverse=True)
        positions=np.vstack([p,p[copies]])
        st=relax(positions[ix],local.reshape(-1,3),np.asarray(uv)[ix]*2048)
        # Rasterize bind coordinates in the relaxed chart. Texture pixels
        # now follow the joint surface even where the grid bends sharply.
        for tri in local.reshape(-1,3):
            xy=st[tri]-[728+144*side+.5,520.5]
            lo=np.maximum(np.floor(xy.min(0)).astype(int),0)
            hi=np.minimum(np.ceil(xy.max(0)).astype(int)+1,[124,480])
            y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            bc=(np.column_stack([x.ravel(),y.ravel()])-xy[0])@np.linalg.inv(xy[1:]-xy[0])
            bc=np.column_stack([1-bc.sum(1),bc])
            keep=(bc>=-1.e-7).all(1)
            anatomy[side,y.ravel()[keep],x.ravel()[keep]]=bc[keep]@positions[ix[tri]]
        for idx,point in zip(ix,st):
            uv[idx]=point/2048
        for i,src in enumerate(body):
            borders.append([852+144*side,520+480*end[i],*(m.uv[src]*2048)])
        for i in range(n):
            # The preceding island starts at the back, half a turn away.
            borders.append([728+144*side,520+480*i/n,50+350*side+300*((i/n+.5)%1),560])
    assert np.isfinite(anatomy).all()
    anatomy.astype('<f4').tofile('/private/tmp/tiger-hip-position.bin')
    np.asarray(borders,dtype='<f4').tofile('/private/tmp/thigh-edges.bin')
    np.array(coords,dtype='<f4').tofile('/private/tmp/tiger-hips.bin')


def relax(points,faces,uv):
    # Penalize the ratio of the two principal texture scales and keep
    # the end rings pinned to the neighboring coat islands.
    pos=points[faces]
    a,b=(pos[:,1:]-pos[:,:1]).transpose(1,0,2)
    d=np.linalg.norm(a,axis=1)
    edge=np.stack([d,np.zeros_like(d),(a*b).sum(1)/d,
                   np.linalg.norm(np.cross(a,b),axis=1)/d],axis=1).reshape(-1,2,2)
    deriv=np.linalg.inv(edge)@np.array([[-1.,1.,0.],[-1.,0.,1.]])
    sign=np.sign(np.linalg.det(deriv@uv[faces]))
    locked=np.any((uv<=uv.min(0)+.001)|(uv>=uv.max(0)-.001),axis=1)
    def energy(q):
        j=deriv@q[faces]
        det=np.linalg.det(j)*sign
        if np.min(det)<=0:return np.inf,None
        ratio=(j*j).sum((1,2))/det
        cofactor=j[:,::-1,::-1]*[[1.,-1.],[-1.,1.]]
        gradient=(2*j-(sign*ratio)[:,None,None]*cofactor)*(2*ratio/det)[:,None,None]
        g=np.zeros_like(q)
        np.add.at(g,faces,deriv.transpose(0,2,1)@gradient)
        g[locked]=0.
        return (ratio**2).sum(),g
    q=uv.copy()
    e,g=energy(q)
    step=1.
    for _ in range(250):
        candidate=q-step*g
        new,grad=energy(candidate)
        if new<e:
            q,e,g=candidate,new,grad
            step*=1.18
        else:step*=.5
    return q

