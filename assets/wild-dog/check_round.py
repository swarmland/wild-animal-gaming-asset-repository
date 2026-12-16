"""Check the coarse hind leg against the same Godot poses on the dense mesh."""
from check_hock import Leg, high, low, measure, poses, rings
from round_hock import before_round
from fit_brush import before_brush
import numpy as np

after = Leg(before_brush(low, low.read_bytes()))
before = Leg(before_round(low, low.read_bytes()))
dense = Leg(high.read_bytes())
hi, lo = poses(high), poses(low)
changed = (after.v != before.v).any(1)
assert changed.sum() == 56 and np.all(after.v[changed,1] > .2)
assert np.all(after.w >= 0) and np.allclose(after.w.sum(1),1)
for first, base in rings:
    ref = dense.profile(first,32,13,hi)
    for clip, part in [('Trot',slice(400)), ('Listen',slice(400,None))]:
        scores = []
        for m in (before, after):
            outline = m.profile(base,14,5,lo)
            error, angle = measure(ref[part],outline[part])
            # Include the longer segment leading up from the ankle.
            samples = np.concatenate([ref[:,:,:4],ref[:,:,1:6]],axis=2)
            lower, _ = measure(samples[part],outline[part])
            scores.append([angle.max(),error.max(),np.sqrt(np.mean(error**2)),lower.max()])
        print(base,clip,'peak degrees, peak and RMS mm, lower peak mm',np.round(scores,3))
        assert scores[1][0] < scores[0][0] and scores[1][1] < 3
        assert scores[1][2] < scores[0][2]

tri = after.faces[changed[after.faces].any(1)]
ids, inverse = np.unique(tri,return_inverse=True)
faces = inverse.reshape(-1,3)


def normals(m):
    assert not any(a[ids].any() for a in m.morph)
    mat = (lo[:,m.j[ids]]*m.w[ids][None,...,None,None]).sum(2)
    xyz = np.einsum('ik,tikl->til',m.v[ids],mat[...,:3,:])+mat[...,3,:]
    edge = xyz[:,faces[:,1:]]-xyz[:,faces[:,:1]]
    return np.cross(edge[:,:,0],edge[:,:,1])


a,b = normals(before), normals(after)
u,v = [np.linalg.norm(x,axis=-1) for x in (a,b)]
print('area ratio range', (v/u).min(), (v/u).max(), 'minimum normal dot', ((a*b).sum(-1)/(u*v)).min())
assert ((a*b).sum(-1)>0).all()
