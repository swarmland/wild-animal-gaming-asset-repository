"""Measure the tiger nasal profile using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
    path = Path(__file__).parent / f'tiger-lod{lod}.glb'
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
    last = start + [104*71,64*43,32*15+5][lod]
    ids = ids.flatten()
    head = f[np.all(np.isin(f, ids[start:last]), axis=1)]
    assert len(head) == 2*(last-start)-4
    tree = BVHTree.FromPolygons(xyz.tolist(),head.tolist(),all_triangles=True)
    assert not any(a < b and not set(head[a]).intersection(head[b]) for a,b in tree.overlap(tree))
    assert len(faces) <= [50000,20000,5000][lod]
    assert "COLOR_0" in attrs
    px, py = (uv*2048).T
    whiskers = np.flatnonzero((px>=231.9)&(px<=240.1)&(py>=45.9)&(py<=92.1)&(v[:,0]>.9))
    print("Whisker vertices",len(whiskers))
    assert len(whiskers) == [34*36,16*20,0][lod]
    if lod < 2:
        for strand in v[whiskers].reshape([34,16][lod],-1,4,3):
            for ring, sign in [(strand[0], -1), (strand[-1], 1)]:
                center = ring.mean(axis=0)
                point, normal, _, _ = tree.find_nearest(center)
                assert sign * np.dot(center - np.array(point), normal) > 0
    # Front-facing cross sections, with a chord from lip to upper rim.
    for offset in (.026,.030,.034):
        pair = []
        for sign in (-1,1):
            profile = []
            for mm in range(943,983):
                hit = tree.ray_cast((1.3,mm*.001,sign*offset),(-1.,0.,0.))[0]
                assert hit is not None
                profile.append(hit.x*1000.)
            pair.append(max(np.linspace(profile[0],profile[-1],len(profile))-profile))
        assert min(pair)>4.0 and max(pair)<14.0
        print("Lateral offset (m)",offset,"setback (mm)",np.round(pair,3))
