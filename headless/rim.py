"""Check the exported tiger and wild dog eyelid fur using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for path in sorted(Path('natural/assets').glob('*/*-lod?.glb')):
    if path.name.startswith('elephant'):continue
    lod=int(path.stem[-1])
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
    u,w=(uv*2048).T
    hair=(u<16)&(w>139)&(w<160)
    lid=(u>24)&(u<196)&(w>=138)&(w<168)
    change=read(prim['targets'][0]['POSITION'],3)
    count=[376,148,0][lod]
    strands=faces[hair[faces].all(1)]
    skin=faces[lid[faces].all(1)]
    assert len(strands)==count*10
    if count==0:continue
    for closure in np.linspace(0,1,21):
        points=v+change*closure
        tree=BVHTree.FromPolygons(points.tolist(),skin.tolist(),all_triangles=True)
        hairs=BVHTree.FromPolygons(points.tolist(),strands.tolist(),all_triangles=True)
        hit={i//10 for i,j in hairs.overlap(tree)}
        if len(hit)!=count:print(closure,'misses',count-len(hit))
        assert len(hit)==count
    print(count,'hairs meet the lids at 21 closure weights')
