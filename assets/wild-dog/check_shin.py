"""Measure both hind shins using Godot's skin matrices, in side projection."""
from check_hock import Leg, low, high, poses, rings
from soft_shin import before_shin, smooth
import numpy as np


def gap(ref, profile):
    # Project samples from rows 9 through 12 onto all four coarse segments.
    delta = np.diff(profile, axis=2)[:, :, None]
    offset = ref[:, :, 9:13, None] - profile[:, :, None, :-1]
    t = (offset*delta).sum(-1)/(delta*delta).sum(-1)
    return 1000*np.linalg.norm(offset-t.clip(0, 1)[..., None]*delta, axis=-1).min(-1)


# Verify subsequent toe and hock edits, then isolate the original shin change.
before = Leg(before_shin(low, low.read_bytes()))
after = Leg(smooth(Leg(bytearray(before.data))))
dense = Leg(high.read_bytes())
hi, lo = poses(high), poses(low)
changed = (before.v != after.v).any(1)
assert changed.sum() == 56 and (after.w >= 0).all()
assert np.allclose(after.w.sum(1), 1)
for first, base in rings:
    ref = dense.profile(first, 32, 13, hi)
    old, new = [gap(ref, m.profile(base, 14, 5, lo)) for m in (before, after)]
    for clip, part in [('Trot', slice(400)), ('Listen', slice(400, None))]:
        print(base, clip, 'mm peak', old[part].max(), new[part].max(),
              'P95', np.percentile(old[part], 95), np.percentile(new[part], 95))
        assert new[part].max() < 5.2
        assert np.percentile(new[part], 95) < np.percentile(old[part], 95)

tri = after.faces[changed[after.faces].any(1)]
ids, inverse = np.unique(tri, return_inverse=True)
faces = inverse.reshape(-1, 3)


def normals(m):
    assert not any(a[ids].any() for a in m.morph)
    mat = (lo[:, m.j[ids]]*m.w[ids][None, ..., None, None]).sum(2)
    xyz = np.einsum('ik,tikl->til', m.v[ids], mat[..., :3, :])+mat[..., 3, :]
    edges = xyz[:, faces[:, 1:]]-xyz[:, faces[:, :1]]
    return np.cross(edges[:, :, 0], edges[:, :, 1])


a, b = normals(before), normals(after)
u, v = [np.linalg.norm(n, axis=-1) for n in (a, b)]
print('area ratios', (v/u).min(), (v/u).max(), 'normal dot', ((a*b).sum(-1)/(u*v)).min())
assert ((a*b).sum(-1) > 0).all()
