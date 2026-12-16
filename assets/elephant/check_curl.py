"""Check the only changes since the rump and eyelid revisions. Run from the repo root."""
from pathlib import Path
import numpy as np
import json,subprocess

def unpack(data):
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    chunks=[]
    for view in doc['bufferViews']:
        start=end+8+view.get('byteOffset',0)
        chunks.append(data[start:start+view['byteLength']])
    return doc,chunks

for lod in range(3):
    path=Path('assets/elephant')/f'elephant-lod{lod}.glb'
    def prior(rev):
        return unpack(subprocess.check_output(['git','show',rev+':'+str(path)]))
    hide,a=prior('545ec76')
    old,b=prior('afb0ae9')
    # The later cheek and flank changes are tested by check_cheeks.py.
    # Keep comparing the actual Walk buffers with the live export.
    doc,c=prior('6d0f0a7')
    from flex_tip import before_bend
    current,latest=unpack(before_bend(path,path.read_bytes()))
    expanded,buffers=unpack(path.read_bytes())
    for anim in expanded['animations']:
        count=193 if anim['name']=='Walk' else 385
        for ch in anim['channels'][-2:]:
            sampler=anim['samplers'][ch['sampler']]
            q=np.frombuffer(buffers[expanded['accessors'][sampler['output']]['bufferView']],'<f4').reshape(-1,4)
            assert len(q)==count and np.array_equal(q[0],q[-1])
            assert np.allclose(np.linalg.norm(q,axis=1),1.,atol=1e-6)
            assert np.linalg.norm(q[1]+q[-2]-2*q[0])<.001
            assert np.max(np.linalg.norm(np.diff(q,axis=0),axis=1))<.005
    print(path.name,'two additional rotations per clip, closed unit keys')
    assert doc['animations']==current['animations']
    for animation in doc['animations']:
        for sampler in animation['samplers']:
            for role in ('input','output'):
                idx=sampler[role]
                assert doc['accessors'][idx]==current['accessors'][idx]
                k=doc['accessors'][idx]['bufferView']
                assert latest[k]==c[k]
    assert old==doc
    p=doc['meshes'][0]['primitives'][0]
    def view(k):return doc['accessors'][k]['bufferView']
    u,w=(np.frombuffer(b[view(p['attributes']['TEXCOORD_0'])],'<f4').reshape(-1,2)*[1536,1024]).T
    lid=(u<232)&(w>=139)&(w<178)
    lid&=np.arange(len(u))<=np.flatnonzero(lid)[[828,540,396][lod]-1]
    mask=np.zeros_like(lid)
    mask[lid]=np.arange(lid.sum())%9<=4
    for key in [p['attributes']['COLOR_0'],p['attributes']['NORMAL'],p['targets'][0]['NORMAL']]:
        k=view(key)
        assert not (np.frombuffer(a[k],'u1')!=np.frombuffer(b[k],'u1')).reshape(len(mask),-1)[~mask].any()
        a[k]=b[k]
        for field in ['min','max']:
            if field in old['accessors'][key]:
                hide['accessors'][key][field]=old['accessors'][key][field]
    assert hide==old and a==b
    clip=next(s for s in doc['animations'] if s['name']=='Walk')
    changed=set()
    for j in range(6,12):
        node=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='trunk'+str(j))
        channel=next(ch for ch in clip['channels'] if ch['target']==dict(node=node,path='rotation'))
        idx=clip['samplers'][channel['sampler']]['output']
        assert sum(s['output']==idx for anim in doc['animations'] for s in anim['samplers'])==1
        k=view(idx)
        changed.add(k)
        q=np.frombuffer(c[k],'<f4').reshape(-1,4)
        assert len(q)==193 and np.array_equal(q[0],q[-1])
        assert np.allclose(np.linalg.norm(q,axis=1),1.,atol=1e-6)
        assert np.max(np.linalg.norm(np.diff(q,axis=0),axis=1))<.005
        assert np.linalg.norm(q[1]+q[-2]-2*q[0])<.001
    assert {i for i in range(len(c)) if c[i]!=b[i]}==changed
    print(path.name,'earlier edit changed six Walk rotations, 193 unit keys each, closed loops')
