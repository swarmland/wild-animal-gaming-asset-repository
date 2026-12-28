import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','wild-dog-review','show','e3beb89:assets/wild-dog/'+path.name])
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
    def attr(k):
        return np.frombuffer(chunks[doc['accessors'][k]['bufferView']],'<f4').reshape(-1,3)
    tags=doc['meshes'][0]['extras']['targetNames']
    morph={tag:attr(t['POSITION']) for tag,t in zip(tags,p['targets'])}
    change=morph['Blink']
    lid=(u>24)&(u<196)&(w>=138)&(w<168)
    hair=(u<16)&(w>139)&(w<160)
    eye=(u<210)&(w<135)&(x>.65)
    lid&=np.arange(len(v))<=np.flatnonzero(lid)[[828,540,396][lod]-1]
    row=np.zeros(len(v),int)
    row[lid]=np.arange(lid.sum())%9
    side=np.abs(abs(z)-.0778)/.019
    upper=lid&(change[:,1]<0)
    ramp=np.clip((side-.64)/.30,0,1)
    ramp=ramp*ramp*(3.-2.*ramp)
    outside=abs(z)>.0778
    weight=lid*ramp*(side<1.01)
    offset=np.array([0,.14,.45,-.24,-1.55,-1.55,.0,.0,.0])[row]*weight*.001
    offset*=np.where(outside,1.,.54)
    offset-=.0028*lid*(side>1.01)*(side<1.31)*np.array([0,0,.25,.63,1.,.5,0,0,0])[row]
    shifts=np.stack([offset,offset])
    v=v.copy()
    change=change.copy()
    v[:,0]+=shifts[0]
    change[:,0]+=shifts[1]-shifts[0]
    def normal_at(pos):
        f=faces[lid[faces].all(1)]
        a,b,c=pos[f].astype(float).transpose(1,0,2)
        n=np.cross(b-a,c-a)
        n/=np.linalg.norm(n,axis=1)[:,None]
        result=np.zeros_like(pos)
        for i in range(3):np.add.at(result,f[:,i],n)
        return result/np.maximum(1e-9,np.linalg.norm(result,axis=1)[:,None])
    n=read('NORMAL',3).copy()
    dn=attr(p['targets'][0]['NORMAL']).copy()
    mask=lid&(side>.52)&(side<1.25)&(row<=4)
    n[mask]=normal_at(v)[mask]
    dn[mask]=normal_at(v+change)[mask]-n[mask]
    # Preserve the insertion triangle for each moving hair.
    cloth=faces[(lid[faces]&(row[faces]<=4)).all(1)&(np.ptp(row[faces],axis=1)==1)]
    panels=cloth
    rest=read('POSITION',3)

    for strand in np.flatnonzero(hair).reshape(-1,7):
        cloth=panels[(change[panels,1].mean(1)<0)==(change[strand[0],1]<0)]
        yz=rest[cloth,1:].astype(float)
        inv=np.linalg.inv(yz[:,1:]-yz[:,:1])
        root=rest[strand[:3]].astype(float).mean(0)
        t=np.einsum('ni,nij->nj',root[1:]-yz[:,0],inv)
        bc=np.c_[1-t.sum(1),t]
        k=bc.min(1).argmax()
        assert bc[k].min()>-.001
        shift=shifts[:,cloth[k]]@bc[k]
        v[strand,0]+=shift[0]
        change[strand,0]+=shift[1]-shift[0]
    for ix,val in [(p['attributes']['POSITION'],v),(p['attributes']['NORMAL'],n),(p['targets'][0]['POSITION'],change),(p['targets'][0]['NORMAL'],dn)]:
        a=doc['accessors'][ix]
        chunks[a['bufferView']]=val.tobytes()
        if 'min' in a:a.update(min=val.min(0).tolist(),max=val.max(0).tolist())
    path=Path('wild-dog-review/assets/wild-dog')/path.name
    print(lod,offset.min(),offset.max(),mask.sum())
    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    doc['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

