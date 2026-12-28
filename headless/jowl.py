import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/elephant')/f'elephant-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','elephant-review','show','c031e7a:assets/elephant/'+path.name])
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    views=doc['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    key=doc['images'][0]['bufferView']
    def read(name,n):
        at=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes'][name]]
        return np.frombuffer(chunks[at['bufferView']],'<f4').reshape(-1,n)
    v=read('POSITION',3)
    x,y,z=v.T
    uv=read('TEXCOORD_0',2)*[1536,1024]
    p=doc['meshes'][0]['primitives'][0]
    tags=doc['meshes'][0]['extras']['targetNames']
    def attr(k):return np.frombuffer(chunks[doc['accessors'][k]['bufferView']],'<f4').reshape(-1,3)
    # Lower and broaden the cheek between the skull base and the trunk ring.
    u,w=uv.T
    region=(u>=715)&(u<1113)&(w>799)&(w<990)
    def ease(t):
        t=t.clip(0,1)
        return t*t*(3-2*t)
    def warp(points):
        a,b,c=points.T
        strength=ease((a-1.29)/.38)*ease((2.02-a)/.20)*ease((2.426-b)/.385)
        lateral=ease(abs(c)/.32)
        return np.column_stack([a,b-.081*strength*(.43+.57*lateral),c+.044*strength*lateral*np.sign(c)])
    pos=v.copy()
    ix=region&(x>1.29)&(x<2.02)&(y<2.426)
    pts=v[ix].astype(float)
    pos[ix]=warp(pts)
    n=read('NORMAL',3).copy()
    jac=np.stack([(warp(pts+e)-warp(pts-e))/.0002 for e in np.eye(3)*.0001],axis=1)
    assert np.linalg.det(jac).min()>.95
    nn=np.linalg.solve(jac,n[ix,:,None])[:,:,0]
    n[ix]=nn/np.linalg.norm(nn,axis=1)[:,None]
    ids=np.unique(v,axis=0,return_inverse=True)[1].ravel()
    assert len(np.unique(pos,axis=0))==len(np.unique(v,axis=0))
    ac=doc['accessors'][p['indices']]
    tri=np.frombuffer(chunks[ac['bufferView']],{5123:'<u2',5125:'<u4'}[ac['componentType']]).reshape(-1,3)
    tri=tri[ix[tri].any(1)]
    def areas(vec):
        e,f=(vec[tri][:,1:]-vec[tri][:,:1]).transpose(1,0,2)
        return np.cross(e,f)
    before,after=areas(v),areas(pos)
    rat=np.linalg.norm(after,axis=1)/np.linalg.norm(before,axis=1)
    cos=(before*after).sum(1)/np.linalg.norm(after,axis=1)/np.linalg.norm(before,axis=1)
    print(lod,len(pts),len(tri),rat.min(),rat.max(),cos.min(),np.abs(pos-v).max(0))
    assert cos.min()>.65 and rat.min()>.6 and rat.max()<1.65
    # Blend toward the interpolated cheek normal within 65 mm of contact.
    # Limit to skin above the rolled socket lip. Keep ivory untouched.
    skull=tri[region[tri].all(1)]
    a,b,c=pos[skull].astype(float).transpose(1,0,2)
    E=np.stack([b-a,c-a],axis=1)
    projection=np.linalg.pinv(E)
    socket=(u>=265)&(u<348)&(w>10)&(w<119)&(x>1.5)&(y>1.78)
    for k in np.flatnonzero(socket):
        st=np.einsum('ij,ijk->ik',pos[k]-a,projection)
        bary=np.maximum(0,np.c_[1-st.sum(1),st])
        bary/=bary.sum(1)[:,None]
        delta=pos[k]-np.einsum('ij,ijk->ik',bary,pos[skull])
        dist=np.linalg.norm(delta,axis=1)
        r=dist.argmin()
        normal=bary[r]@n[skull[r]]
        normal/=np.linalg.norm(normal)
        f=.78*ease(1-dist[r]/.065)*ease((348-u[k])/12)*ease((normal@n[k]+.24)/.64)
        normal=n[k]*(1-f)+f*normal
        n[k]=normal/np.linalg.norm(normal)
    for key,arr in [('POSITION',pos),('NORMAL',n)]:
        a=doc['accessors'][p['attributes'][key]]
        chunks[a['bufferView']]=arr.tobytes()
        if 'min' in a:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    doc['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

