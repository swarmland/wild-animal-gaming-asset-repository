"""Replay the groom and measure outer tuft projection in millimeters."""
from check_hock import Leg, root
from groom_tail import before_groom, groom, tufts
import numpy as np


def lift(mesh, ids):
    p = mesh.v[ids]
    delta = p[:, 3] - p[:, :3].mean(1)
    return (delta*mesh.n[ids[:, 3]]).sum(1)*1000


def normals(mesh, faces):
    a, b, c = mesh.v[faces].transpose(1, 0, 2)
    return np.cross(b-a, c-a)


for lod in range(2):
    path = root/f'wild-dog-lod{lod}.glb'
    before = Leg(before_groom(path, path.read_bytes()))
    after = Leg(groom(Leg(bytearray(before.data)), lod))
    ids = tufts(before, lod)
    changed = (after.v != before.v).any(1)
    assert not changed[ids[:, :3]].any()
    tips = {tuple(p) for p in before.v[ids[:, 3]]}
    assert all(tuple(p) in tips for p in before.v[changed])
    faces = before.faces[changed[before.faces].any(1)]
    a, b = normals(before, faces), normals(after, faces)
    assert ((a*b).sum(1) > 0).all()
    ratio = np.linalg.norm(b, axis=1)/np.linalg.norm(a, axis=1)
    print('LOD', lod, 'edited tips', changed[ids[:, 3]].sum(), 'min area ratio', ratio.min())
    assert ratio.min() > .4
    outer = before.v[ids[:, :3], 0].mean(1) < -.99
    old, new = [lift(m, ids)[outer] for m in (before, after)]
    print('outer tufts', len(old), 'p95 and peak before', np.percentile(old, [95,100]),
          'after', np.percentile(new, [95,100]))
    assert new.max() < 16 and np.percentile(new, 95) < .63*np.percentile(old, 95)
