"""Check the exported elephant feet using Blender's bundled Python and BVH."""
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
    # The nail UV island identifies the separate shells. Ensure they enter
    # the foot in the rigid region, well below the ankle morphs.
    u, w = (uv*[1536,1024]).T
    for front,bottom in [(True,238),(False,490)]:
        patch=(u>=725.9)&(u<=974.1)&(v[:,1]<.55)&((v[:,0]>0)==front)
        assert np.any(patch) and w[patch].min()>=bottom-202 and w[patch].max()<=bottom
    nail = (u>1065) & (u<1276) & (w<99)
    plates = faces[nail[faces].all(1)]
    body = faces[(~nail[faces]).all(1) & (v[faces,1].max(1)<.145)]
    tree = BVHTree.FromPolygons(v.tolist(),body.tolist(),all_triangles=True)
    size = [22*7,16*5,10*4][lod]*2-4
    assert len(plates)==14*size
    other=[]
    for part in plates.reshape(14,size,3):
        plate = BVHTree.FromPolygons(v.tolist(),part.tolist(),all_triangles=True)
        hits=plate.overlap(tree)
        assert hits
        assert not any(plate.overlap(existing) for existing in other)
        other.append(plate)
        # A closed plate must be oriented outward and embedded in its
        # own foot. A touch against a different component is insufficient.
        a,b,c=v[part].astype(float).transpose(1,0,2)
        assert (a*np.cross(b,c)).sum()>0
        ids_plate=np.unique(part)
        contacts=np.unique(body[[k for _,k in hits]])
        joints=read(attrs['JOINTS_0'],4)
        assert len(np.unique(joints[np.r_[ids_plate,contacts],0]))==1
        # Confirm that an exposed patch exists beyond the skin.
        center=v[ids_plate].mean(0)
        origin=np.array([1.005 if center[0]>0 else -1.175,center[1],np.sign(center[2])*.50])
        direction=center-origin
        direction/=np.linalg.norm(direction)
        start=origin+direction*.49
        exposed=plate.ray_cast(start.tolist(),(-direction).tolist(),.35)[3]
        pad=tree.ray_cast(start.tolist(),(-direction).tolist(),.35)[3]
        assert pad is not None and exposed is not None and .002 < pad-exposed < .026

        assert not any(not set(part[i]).intersection(part[j]) for i,j in plate.overlap(plate))
    print('14 plates intersect rigid pads')
    delta = np.array([read(t['POSITION'],3) for t in prim['targets'][1:9]])
    assert len(delta)==8 and not delta[:,v[:,1]<=.145].any()
    # Check the actual joint influences on each overlapping component.
    joints=read(attrs['JOINTS_0'],4)
    weight=read(attrs['WEIGHTS_0'],4)
    ix=np.unique(np.concatenate([plates,body]))
    assert np.all(weight[ix,0]>.99999)
    names=[gltf['nodes'][b]['name'] for b in gltf['skins'][0]['joints']]
    assert all(names[i].endswith('foot') for i in np.unique(joints[ix,0]))
    for k in range(4):
        outer,inner=delta[2*k:2*k+2]
        assert np.max(np.abs(outer-inner))>.005
        order=ids.flatten().argsort()
        equal=np.diff(np.sort(ids.flatten()))==0
        for target in [outer,inner]:
            assert np.allclose(target[order][:-1][equal],target[order][1:][equal])
    # No face should reverse as the loaded side changes.
    subset=faces[np.any(np.any(delta!=0,axis=(0,2))[faces],axis=1)]
    def normals(x):
        a,b,c=x[subset].transpose(1,0,2)
        return np.cross(b-a,c-a)
    rest=normals(v)
    for a in np.linspace(0,1,17):
        movement=delta[::2].sum(0)*a+delta[1::2].sum(0)*(1-a)
        assert np.all(np.sum(normals(v+movement)*rest,axis=1)>0)
    print('max single-target displacement mm',np.linalg.norm(delta,axis=2).max()*1000)
