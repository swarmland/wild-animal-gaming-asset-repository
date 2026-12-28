import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','wild-dog-review','show','29618a6:assets/wild-dog/'+path.name])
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
    uv=read('TEXCOORD_0',2)*2048
    p=doc['meshes'][0]['primitives'][0]
    tags=doc['meshes'][0]['extras']['targetNames']
    def attr(k):return np.frombuffer(chunks[doc['accessors'][k]['bufferView']],'<f4').reshape(-1,3)
    start=np.flatnonzero(np.all(np.isclose(uv,[768,1056],atol=.002),axis=1))[0]
    h=np.arange(start,start+[104*61,64*37,32*21][lod])
    u,w=uv.T
    whisk=(u>=231.9)&(u<=240.1)&(w>=45.9)&(w<=92.1)&(x>.72)
    mask=(x>.785)&(y>.60)&(y<.86)
    print(lod,mask.sum(),uv[mask].min(0),uv[mask].max(0))
    assert not (mask&(w<178)&~whisk).any()
    t=np.clip((x.astype(float)-.785)/.075,0.,1.)
    shift=-.016*t*t*(3-2*t)*mask
    if whisk.any():
        ids=np.where(whisk)[0].reshape([18,8][lod],-1)
        shift[ids]=shift[ids[:,:4]].mean(1)[:,None]
    pos=v.copy()
    pos[:,0]+=shift
    n=read('NORMAL',3).copy()
    ix=mask&~whisk&(t<1)
    n[ix,0]/=1.-.016*6*t[ix]*(1-t[ix])/.075
    n[ix]/=np.linalg.norm(n[ix],axis=1)[:,None]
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

