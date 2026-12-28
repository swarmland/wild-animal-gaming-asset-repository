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
    mask=(w>1055)&(u>24)&(u<1512)&(x>.65)&(y>.77)&(y<.9)
    surface=faces[mask[faces].all(1)]
    a,b,c=v[surface].astype(float).transpose(1,0,2)
    inv=np.linalg.pinv(np.stack([b[:,1:]-a[:,1:],c[:,1:]-a[:,1:]],axis=1))
    def depth(point):
        t=np.einsum('ni,nij->nj',point[1:]-a[:,1:],inv)
        bc=np.c_[1-t.sum(1),t]
        return np.max((bc*v[surface,0]).sum(1)[bc.min(1)>-.00001])
    for k in np.where(lid&(z>0)&(row==4)&upper)[0]:
        if lod==0 and side[k]<.7:continue
        print(lod,round(float((z[k]-.0778)/.019),3),np.round([(v[i,0]-depth(v[i]))*1000 for i in range(k-4,k+1)],2))
