"""Check the exported elephant eyelids using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np

for lod in range(3):
    path = Path('natural/assets/elephant') / f'elephant-lod{lod}.glb'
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
    u,w=(uv*[1536,1024]).T
    hair=(u<21)&(w>94)&(w<131)
    lid=(u<232)&(w>=139)&(w<178)
    eye=(u<230)&(u>22)&(w<137)&(v[:,1]>2.4)
    change=read(prim['targets'][0]['POSITION'],3)
    from mathutils.bvhtree import BVHTree
    lid&=np.arange(len(v))<=np.flatnonzero(lid)[[828,540,396][lod]-1]
    row=np.zeros(len(v),int)
    row[lid]=np.arange(lid.sum())%9
    ring=np.zeros(len(v),int)
    ring[eye]=np.arange(eye.sum())%264//24
    lens=faces[(eye&(ring<=8))[faces].all(1)&(np.ptp(ring[faces],axis=1)==1)]
    skin=faces[(lid&(row<=4))[faces].all(1)&(np.ptp(row[faces],axis=1)==1)]
    def tree(tr,points):
        use,idx=np.unique(tr,return_inverse=True)
        return BVHTree.FromPolygons(points[use].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
    ball=tree(lens,v)
    hits=[]
    for t in np.linspace(0,1,101):
        pairs=tree(skin,v+change*t).overlap(ball)
        if pairs:
            hits.append(t)
            if len(hits)==1 or t in [.5,1.]:
                ids=skin[np.array(pairs)[:,0]]
                print(t,len(pairs),np.unique(row[ids]),np.unique(u[ids]).round(1),np.unique(np.sign(change[ids,1])))
    print(lod,len(lens),len(skin),len(hits))
