"""Check the exported tiger and wild dog eyelid fur using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for path in sorted(Path(__file__).parent.glob('*-lod?.glb')):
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
    dog=path.name.startswith('wild-dog')
    center=.0778 if dog else .084
    radius=.019 if dog else .021
    for side in [-1,1]:
        elevations=[]
        for sign in [-1,1]:
            mask=lid & (abs(w-166)<.05) & (v[:,2]*side>0) & (sign*change[:,1]>0)
            t=(v[mask,2]-side*center)/radius
            order=t.argsort()
            assert min(t)<-1 and max(t)>1
            elevations.append(np.interp([-.95,.95],t[order],v[mask,1][order]))
        mm=1000*np.abs(elevations[1]-elevations[0])
        print('margin separation in mm',side,mm)
        assert mm.max()<.12
    # Near the rim, a central iris mask alone cannot detect exposure.
    # Trace from the center of each eye triangle toward six camera positions.
    from mathutils import Vector
    target=(u<210)&(w<135)&(v[:,0]>(.65 if dog else .9))
    lens=target[faces].all(1)
    assert lens.sum()==[1000,496,192 if dog else 312][lod],lens.sum()
    for amount in [0.,1.]:
        points=v+amount*change
        solid=BVHTree.FromPolygons(points.tolist(),faces[~lens].tolist(),all_triangles=True)
        visible=[]
        samples=points[faces[lens]].mean(1)
        for side in [-1,1]:
            eye=samples[side*samples[:,2]>0]
            for angle in [0.,.65,1.18]:
                ray=Vector((np.cos(angle),.02,side*np.sin(angle))).normalized()
                visible.append(sum(solid.ray_cast(Vector(xyz),ray,.15)[0] is None for xyz in eye))
        print('visible eye triangle centers',amount,visible)
        assert min(visible)>0 if amount==0 else max(visible)==0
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
