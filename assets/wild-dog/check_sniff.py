"""Check the exported nose motion using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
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
    start = np.flatnonzero(np.all(np.isclose(uv*2048, [768,1056], atol=.002),axis=1))[0]
    last = start + [104*61,64*37,32*21][lod]
    ids = ids.flatten()
    head = f[np.all(np.isin(f, ids[start:last]), axis=1)]
    assert len(head) == 2*(last-start)-4
    names = gltf['meshes'][0]['extras']['targetNames']
    sniff = prim['targets'][names.index('Sniff')]
    delta = read(sniff['POSITION'], 3)
    moved = np.flatnonzero(np.any(delta,axis=1))
    assert len(moved) and moved.min() >= start and moved.max() < last
    assert np.all(v[moved,0] > v[start:last,0].max() - .087)
    assert np.isfinite(read(sniff['NORMAL'], 3)).all()
    change = np.zeros_like(xyz)
    change[ids[moved]] = delta[moved]
    # Include neighboring faces in the contact test.
    active = np.any(np.isin(head,ids[moved]),axis=1)
    patch = head[xyz[head,0].max(axis=1) > .72]
    # Whisker shafts share a small strip on the texture atlas.
    px, py = (uv*2048).T
    whiskers = np.flatnonzero((px>=231.9)&(px<=240.1)&(py>=45.9)&(py<=92.1)&(v[:,0]>.72))
    assert len(whiskers) == [648,160,0][lod]
    roots = []
    if lod < 2:
        roots = whiskers.reshape([18,8][lod],-1)[:,:4]
        for target in prim['targets']:
            assert not np.any(read(target['POSITION'],3)[roots])
        roots = v[roots].mean(1)
    def area(points):
        a,b,c = points[head[active]].transpose(1,0,2)
        return np.cross(b-a,c-a)
    rest = area(xyz)
    low = 1.
    depths = []
    asymmetry = []
    for weight in np.linspace(0.,1.,21):
        points = xyz + weight*change
        ratios = (area(points)*rest).sum(1)/(rest*rest).sum(1)
        low = min(low,ratios.min())
        tree = BVHTree.FromPolygons(points.tolist(),patch.tolist(),all_triangles=True)
        # Trace the outer wing in the head frame. Compare the deepest
        # point with a chord between the upper and lower edges of the rim.
        pair = []
        for side in (-1,1):
            contour = []
            for mm in range(722,754):
                hit = tree.ray_cast((1.,mm*.001,side*(.034+.003*weight)),(-1.,0.,0.))[0]
                assert hit is not None
                contour.append(hit.x*1000)
            pair.append(max(np.linspace(contour[0],contour[-1],len(contour))-contour))
        asymmetry.append(abs(pair[0]-pair[1]))
        depths.append(min(pair))
        for root in roots:
            near, normal, _, _ = tree.find_nearest(root)
            assert np.dot(root-np.array(near),normal) < 0
        assert not any(a < b and not set(patch[a]).intersection(patch[b]) for a,b in tree.overlap(tree))
    print('outer wing relief mm',min(depths),max(depths),"max difference",max(asymmetry))
    # Coarser lofts have fewer samples across the folded edge.
    assert min(depths) > [3., .7, 1.3][lod]
    assert max(asymmetry) < .75
    print('nasal vertices',len(moved),'max mm',np.linalg.norm(change,axis=1).max()*1000,'min projected area ratio',low)
    assert low > .80 and .003 < np.linalg.norm(change,axis=1).max() < .005
