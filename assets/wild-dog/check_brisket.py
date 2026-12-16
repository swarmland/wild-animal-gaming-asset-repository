"""Check the LOD2 brisket on the Godot poses from sample_throat.gd."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import json, sys, hashlib
import numpy as np

def check(lod):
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
    faces = read(prim['indices'], 1).reshape(-1, 3)

    # Locate cross sections by UV so both the earlier and current meshes work.
    u, w = read(attrs['TEXCOORD_0'], 2).T*2048
    rows = []
    sections = []
    for station in [964.2,1200.2,1412.6,1566.0]:
        ids = np.flatnonzero((abs(u-1792)<31.2)&(abs(w-station)<.1))
        ids = ids[np.argsort(u[ids])]
        if lod == 2:
            assert len(ids) == (7 if len(faces) in (4990, 4998) else 3)
        sections.append(ids)
        mid = len(ids)//2
        rows.append(ids[mid-1:mid+2])

    # Weld the duplicate points on UV seams before extracting the body.
    _, first, group = np.unique(v, axis=0, return_index=True, return_inverse=True)
    welded = group.flatten()[faces]
    neighbors = [set() for _ in first]
    for tri in welded:
        for i in tri:
            neighbors[i].update(tri)
    seen = set()
    stack = [int(group.flatten()[rows[0][1]])]
    while stack:
        i = stack.pop()
        if i not in seen:
            seen.add(i)
            stack.extend(neighbors[i]-seen)
    vertices = np.array(sorted(seen))
    tris = np.searchsorted(vertices, welded[np.isin(welded[:,0],vertices)])
    rows = np.searchsorted(vertices,group.flatten()[np.array(rows)])
    sections = [np.searchsorted(vertices, group.flatten()[r]) for r in sections]
    vertices = first[vertices]
    # Each body edge has two incident triangles with opposite winding.
    edges = np.stack((tris, np.roll(tris, -1, axis=1)), axis=-1).reshape(-1,2)
    directed = set(map(tuple, edges))
    assert len(directed) == len(edges)
    assert all((b,a) in directed for a,b in directed)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        digest=file.readline().strip().decode()
        assert digest==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()


    heights = []
    angles = []
    collisions = []
    triangles = tris.tolist()
    sets = [set(tri) for tri in triangles]
    for sample in samples:
        pose = sample[len(targets):].reshape(-1,4,3).astype(float)
        affine = (pose[skin]*weights[:,:,None,None]).sum(1)
        w = sample[:len(targets)].copy()
        base = v[vertices].astype(float) + np.einsum('i,ijk->jk',w,targets)
        points = np.einsum('ij,ijk->ik',base,affine[:,:3])+affine[:,3]
        # Compare 23 heights relative to the lateral position of the
        # midline at each station. Disallow extrapolation and folds.
        profile = []
        for row in sections:
            z = points[row,2] - points[row[len(row)//2],2]
            assert (np.diff(z)>0).all() and z[0] <= -.011 and z[-1] >= .011
            profile.append(np.interp(np.linspace(-.011,.011,23),z,points[row,1]))
        heights.append(profile)
        if lod != 2:
            continue
        tree = BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
        collisions.append(sum(1 for i,j in tree.overlap(tree)
                              if i<j and sets[i].isdisjoint(sets[j])))
        # Turn between adjacent segments in a frontal projection.
        segments = np.diff(points[rows][:,:,1:],axis=1)
        segments /= np.linalg.norm(segments,axis=2,keepdims=True)
        cosines = (segments[:,0]*segments[:,1]).sum(1)
        angles.append(np.degrees(np.arccos(np.clip(cosines,-1,1))))
    if lod != 2:
        return np.array(heights)
    print(len(tris),'body triangles, total nonadjacent intersections',sum(collisions))
    assert not any(collisions)
    for clip, values in [('Trot',angles[:60]),('Listen',angles[60:])]:
        print(clip,'median turn at each station in degrees',np.median(values,axis=0).round(2),
              'max',np.max(values,axis=0).round(2))
        assert np.isfinite(values).all()
        if len(faces) in (4990, 4998):
            assert np.max(values) < (23 if clip == 'Trot' else 16)
    return np.array(heights)


if __name__ == '__main__':
    reference = check(0)
    for level in (1,2):
        diff = 1000*(check(level)-reference)
        rms = np.sqrt(np.mean(diff**2))
        print('LOD', level, 'RMS vertical difference from LOD0 in mm',
              round(rms,2), 'by section', np.sqrt(np.mean(diff**2,axis=(0,2))).round(2))
