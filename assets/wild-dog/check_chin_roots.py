"""Test the four extreme combinations of sway and the neutral pose at five sniff weights."""
from pathlib import Path
import sys
import subprocess
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_hock import Leg

for lod in [0, 1]:
    path = Path(f'assets/wild-dog/wild-dog-lod{lod}.glb')
    mesh = Leg(path.read_bytes())
    old = Leg(subprocess.check_output(['git', 'show', '6be0893:' + str(path)]))
    start = np.flatnonzero(np.all(np.isclose(mesh.uv * 2048, [768,1056], atol=.002),axis=1))[0]
    stop = start + [104*61,64*37][lod]
    _, ids = np.unique(mesh.v, axis=0, return_inverse=True)
    head = mesh.faces[np.isin(ids.flatten()[mesh.faces], ids.flatten()[start:stop]).all(1)]
    assert len(head)==2*(stop-start)-4
    u, v = mesh.uv.T * 2048
    col = abs(u - 768) / 46.3125
    grids = col[:, None] * [3.25, 2.]
    skin = abs(grids - np.rint(grids)).min(1) < .00005
    active = skin & (v > 1056) & (v < 1167) & (col < 8.2)
    assert active.sum() == [742, 264][lod]
    adjacent = mesh.faces[active[mesh.faces].any(1)]
    assert np.isin(ids.flatten()[adjacent], ids.flatten()[start:stop]).all()
    base = [13234,4394][lod] + 4*np.arange([348,88][lod])[:,None] + np.arange(3)
    tips = base[:,0]+3
    roots = mesh.v[base].mean(1)
    assert np.max(abs(roots-old.v[base].mean(1))) < .000001
    for m in [old, mesh]:
        print(lod, "median length mm", np.median(np.linalg.norm(m.v[tips]-roots,axis=1))*1000)
    a,b,c = mesh.v[base].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    rest = (normal*(mesh.v[tips]-a)).sum(1)
    assert np.all(rest>0)
    for sniff in np.linspace(0.,1.,5):
        points = mesh.v + sniff*mesh.morph[7]
        tree = BVHTree.FromPolygons(points.tolist(),head.tolist(),all_triangles=True)
        for turn,bob in [(0,0),(1,3),(1,4),(2,3),(2,4)]:
            ends = points[tips]+mesh.morph[turn][tips]+mesh.morph[bob][tips]
            assert np.min((normal*(ends-a)).sum(1)/rest) > .35
            missing = []
            for i,(root,tip) in enumerate(zip(roots,ends)):
                length = np.linalg.norm(tip-root)
                if tree.ray_cast(root, (tip-root)/length, length)[0] is None:
                    missing.append(i)
            if missing:
                print(lod, sniff, turn, bob, 'missed', missing)
                raise ValueError('detached centerline')
    print(lod, len(tips), 'tufts passed 25 pose combinations')
