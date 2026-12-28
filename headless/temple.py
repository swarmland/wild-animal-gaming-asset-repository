import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','wild-dog-review','show','3347ebb:assets/wild-dog/'+path.name])
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    views=doc['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    key=doc['images'][0]['bufferView']
    def read(name,n):
        at=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes'][name]]
        return np.frombuffer(chunks[at['bufferView']],'<f4').reshape(-1,n)
    pix=read('TEXCOORD_0',2)*2048
    v=read('POSITION',3)
    u,w=pix.T
    x,y,z=v.T
    p=doc['meshes'][0]['primitives'][0]
    faces=np.frombuffer(chunks[doc['accessors'][p['indices']]['bufferView']],'<u2').reshape(-1,3)
    jid=np.frombuffer(chunks[doc['accessors'][p['attributes']['JOINTS_0']]['bufferView']],'u1').reshape(-1,4)
    names=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    pick=(u>900)&(u<1210)&(w>709)&(w<890)&(x>.55)
    quads=np.flatnonzero(pick).reshape(-1,4)
    deg=np.bincount(faces.ravel(),minlength=len(v))
    sel=(w>1040)&(u<1540)&(x>.48)
    fi=faces[sel[faces].all(1)&(deg[faces]>3).any(1)]
    verts=np.unique(fi)
    points=v[fi].astype(float)
    plane=points[:,1:,:2]-points[:,:1,:2]
    ok=abs(np.linalg.det(plane))>1e-12
    fi=fi[ok]
    points=points[ok]
    inv=np.linalg.inv(plane[ok])
    def surface(q):
        a,b=q[:2]
        good=np.flatnonzero((points[:,:,0].min(1)<=a)&(points[:,:,0].max(1)>=a)&(points[:,:,1].min(1)<=b)&(points[:,:,1].max(1)>=b))
        c=np.einsum('ij,ijk->ik',q[:2]-points[good,0,:2],inv[good])
        weights=np.c_[1-c.sum(1),c]
        heights=(weights*points[good,:,2]).sum(1)*np.sign(q[2])
        heights[weights.min(1)<-1e-7]=-1
        j=heights.argmax()
        assert heights[j]>0
        return weights[j],fi[good[j]]
    def edit(idx,size):
        acc=doc['accessors'][idx]
        buf=acc['bufferView']
        chunks[buf]=bytearray(chunks[buf])
        return np.frombuffer(chunks[buf],'<f4').reshape(-1,size)
    pos=edit(p['attributes']['POSITION'],3)
    uv=edit(p['attributes']['TEXCOORD_0'],2)
    norm=edit(p['attributes']['NORMAL'],3)
    targets={k:edit(t['POSITION'],3) for k,t in zip(doc['meshes'][0]['extras']['targetNames'],p['targets']) if k.startswith(('Turn','Bob'))}
    visibility=edit(p["attributes"]["COLOR_0"],1).view("u1").reshape(-1,4)
    for k,group in enumerate(quads):
        base=v[group[:2]].mean(0)
        s=np.sign(base[2])
        t,face=surface(base)
        root=t@v[face]
        color=t@pix[face]
        normal=t@norm[face]
        normal/=np.linalg.norm(normal)
        width=np.clip((v[group[1],1]-v[group[0],1])*.26,.00036,.00073)
        delta=v[group[3]]-base
        tip=base+delta*.84
        bary,patch=surface(tip)
        tip=bary@v[patch]
        tip[2]+=s*(.0029+.12*abs(delta[0]))
        root[2]-=s*.0023
        pos[group]=[root+[0,-width,0],root+[0,width,0],root+[0,0,s*width],tip]
        norm[group]=normal
        visibility[group]=np.rint(t@visibility[face])
        uv[group]=(color+np.array([[-.7,0],[.7,0],[0,.65],[s*1.6,-2.6]]))/2048
        axis=tip-root
        length=np.linalg.norm(axis)
        axis/=length
        for name,shape in targets.items():
            direction=np.array([0.,0.,1.] if name.startswith('Turn') else [0.,1.,0.])
            shape[group[3]]=length*.145*(direction-axis*(axis@direction))*(1 if name.endswith('Positive') else -1)
    for acc in doc['accessors']:
        if 'min' in acc and acc.get('type')=='VEC3' and acc['componentType']==5126:
            a=np.frombuffer(chunks[acc['bufferView']],'<f4').reshape(-1,3)
            if isinstance(chunks[acc['bufferView']],bytearray):
                acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    print(lod, len(quads),np.min(uv[quads],axis=(0,1)),np.max(uv[quads],axis=(0,1)))

    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    doc['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

