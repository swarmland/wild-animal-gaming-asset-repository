"""Compare the shortened nasal bridge against the last eyelid revision from the repo root."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_hock import prior_verified
import json
import subprocess
import numpy as np

def unpack(data):
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    chunks=[]
    for view in doc['bufferViews']:
        start=end+8+view.get('byteOffset',0)
        chunks.append(data[start:start+view['byteLength']])
    return doc,chunks

for lod in range(3):
    path=Path('assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    prev,old=unpack(subprocess.check_output(['git','show','29618a6a7454cc892b0137d3c498545d2f4f6c8a:'+str(path)]))
    doc,new=unpack(subprocess.check_output(['git','show','e3beb894bcb3d47a0c8849309c22cd83d67717fd:'+str(path)]))
    current,buffers=unpack(prior_verified(path,path.read_bytes()))
    p=doc['meshes'][0]['primitives'][0]
    def view(key):
        return doc['accessors'][p['attributes'][key]]['bufferView']
    def read(chunks,key,size=3):
        return np.frombuffer(chunks[view(key)],'<f4').reshape(-1,size)
    for key in ['POSITION','NORMAL']:
        idx=p['attributes'][key]
        for limit,func in [('min',np.min),('max',np.max)]:
            if limit in doc['accessors'][idx]:
                assert np.allclose(func(read(new,key),0),doc['accessors'][idx][limit])
                prev['accessors'][idx][limit]=doc['accessors'][idx][limit]
    assert prev==doc
    assert {i for i in range(len(old)) if old[i]!=new[i]}=={view('POSITION'),view('NORMAL')}
    before,after=[read(chunks,'POSITION') for chunks in [old,new]]
    x,y,z=before.T
    u,w=(read(old,'TEXCOORD_0',2)*2048).T
    shafts=(u>=231.9)&(u<=240.1)&(w>=45.9)&(w<=92.1)&(x>.72)
    bridge=(x>.785)&(y>.60)&(y<.86)
    assert np.array_equal(before[:,1:],after[:,1:])
    offset=x-after[:,0]
    assert not offset[~(bridge|shafts)].any()
    assert np.allclose(offset[bridge&(x>=.86)&~shafts],.016,atol=1e-7)
    assert np.all((offset>=0)&(offset<=.016001))
    if shafts.any():
        assert np.ptp(offset[shafts].reshape([18,8][lod],-1),axis=1).max()<1e-6
    stationary=~bridge|(x>=.86)|shafts
    assert np.array_equal(read(old,'NORMAL')[stationary],read(new,'NORMAL')[stationary])
    assert np.allclose(np.linalg.norm(read(new,'NORMAL')[~stationary],axis=1),1,atol=.0001)
    faces=np.frombuffer(new[doc['accessors'][p['indices']]['bufferView']],'<u2').reshape(-1,3)
    faces=faces[bridge[faces].any(1)&~shafts[faces].any(1)]
    def area(points):
        a,b,c=points[faces].astype(float).transpose(1,0,2)
        return np.cross(b-a,c-a)
    a,b=area(before),area(after)
    ratio=(a*b).sum(1)/(a*a).sum(1)
    print(path.name,len(faces),'triangles, minimum projected area ratio',ratio.min())
    assert ratio.min()>.5

    # Isolate the later lid adjustment from the original muzzle comparison.
    # Require the same muzzle, topology, UVs, skin, tracks and other shapes.
    assert doc==current
    lid=(u>24)&(u<196)&(w>=138)&(w<168)
    lid&=np.arange(len(u))<=np.flatnonzero(lid)[[828,540,396][lod]-1]
    hair=(u<16)&(w>139)&(w<160)
    normal_delta=doc['accessors'][p['targets'][0]['NORMAL']]['bufferView']
    changed={i for i,(a,b) in enumerate(zip(new,buffers)) if a!=b}
    assert changed=={view('POSITION'),view('NORMAL'),normal_delta}
    for i in changed:
        delta=(np.frombuffer(buffers[i],'<f4')-np.frombuffer(new[i],'<f4')).reshape(-1,3)
        assert np.isfinite(delta).all()
        if i==view('POSITION'):
            assert not delta[~(lid|hair)].any() and not delta[:,1:].any()
            assert np.max(np.abs(delta))<.00281
            if hair.any():
                assert np.ptp(delta[hair,0].reshape(-1,7),axis=1).max()<1e-7
        else:
            assert not delta[~lid].any()
    print(path.name,'lid edit isolated from muzzle')
    lid_faces=np.frombuffer(new[doc['accessors'][p['indices']]['bufferView']],'<u2').reshape(-1,3)
    row=np.zeros(len(u),int)
    row[lid]=np.arange(lid.sum())%9
    faces=lid_faces[lid[lid_faces].all(1)&(row[lid_faces]<=4).all(1)&(np.ptp(row[lid_faces],axis=1)==1)]
    shape=np.frombuffer(new[doc['accessors'][p['targets'][0]['POSITION']]['bufferView']],'<f4').reshape(-1,3)
    revised=read(buffers,'POSITION')
    ratios=[]
    for t in np.linspace(0,1,101):
        ref=area(after+shape*t)
        result=area(revised+shape*t)
        ratios.append((ref*result).sum(1)/(ref*ref).sum(1))
    print(len(faces),"lid triangles, projected area range",np.min(ratios),np.max(ratios))
    assert len(faces)==[704,448,320][lod]
    assert np.min(ratios)>.4 and np.max(ratios)<1.5
