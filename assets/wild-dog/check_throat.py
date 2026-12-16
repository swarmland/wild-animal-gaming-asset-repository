"""Check the exported wild-dog throat fur using Blender's bundled Python and BVH."""
from pathlib import Path
import json, sys, hashlib, subprocess
import numpy as np
from mathutils.bvhtree import BVHTree

for lod, count in enumerate([550, 150, 0]):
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
    tex=gltf['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    view=gltf['bufferViews'][gltf['images'][gltf['textures'][tex]['source']]['bufferView']]
    offset=end+8+view['byteOffset']
    raw=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=data[offset:offset+view['byteLength']])
    image=np.frombuffer(raw,'u1').reshape(2048,2048,3).astype(float)
    pix=uv*2048
    # Match the torso atlas to the corresponding leg texel across UV splits.
    index = ids.reshape(-1)
    leg = {}
    for i in np.flatnonzero(pix[:,0] < 1350):
        leg.setdefault(index[i], i)
    # Compare the entire shared chest edge, including points between the
    # vertices where a small spot can be repeated on the adjoining leg.
    pair = {}
    for i in np.flatnonzero((pix[:,0]>1540)&(v[:,0]>.24)&(v[:,0]<.55)&(v[:,1]<.61)):
        k = leg.get(index[i])
        if k is not None:
            pair[i]=k
    adjacent = faces[np.isin(faces, list(pair)).sum(1) >= 2]
    lines = sorted({tuple(sorted((a, b))) for tri in adjacent
                    for a, b in zip(tri, np.roll(tri, -1)) if a in pair and b in pair})
    leg_lines = np.array([[pair[a], pair[b]] for a, b in lines])
    edges = {tuple(edge) for edge in np.sort(np.stack(
        [faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2))}
    assert all(tuple(edge) in edges for edge in np.sort(leg_lines))

    def samples_at(lines):
        t = np.linspace(0, 1, 33)[None, :, None]
        xy = pix[lines[:, 0], None]*(1-t) + pix[lines[:, 1], None]*t - .5
        i, j = np.floor(xy).astype(int).transpose(2, 0, 1)
        u, vf = np.moveaxis(xy % 1, 2, 0)[..., None]
        top = (1-u)*image[j, i] + u*image[j, i+1]
        bottom = (1-u)*image[j+1, i] + u*image[j+1, i+1]
        return top*(1-vf) + bottom*vf

    errors = np.abs(samples_at(np.array(lines)) - samples_at(leg_lines)).mean(2)
    print(len(lines), 'chest edges, mean and maximum absolute RGB difference',
          round(errors.mean(), 2), round(errors.max(), 2))
    assert len(lines) == [20, 12, 5][lod] and errors.mean() < 7 and errors.max() < 48
    diff = []
    for i, k in pair.items():
        x, y = pix[[i,k]].astype(int).T
        a, b = image[y,x]
        diff.append(np.abs(a-b).mean())
    print(len(diff),'split points, mean absolute RGB difference',round(np.mean(diff),2))

    assert len(diff) == [22,14,7][lod] and np.mean(diff) < 10
    # Sample the posterior shoulder join separately from the breast.
    shoulder = []
    region = (pix[:,0]>1540)&(v[:,0]>.12)&(v[:,0]<.24)&(v[:,1]<.72)
    for i in np.flatnonzero(region):
        k = leg.get(index[i])
        if k is not None:
            x,y = pix[[i,k]].astype(int).T
            a,b = image[y,x]
            shoulder.append(np.abs(a-b).mean())
    print(len(shoulder), 'posterior shoulder splits, mean absolute RGB difference',
          round(np.mean(shoulder),2))
    assert len(shoulder) == [24,15,8][lod] and np.mean(shoulder) < 6
    if not count:
        continue

    # The first contiguous tetrahedra after the torso are its throat tufts.
    head = np.flatnonzero(np.all(np.isclose(uv*2048,[768,1056],atol=.002),axis=1))[0]
    first = head - 4*count
    locks = np.arange(first,head).reshape(-1,4)
    assert np.array_equal(faces[(faces>=first).all(1)&(faces<head).all(1)][::4],
                          locks[:,[0,2,1]])
    adj=[set() for _ in xyz]
    for a,b,c in f:
        adj[a].update((b,c))
        adj[b].update((a,c))
        adj[c].update((a,b))
    todo=[ids.flatten()[0]]
    body=set()
    while todo:
        k=todo.pop()
        if k not in body:
            body.add(k)
            todo.extend(adj[k]-body)
    torso=faces[np.isin(f[:,0],list(body))]
    # Restrict the BVH to the anterior half of the body.
    torso=torso[(v[torso,0].max(1)>.25)&(v[torso,1].max(1)>.24)]
    vertices=np.unique(np.concatenate([torso.flatten(),locks.flatten()]))
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    tri=np.searchsorted(vertices,torso).tolist()
    indices=np.searchsorted(vertices,locks)
    misses=[]
    for sample in samples:
        pose=sample[len(targets):].reshape(-1,4,3)
        points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
        affine=(pose[skin]*weights[:,:,None,None]).sum(1)
        points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
        tree=BVHTree.FromPolygons(points.tolist(),tri,all_triangles=True)
        root=points[indices[:,:3]].mean(1)
        direction=points[indices[:,3]]-root
        misses.append(sum(tree.ray_cast(a,d,float(r))[0] is None
            for a,d,r in zip(root.tolist(),direction.tolist(),np.linalg.norm(direction,axis=1))))
    print(count,'tufts, misses per pose min/max',min(misses),max(misses),'total',sum(misses))
    assert not any(misses)
