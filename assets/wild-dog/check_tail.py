"""Verify skinned tail attachment and segment lengths using sample_tail.gd output."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys, json
import numpy as np
directory = Path(sys.argv[sys.argv.index('--') + 1])
for path in sorted(Path(__file__).parent.glob('wild-dog-lod?.glb')):
    d = path.read_bytes()
    end = 20 + int.from_bytes(d[12:16], 'little')
    g = json.loads(d[20:end])

    def arr(i, k):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        return np.frombuffer(d, {5121: 'u1', 5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'] * k, end + 8 + b.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    p = g['meshes'][0]['primitives'][0]
    v = arr(p['attributes']['POSITION'], 3)
    uv = arr(p['attributes']['TEXCOORD_0'], 2)
    f = arr(p['indices'], 1).reshape(-1, 3)
    j = arr(p['attributes']['JOINTS_0'], 4)
    w = arr(p['attributes']['WEIGHTS_0'], 4)
    names = [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
    use = np.flatnonzero(np.array([name.startswith('tail') for name in names])[j[:, 0]])
    use = np.sort(use[np.unique(v[use], axis=0, return_index=True)[1]])
    poses = np.fromfile(directory / (path.stem + '.pose'), '<f4').reshape(120, -1, 4, 3)
    print(path, len(use), v[use].min(0), v[use].max(0), np.unique(v[use, 0]).size)
    lod = int(Path(path).stem[-1])
    count = [1550, 590, 0][lod]
    core = [304, 143, 49][lod]
    assert len(use) == core + 4 * count
    assert all((np.all(arr(t['POSITION'], 3)[use] == 0) for t in p['targets']))
    assert np.allclose(w[use].sum(1), 1.0)
    X = v[use]
    A = (poses[:, j[use]] * w[use][None, :, :, None, None]).sum(2)
    P = np.einsum('ij,tijk->tik', X, A[:, :, :3, :]) + A[:, :, 3, :]
    width = [16, 11, 7][int(Path(path).stem[-1])]
    # Weld UV splits before reconstructing the closed tail surface.
    ids = np.full(len(v), -1)
    lookup = {tuple(v[i]): k for k, i in enumerate(use)}
    for index in np.flatnonzero(np.array([name.startswith('tail') for name in names])[j[:, 0]]):
        ids[index] = lookup[tuple(v[index])]
    original = ids[f]
    shaft = original[(original.min(1) >= 0) & (original.max(1) < core)]
    assert len(shaft) == core * 2 - 4
    if count:
        # Test each tapered tuft from its buried root to its tip.
        for phase, pts in enumerate(P):
            surface = BVHTree.FromPolygons(pts[:core].tolist(), shaft.tolist(), all_triangles=True)
            locks = pts[core:].reshape(count, 4, 3)
            roots = locks[:, :3].mean(1)
            direction = locks[:, 3] - roots
            misses = sum((surface.ray_cast(a, d, float(b))[0] is None for a, d, b in zip(roots.tolist(), direction.tolist(), np.linalg.norm(direction, axis=1))))
            if misses:
                print('misses', phase, misses)
            assert misses == 0
        print(count, 'tufts intersect tail in all 120 poses')
    P = P[:, :core]
    X = X[:core]
    C = P.reshape(len(P), -1, width, 3).mean(2)
    rest = X.reshape(-1, width, 3).mean(1)
    assert np.all(np.diff(rest[:, 0]) < 0)
    for part in [C[:60], C[60:]]:
        stretch = np.linalg.norm(np.diff(part, axis=1), axis=2) / np.linalg.norm(np.diff(rest, axis=0), axis=1)
        print('length ratio', np.round(np.percentile(stretch, [0, 5, 95, 100]), 4), 'tip range', part[:, -1].min(0), part[:, -1].max(0))
        assert stretch.min() > 0.985 and stretch.max() < 1.015
