def unwrap(p,f,q):
    p=p.astype(float)
    a,b=(p[f][:,1:]-p[f][:,:1]).transpose(1,0,2)
    d=np.linalg.norm(a,axis=1)
    edge=np.stack([d,np.zeros_like(d),(a*b).sum(1)/d,np.linalg.norm(np.cross(a,b),axis=1)/d],axis=1).reshape(-1,2,2)
    deriv=np.linalg.inv(edge)@np.array([[-1.,1.,0.],[-1.,0.,1.]])
    sign=np.sign(np.linalg.det(deriv@q[f]))
    L=np.zeros((len(f),len(q)),complex)
    L[np.arange(len(f))[:,None],f]=(deriv[:,0]+1j*sign[:,None]*deriv[:,1])*np.sqrt(np.linalg.det(edge))[:,None]
    anchor=(p[:,0]+1j*p[:,1])*340
    anchor-=anchor.mean()
    anchor+=81+72j
    for weight in [.12,.2,.3,.45]:
        t=np.linalg.solve(L.conj().T@L+weight**2*np.eye(len(q)),anchor*weight**2)
        r=np.stack([t.real,t.imag],1)
        r-=r.min(0)
        r*=np.array([162.,144.])/r.max(0)
        if (np.linalg.det(deriv@r[f])*sign>0).all():return r
    raise ValueError("fold")
import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/tiger')/f'tiger-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','tiger-review','show','2546782:assets/tiger/'+path.name])
    end = 20 + int.from_bytes(data[12:16], 'little')
    gltf = json.loads(data[20:end])
    prim = gltf['meshes'][0]['primitives'][0]
    attrs = prim['attributes']

    def read(index, size):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        dtype = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[acc['componentType']]
        return np.frombuffer(data, dtype, acc['count']*size, offset).reshape(-1, size)

    v = read(attrs['POSITION'], 3)
    uv = read(attrs['TEXCOORD_0'], 2)
    faces = read(prim['indices'], 1).reshape(-1, 3)

    pix=uv*2048
    x,y,z=v.T
    u,w=pix.T
    sel=(u>850)&(u<1240)&(w<440)&(x>.1)&(x<.76)&(y>.25)
    ids=np.flatnonzero(sel&(z>0))
    copies=[]
    coords=list(uv)
    newfaces=faces.copy()
    scratch=Path('/private/tmp')
    payload=[]
    constraints=[]

    n=[32,22,14][lod]
    steps=[7,5,3][lod]
    for sign in [-1,1]:
        ii=np.flatnonzero(sel&(z*sign>0))
        a=max(np.split(ii,np.where(np.diff(ii)>1)[0]+1),key=len)
        nr=len(a)-n*steps
        rings=[a[sign*np.arange(n)%n],*a[n+nr:].reshape(-1,n),a[n:n+nr]]
        rows=[r[np.arange(len(r)//2,len(r)+1)%len(r)] for r in rings]
        grid=np.concatenate(rows)
        pick=np.isin(faces,grid).all(1)
        local=np.full(len(v),-1)
        local[grid]=np.arange(len(grid))
        f=local[faces[pick]]
        q=np.vstack([np.stack([np.linspace(0.,162.,len(row)),np.full(len(row),144.*j/steps)],1) for j,row in enumerate(rows)])

        q=unwrap(v[grid],f,q)+[1171 if sign<0 else 1352,527]
        assert np.all(np.linalg.det(q[f][:,1:]-q[f][:,:1])*(-sign)>0)
        orig=pix[grid].copy()
        target=orig.copy()
        for i in rows[-1][1:-1]:
            target[local[i]]=pix[((v==v[i]).all(1))&(u>1536)][0]
        sideverts=np.array([row[j] for row in rows for j in (0,-1)])
        new=grid.copy()
        for j,i in enumerate(grid):
            if i in sideverts:
                new[j]=len(coords)
                coords.append(None)
                copies.append(i)
            coords[new[j]]=q[j]/2048
        newfaces[pick]=new[f]
        # Per-pixel coordinates in the old material, extending the chart at its edges.
        xp,yp=q.min(0).astype(int)-7
        X=np.stack(np.meshgrid(np.arange(xp,xp+177)+.5,np.arange(yp,yp+159)+.5),-1).reshape(-1,2)
        best=np.full(len(X),np.inf)
        old=np.zeros_like(X)
        around=np.zeros_like(X)
        edges,counts=np.unique(np.sort(np.stack([f,np.roll(f,1,1)],-1).reshape(-1,2)),axis=0,return_counts=True)
        border=edges[counts==1]
        for a,b in border:
            delta=q[b]-q[a]
            t=np.clip(((X-q[a])*delta).sum(1)/(delta@delta),0,1)[:,None]
            dist=np.linalg.norm(X-q[a]-delta*t,axis=1)
            use=dist<best
            best[use]=dist[use]
            around[use]=target[a]+(target[b]-target[a])*t[use]
        inside=np.zeros(len(X),bool)
        old[:]=around
        for tri in f:
            pts=q[tri]
            k=np.flatnonzero(((X>=pts.min(0))&(X<=pts.max(0))).all(1))
            bc=(X[k]-pts[0])@np.linalg.inv(pts[1:]-pts[0])
            weights=np.c_[1-bc.sum(1),bc]
            ok=weights.min(1)>=-1e-8
            assert not inside[k[ok]].any()
            inside[k[ok]]=True
            old[k[ok]]=weights[ok]@orig[tri]
        best[~inside]=0
        payload.append(np.c_[X,old,around,best])
        ix=np.unique(border)
        constraints.append(np.c_[q[ix],target[ix]])
    np.vstack(payload).astype('<f4').tofile(scratch/'inner.bin')
    np.vstack(constraints).astype('<f4').tofile(scratch/'join.bin')
    views=gltf['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    color=gltf['images'][0]['bufferView']
    (scratch/'inner-base.png').write_bytes(chunks[color])
    subprocess.run(['/Applications/Godot-4.7.2.app/Contents/MacOS/Godot','--headless','--path','natural','--script','res://sources/inner.gd'],check=True)
    chunks[color]=(scratch/'inner-result.png').read_bytes()
    for k in set(attrs.values()).union(*[set(t.values()) for t in prim['targets']]):
        a=gltf['accessors'][k]
        assert a['count']==len(v)
        val=read(k,int(a['type'][-1]))
        val=np.vstack([val,val[copies]]) if k!=attrs['TEXCOORD_0'] else np.array(coords,dtype='<f4')
        a['count']=len(val)
        if 'min' in a:a.update(min=val.min(0).tolist(),max=val.max(0).tolist())
        chunks[a['bufferView']]=val.tobytes()
    ac=gltf['accessors'][prim['indices']]
    chunks[ac['bufferView']]=newfaces.tobytes()
    if 'max' in ac:ac['max']=[int(newfaces.max())]
    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    gltf['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(gltf,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

