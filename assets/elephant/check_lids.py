"""Check the exported elephant eyelids using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
    path = Path(__file__).resolve().parent / f'elephant-lod{lod}.glb'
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
    u,w=(uv*[1536,1024]).T
    hair=(u<21)&(w>94)&(w<131)
    lid=(u<232)&(w>=139)&(w<178)
    change=read(prim['targets'][0]['POSITION'],3)
    rim=lid & (abs(w-176)<.1) & (abs(u-122)<.1)
    print('central rim travel, mm',change[rim,1]*1000)
    assert rim.sum()==4 and change[rim,1].max()>abs(change[rim,1].min())
    # Sufficient travel at the center does not guarantee full-width coverage.
    for side in [-1,1]:
        tangent=np.array([-.8660254*side,0,.50])
        for direction in [-1,1]:
            edge=lid & (abs(w-176)<.1) & (v[:,2]*side>0) & (change[:,1]*direction>0)
            assert np.ptp(v[edge]@tangent)>.110
        # Compare the upper and lower free margins 37 mm to either
        # side of center in the local plane of each eye, in the open pose.
        heights=[]
        for direction in [-1,1]:
            edge=lid & (abs(w-176)<.1) & (v[:,2]*side>0) & (change[:,1]*direction>0)
            offset=(v[edge]-[1.882,2.556,.557*side])@tangent
            order=offset.argsort()
            heights.append(np.interp([-.037,.037],offset[order],v[edge,1][order]))
        gap=1000*np.abs(heights[0]-heights[1])
        print('open corner separation in mm',side,gap)
        assert gap.max()<.15
    count=[208,76,0][lod]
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
