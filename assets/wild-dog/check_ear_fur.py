"""Check the exported wild-dog ear fringe using Blender's bundled Python and BVH."""
from pathlib import Path
import json, sys, hashlib
import numpy as np
from mathutils.bvhtree import BVHTree

for lod, count in enumerate([320, 100, 0]):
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
    pix=uv*2048
    patch=(pix[:,0]>=1247)&(pix[:,0]<=1521)&(pix[:,1]<490)&(v[:,1]>.82)
    ear=faces[patch[faces].all(1)]
    degree=np.bincount(ids.reshape(-1)[ear].flatten(),minlength=len(xyz))
    bases=ear[(degree[ids.reshape(-1)[ear]]==3).all(1)]
    starts=np.unique(bases).reshape(-1,4)
    assert len(starts)==count
    if not count:
        continue
    assert np.all(np.diff(starts,axis=1)==1)
    locks=starts
    shell=ear[~np.isin(ear,starts).any(1)]
    assert len(shell)>300
    vertices=np.unique(np.concatenate([shell.flatten(),locks.flatten()]))
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    tri=np.searchsorted(vertices,shell).tolist()
    indices=np.searchsorted(vertices,locks)
    misses=[]
    exposed=[]
    for sample in samples:
        pose=sample[len(targets):].reshape(-1,4,3)
        points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
        affine=(pose[skin]*weights[:,:,None,None]).sum(1)
        points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
        tree=BVHTree.FromPolygons(points.tolist(),tri,all_triangles=True)
        root=points[indices[:,:3]].mean(1)
        direction=points[indices[:,3]]-root
        lengths=np.linalg.norm(direction,axis=1)
        misses.append(0)
        for a,d,r in zip(root.tolist(),direction.tolist(),lengths):
            hit,normal,_,distance=tree.ray_cast(a,d,float(r))
            if hit is None or np.dot(normal,d)<=0:
                misses[-1]+=1
            else:
                exposed.append((r-distance)*1000)
    print("exposed length in mm, min/median/max",np.percentile(exposed,[0,50,100]))
    print(count,'tufts, misses per pose min/max',min(misses),max(misses),'total',sum(misses))
    assert not any(misses)
