import json,numpy as np,subprocess
from pathlib import Path
for i in range(3):
    p=Path('assets/elephant')/f'elephant-lod{i}.glb'
    def split(data):
        end=20+int.from_bytes(data[12:16],'little')
        doc=json.loads(data[20:end])
        return doc,[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in doc['bufferViews']]
    old,a=split(subprocess.check_output(['git','-C','elephant-review','show','545ec76:'+str(p)]))
    new,b=split((Path('elephant-review')/p).read_bytes())
    prim=new['meshes'][0]['primitives'][0]
    attrs=prim['attributes']
    def view(k):return new['accessors'][k]['bufferView']
    u,w=(np.frombuffer(a[view(attrs['TEXCOORD_0'])],'<f4').reshape(-1,2)*[1536,1024]).T
    lid=(u<232)&(w>=139)&(w<178)
    lid&=np.arange(len(u))<=np.flatnonzero(lid)[[828,540,396][i]-1]
    mask=np.zeros(len(u),bool)
    mask[lid]=np.arange(lid.sum())%9<=4
    norm=attrs['NORMAL']
    delta=prim['targets'][0]['NORMAL']
    for k in [norm,delta]:
        for key in ['min','max']:
            if key in new['accessors'][k]:old['accessors'][k][key]=new['accessors'][k][key]
    assert old==new
    assert {j for j in range(len(a)) if a[j]!=b[j]}==set(map(view,[norm,delta,attrs['COLOR_0']]))
    for j in map(view,[norm,delta,attrs['COLOR_0']]):
        diff=(np.frombuffer(a[j],'u1')!=np.frombuffer(b[j],'u1')).reshape(len(mask),-1).any(1)
        assert not diff[~mask].any()
    n,d=[np.frombuffer(b[view(k)],'<f4').reshape(-1,3)[mask] for k in [norm,delta]]
    print(i,mask.sum(),min(np.linalg.norm(n+t*d,axis=1).min() for t in np.linspace(0,1,101)))
