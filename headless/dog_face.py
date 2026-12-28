import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','wild-dog-review','show','3a08aaf:assets/wild-dog/'+path.name])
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
    u,w=uv.T
    face=(w>1055)&(w<2017)&(u>=26)&(u<=1510)
    start=np.flatnonzero(np.all(np.isclose(uv,[768,1056],atol=.002),axis=1))[0]
    h=np.arange(start,start+[104*61,64*37,32*21][lod])
    mask=(w>1150)&(w<2016)&(abs(u-768)<712)&((abs(u-768)>138)|(w>1465))
    mask[h]=False
    if mask.any():print(lod,mask.sum(),v[mask].min(0),v[mask].max(0),uv[mask].min(0),uv[mask].max(0))
