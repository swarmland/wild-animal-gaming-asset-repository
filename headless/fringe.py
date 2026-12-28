"""Check the exported dog fringe using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod, count in enumerate([1264, 324, 0]):
    path = Path('natural/assets/wild-dog') / f'wild-dog-lod{lod}.glb'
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
    if not count:
        continue
    # Identify the head loft from its long sequence of concentric rings.
    n = [104,64][lod]
    start = np.flatnonzero(np.all(np.isclose(uv*2048, [768,1056], atol=.002),axis=1))[0]
    last = start+n*([61,37][lod])
    head = f[np.all((f >= 0) & np.isin(f, ids.flatten()[start:last]),axis=1)]
    assert len(head) == 2*(last-start)-4
    tree = BVHTree.FromPolygons(xyz.tolist(), head.tolist(), all_triangles=True)
    locks = np.arange(last, last+count*4).reshape(-1,4)
    roots = locks[:,:3].flatten()
    joints = read(attrs['JOINTS_0'], 4)
    weights = read(attrs['WEIGHTS_0'], 4)
    names = [gltf['nodes'][node]['name'] for node in gltf['skins'][0]['joints']]
    selected = np.arange(start, last+count*4)
    assert np.all(joints[selected,0] == names.index('head')) and np.all(weights[selected,0] == 1)
    for target in prim['targets']:
        assert not np.any(read(target['POSITION'], 3)[roots])
    base = v[roots].reshape(-1,3,3).mean(axis=1)
    tip = v[locks[:,3]]
    hits = sum(tree.ray_cast(p, d, float(np.linalg.norm(d)))[0] is not None for p,d in zip(base,tip-base))
    print(path.name, hits, '/', count, 'rest centerlines cut skull, all bases fixed')
    assert hits == count
