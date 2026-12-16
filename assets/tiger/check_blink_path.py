"""Compare both upper lids against the corneal surfaces in background Blender."""
import numpy as np,sys,subprocess,json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from groom_cheeks import groom
for lod in range(3):
    path=Path(__file__).parent/f'tiger-lod{lod}.glb'
    from check_balance import prior_verified
    data=prior_verified(path,path.read_bytes())
    old=subprocess.check_output(['git','show','193c07eab45c57b833ad27a33da1ff34a86a05dc:assets/tiger/'+path.name])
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
    eye=(u<210)&(w<135)&(x>.9)
    lid&=np.arange(len(v))<=np.flatnonzero(lid)[[828,540,468][lod]-1]
    # Replay the independently verified cheek change on the reference
    # so that a change anywhere else outside the eye still fails the test.
    old=bytearray(old)
    groom(old,lod)
    oldend=20+int.from_bytes(old[12:16],'little')
    prior=json.loads(old[20:oldend])
    assert doc['animations']==prior['animations']
    mask=hair|lid
    mutable=set(p['targets'][0].values())|{p['attributes'][k] for k in ['POSITION','NORMAL','COLOR_0']}
    allowed={doc['accessors'][k]['bufferView'] for k in mutable}
    prev=[]
    for i,b in enumerate(prior['bufferViews']):
        start=oldend+8+b.get('byteOffset',0)
        raw=old[start:start+b['byteLength']]
        prev.append(raw)
        if i in allowed:
            def stable(buf):
                return np.frombuffer(buf,'u1').reshape(len(mask),-1)[~mask]
            assert np.array_equal(stable(raw),stable(chunks[i]))
        elif i==doc['accessors'][p['attributes']['WEIGHTS_0']]['bufferView']:
            # check_stalk.py verifies the exact shoulder transfer.
            changed=np.frombuffer(raw,'<f4').reshape(-1,4)!=np.frombuffer(chunks[i],'<f4').reshape(-1,4)
            assert not changed[mask|eye].any()
        elif i==46:  # Stalk head translation, verified against the channel in check_stalk.py
            diff=np.frombuffer(chunks[i],'<f4').reshape(-1,3)-np.frombuffer(raw,'<f4').reshape(-1,3)
            assert np.allclose(diff,[.020,0,-.045],atol=1e-7)
        else:
            assert raw==chunks[i]
    def previous(k):
        return np.frombuffer(prev[prior['accessors'][k]['bufferView']],'<f4').reshape(-1,3)
    original=previous(p['attributes']['POSITION'])
    oldblink=previous(p['targets'][0]['POSITION'])
    assert np.array_equal(v[:,1:],original[:,1:])
    assert np.array_equal(change[:,1:],oldblink[:,1:])
    lens=faces[eye[faces].all(1)]
    # Forward-facing optical surface only, excluding buried returns.
    def fronts(tr):
        e=v[tr[:,1:]]-v[tr[:,:1]]
        return tr[np.cross(e[:,0],e[:,1])[:,0]>0]
    lens=fronts(lens)
    shell=faces[lid[faces].all(1)]
    row=np.zeros(len(v),int)
    row[lid]=np.arange(lid.sum())%9
    panel=shell[(row[shell]<=4).all(1)&(np.ptp(row[shell],axis=1)==1)]
    from mathutils.bvhtree import BVHTree
    def tree(tr,points):
        use,idx=np.unique(tr,return_inverse=True)
        return BVHTree.FromPolygons(points[use].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
    assert len(panel)==[704,448,384][lod]
    assert len(lens)>50
    assert np.all(jid[np.unique(np.r_[panel.ravel(),lens.ravel()]),0]==names.index('head'))
    for label,base,blink in [('before',original,oldblink),('after',v,change)]:
        hits=0
        peak=0
        for direction in [-1.,-.5,0.,.5,1.]:
            look=morph['GazeNegativeZ' if direction<0 else 'GazePositiveZ']*abs(direction)
            ball=tree(lens,base+look)
            for t in np.linspace(0,1,101):
                pairs=tree(panel,base+t*blink).overlap(ball)
                hits+=bool(pairs)
                peak=max(peak,len(pairs))
        print(path.name,label,'intersecting states out of 505',hits,'peak triangle pairs',peak)
        assert hits>0 if label=='before' else hits==0
