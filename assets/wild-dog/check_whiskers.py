"""Check whisker clearance at animation keys using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
    path = Path(__file__).parent / f'wild-dog-lod{lod}.glb'
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    gltf = json.loads(data[20:end])
    prim = gltf['meshes'][0]['primitives'][0]
    attrs = prim['attributes']

    def read(index, size):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        dtype = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[acc['componentType']]
        return np.frombuffer(data, dtype, acc['count']*size, offset).reshape(-1, size)

    v = read(attrs['POSITION'], 3)
    uv = read(attrs['TEXCOORD_0'], 2)
    faces = read(prim['indices'], 1).reshape(-1, 3)
    assert np.isfinite(v).all() and np.all((uv >= 0) & (uv <= 1))
    a, b, c = uv[faces].astype(float).transpose(1, 0, 2)
    assert np.all(np.abs(np.linalg.det(np.stack([b-a, c-a], axis=1))) > 1e-14)
    xyz, ids = np.unique(v, axis=0, return_inverse=True)
    f = ids.flatten()[faces]
    edges = np.sort(np.stack([f, np.roll(f, 1, axis=1)], axis=2).reshape(-1, 2))
    assert np.all(np.unique(edges, axis=0, return_counts=True)[1] == 2)
    print(path.name, len(faces), 'faces, welded edges and UV areas OK')
    start = np.flatnonzero(np.all(np.isclose(uv*2048, [768,1056], atol=.002),axis=1))[0]
    last = start + [104*61,64*37,32*21][lod]
    ids = ids.flatten()
    head = f[np.all(np.isin(f, ids[start:last]), axis=1)]
    assert len(head) == 2*(last-start)-4
    names = gltf['meshes'][0]['extras']['targetNames']
    sniff = prim['targets'][names.index('Sniff')]
    delta = read(sniff['POSITION'], 3)
    moved = np.flatnonzero(np.any(delta,axis=1))
    assert len(moved) and moved.min() >= start and moved.max() < last
    assert np.all(v[moved,0] > v[start:last,0].max() - .087)
    assert np.isfinite(read(sniff['NORMAL'], 3)).all()
    change = np.zeros_like(xyz)
    change[ids[moved]] = delta[moved]
    # Include neighboring faces in the contact test.
    active = np.any(np.isin(head,ids[moved]),axis=1)
    patch = head[xyz[head,0].max(axis=1) > .72]
    # Whisker shafts share a small strip on the texture atlas.
    px, py = (uv*2048).T
    whiskers = np.flatnonzero((px>=231.9)&(px<=240.1)&(py>=45.9)&(py<=92.1)&(v[:,0]>.72))
    assert len(whiskers) == [648,160,0][lod]
    if lod == 2:
        continue
    shape = np.stack([read(t['POSITION'],3) for t in prim['targets']])
    assert not np.any(shape[:,whiskers.reshape([18,8][lod],-1)[:,:4]])
    # All rings and the muzzle share the same rigid head joint.
    selected = np.r_[np.arange(start,last),whiskers]
    joints = read(attrs['JOINTS_0'],4)
    weights = read(attrs['WEIGHTS_0'],4)
    names = [gltf['nodes'][i]['name'] for i in gltf['skins'][0]['joints']]
    assert np.all(joints[selected,0]==names.index('head')) and np.all(weights[selected,0]==1)
    patch = head[xyz[head,0].max(axis=1) > .72]
    indices, inverse = np.unique(patch, return_inverse=True)
    triangles = inverse.reshape(-1,3).tolist()
    source = np.unique(ids,return_index=True)[1][indices]
    order = np.r_[source,whiskers]
    basis = shape[:,order].reshape(len(shape),-1)
    def centers(points):
        return points[len(source):].reshape([18,8][lod],-1,4,3).mean(2)
    ref = centers(v[order])
    lengths = np.linalg.norm(np.diff(ref,axis=1),axis=2)
    for clip in gltf['animations']:
        ch, = [c for c in clip['channels'] if c['target']['path']=='weights']
        sampler = clip['samplers'][ch['sampler']]
        keys = read(sampler['output'],1).reshape(-1,len(shape))
        assert np.allclose(keys[0],keys[-1])
        peak = stretch = 0.
        counts = []
        for key in keys:
            pts = v[order]+(key@basis).reshape(-1,3)
            tree = BVHTree.FromPolygons(pts[:len(source)].tolist(),triangles,all_triangles=True)
            lines = centers(pts)
            peak = max(peak,np.linalg.norm(lines[:,-1]-ref[:,-1],axis=1).max())
            stretch = max(stretch,abs(np.linalg.norm(np.diff(lines,axis=1),axis=2)/lengths-1).max())
            for line in lines:
                hits = sum(tree.ray_cast(p,d,float(np.linalg.norm(d)))[0] is not None
                           for p,d in zip(line,np.diff(line,axis=0)))
                counts.append(hits)
        print(clip['name'],len(keys),'keys, peak tip mm',peak*1000,'stretch',stretch,'hits',np.unique(counts,return_counts=True))
        assert min(counts)==max(counts)==1 and stretch<.03
