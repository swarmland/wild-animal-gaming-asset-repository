"""Verify paw geometry and clearance using sample_throat.gd output."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys, json
import numpy as np
directory = Path(sys.argv[sys.argv.index('--') + 1])
for path in sorted(Path(__file__).parent.glob('wild-dog-lod?.glb')):
    d = path.read_bytes()
    end = 20 + int.from_bytes(d[12:16], 'little')
    g = json.loads(d[20:end])

    def arr(i, k):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        return np.frombuffer(d, {5121: 'u1', 5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'] * k, end + 8 + b.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    p = g['meshes'][0]['primitives'][0]
    v = arr(p['attributes']['POSITION'], 3)
    uv = arr(p['attributes']['TEXCOORD_0'], 2)
    f = arr(p['indices'], 1).reshape(-1, 3)
    j = arr(p['attributes']['JOINTS_0'], 4)
    w = arr(p['attributes']['WEIGHTS_0'], 4)
    names = [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]

    lod = int(path.stem[-1])
    x, y = (uv*2048).T
    toe = (x>1010)&(x<1110)&(y>330)&(y<440)&(v[:,1]<.06)
    toe |= (x<448)&(y>734)&(y<960)&(v[:,1]<.005)
    claw = (x>1135)&(x<1210)&(y>330)&(y<410)&(v[:,1]<.06)
    # Atlas splits duplicate vertices, and the index buffer interleaves toes.
    import types
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from toe_fit import components
    model=types.SimpleNamespace(v=v,uv=uv,j=j,faces=f)
    digits=components(model)
    nails=components(model,True)
    assert len(digits)==len(nails)==16
    assert all(len(t)==[78,54,36][lod] for t in digits)
    assert all(len(t)==[32,26,8][lod] for t in nails)
    palm = f[~(toe|claw)[f].any(1)&(v[f,1].max(1)<.12)]
    def tree(tris):
        return BVHTree.FromPolygons(v.tolist(), tris.tolist(), all_triangles=True)
    base = tree(palm)
    ids = np.unique(v,axis=0,return_inverse=True)[1].flatten()
    paws = [names.index(n) for n in ('fore-1foot','fore1foot','hind-1foot','hind1foot')]
    # All toe and nail vertices are rigid in foot space.
    assert np.all(w[toe|claw,0]==1)
    assert not any(np.any(arr(t['POSITION'],3)[toe|claw]) for t in p['targets'])
    counts = {k:0 for k in paws}
    for i,(digit,nail) in enumerate(zip(digits,nails)):
        bones = np.unique(j[np.concatenate([digit,nail]),0])
        assert len(bones)==1
        counts[bones[0]]+=1
        pad, tip = tree(digit), tree(nail)
        assert pad.overlap(base), ('floating toe',i)
        assert pad.overlap(tip), ('floating claw',i)
        assert not base.overlap(tip), ('claw intersects palm',i)
        for shell,tris in [(pad,digit),(tip,nail)]:
            assert not any(a<b and not set(ids[tris[a]]).intersection(ids[tris[b]]) for a,b in shell.overlap(shell))
    assert set(counts.values())=={4}
    import hashlib
    with (directory/(path.stem+'.paws')).open('rb') as stream:
        assert stream.readline().strip().decode()==hashlib.sha256(d).hexdigest()
        poses = np.fromfile(stream,'<f4').reshape(800,-1)[:,len(p['targets']):].reshape(800,len(names),4,3)
    def points(mask):
        matrices=poses[:,j[mask,0]]
        return np.einsum('ij,tijk->tik',v[mask],matrices[:,:,:3,:])+matrices[:,:,3,:]
    tips = points(claw)
    assert np.isfinite(tips).all()
    clearance=tips[:,:,1].min()
    low=(v[:,1]<.06)&(w[:,0]==1)
    bounds=[points(low&(j[:,0]==k))[:,:,0] for k in paws]
    gap=min((bounds[i].min(1)-bounds[i+2].max(1)).min() for i in [0,1])
    print(path.name, '16 attached claws, min floor clearance mm',clearance*1000,'same-side gap mm',gap*1000)
    assert clearance>.002 and gap>.005
    for foot in paws:
        sole=points(low&(j[:,0]==foot))[:,:,1].min(1)
        assert sole.min()>=0 and sole[400:].max()<.002
    for k,nail in enumerate(nails):
        points_at_tip=v[np.unique(nail)]
        # A visible end must project beyond the front of the digit.
        assert points_at_tip[:,0].max()-v[digits[k],0].max()>.006
