"""Verify the complete toe edit against c6f0f46, including loaded faces."""
from pathlib import Path
import json
import subprocess
import numpy as np
from round_digits import shape


def arrays(data):
    end = 20 + int.from_bytes(data[12:16],'little')
    doc = json.loads(data[20:end])
    prim = doc['meshes'][0]['primitives'][0]
    def read(key):
        idx = prim['attributes'][key] if isinstance(key,str) else key
        a = doc['accessors'][idx]
        b = doc['bufferViews'][a['bufferView']]
        start = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
        kind = {5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
        return np.frombuffer(data,kind,offset=start,count=b['byteLength']//np.dtype(kind).itemsize).reshape(a['count'],-1)
    return read,prim


def vectors(vertices):
    a,b,c = vertices.transpose(1,0,2)
    return np.cross(b-a,c-a)


for lod in range(3):
    path = Path(__file__).with_name(f'tiger-lod{lod}.glb')
    old = subprocess.check_output(['git','show','c6f0f46:assets/tiger/'+path.name],cwd=path.resolve().parent)
    new = path.read_bytes()
    replay = bytearray(old)
    shape(replay,lod)
    from hock_flex import fold
    assert np.array_equal(arrays(old)[0]("WEIGHTS_0"),arrays(replay)[0]("WEIGHTS_0"))
    assert np.array_equal(arrays(old)[0]("TEXCOORD_0"),arrays(replay)[0]("TEXCOORD_0"))
    fold(replay)
    from soften_hock import subsequent
    assert subsequent(replay,lod)==new
    new = replay  # isolate the toe edit for the area test
    before,p = arrays(old)
    after,q = arrays(new)
    f = after(q['indices']).reshape(-1,3)
    v,w = before('POSITION'),after('POSITION')
    moved = (v!=w).any(1)
    assert moved.any() and v[moved,1].min()>.006 and v[moved,1].max()<.07
    assert np.array_equal(f,before(p['indices']).reshape(-1,3))
    assert np.array_equal(before('TEXCOORD_0')[moved],after('TEXCOORD_0')[moved])
    assert np.array_equal(before('WEIGHTS_0')[v[:,1]<.125],after('WEIGHTS_0')[v[:,1]<.125])
    assert np.allclose(np.linalg.norm(after('NORMAL')[moved],axis=1),1.,atol=1e-5)
    _,ids = np.unique(w,axis=0,return_inverse=True)
    welded = ids.ravel()[f]
    edges = np.sort(np.stack([welded,np.roll(welded,1,axis=1)],axis=2).reshape(-1,2))
    assert (np.unique(edges,axis=0,return_counts=True)[1]==2).all()
    tri = f[moved[f].any(1)]
    shift = np.zeros_like(w)
    for target in q['targets']:
        delta = after(target['POSITION'])
        assert (delta==before(target['POSITION'])).all()
        shift += delta
    minimum = 1.
    for load in np.linspace(0,1,21):
        prior = vectors((v+load*shift)[tri])
        current = vectors((w+load*shift)[tri])
        relative = np.sum(prior*current,axis=1)/np.sum(prior*prior,axis=1)
        minimum = min(minimum,relative.min())
    print(lod,'moved',moved.sum(),'faces',len(tri),'min projected area ratio',minimum)
    assert minimum>.25
