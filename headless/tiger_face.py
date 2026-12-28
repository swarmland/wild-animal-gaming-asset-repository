import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/tiger')/f'tiger-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','tiger-review','show','0a8441f:assets/tiger/'+path.name])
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
    for name,mask in [('eye',face&(abs(abs(z)-.084)<.024)&(abs(y-1.111)<.021)&(x>.96)),('nose',face&(x>1.14)&(abs(z)<.05)),('ruff',face&(x>.73)&(x<.89)&(abs(z)>.145))]:
        print(lod,name,mask.sum(),abs(u[mask]-768).min(),abs(u[mask]-768).max(),w[mask].min(),w[mask].max(),v[mask].min(0),v[mask].max(0))
    if lod==0:
        for i in [1150,1275,1375,1460,1570,1638,1700,1800,1900]:
            ids=np.where(face&(abs(w-i)<19)&(u>=768))[0]
            print(i,[(int(u[k]-768),round(float(x[k]),2),round(float(z[k]),2)) for k in ids[::6]][:9])
