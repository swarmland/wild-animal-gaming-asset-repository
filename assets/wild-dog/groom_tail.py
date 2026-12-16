"""Lay the long outer tail tufts closer to the shaft without moving their roots."""
import subprocess
import numpy as np
from check_hock import Leg


def tufts(mesh, lod):
    ids = np.flatnonzero(mesh.j[:, 0] >= 17)
    unique = np.unique(mesh.v[ids], axis=0, return_index=True)[1]
    ids = np.sort(ids[unique])[[304, 143][lod]:].reshape(-1, 4)
    assert len(ids) == [1550, 590][lod]
    assert (mesh.n[ids] == mesh.n[ids[:, :1]]).all()
    return ids


def groom(mesh, lod):
    ids = tufts(mesh, lod)
    tips = ids[:, 3]
    roots = mesh.v[ids[:, :3]].astype(float).mean(1)
    normal = mesh.n[tips].astype(float)
    delta = mesh.v[tips] - roots
    lift = (delta*normal).sum(1, keepdims=True)
    tangent = delta - lift*normal
    # Blend through the dark band. Keep the short inner locks and
    # compress only the excess projection above the buried root.
    weight = ((-roots[:, :1]-.75)/.24).clip(0, 1)
    weight = weight*weight*(3-2*weight)
    excess = np.maximum(0, lift-.007)
    new_lift = lift - .65*weight*excess
    end = roots + new_lift*normal + tangent*(1-.20*weight)
    moved = (weight[:, 0] > 0) & (np.linalg.norm(end-mesh.v[tips], axis=1) > 1e-6)
    # The same position may appear more than once at UV cuts.
    lookup = {tuple(p): q for p, q in zip(mesh.v[tips[moved]], end[moved])}
    for i in np.flatnonzero(mesh.j[:, 0] >= 17):
        point = lookup.get(tuple(mesh.v[i]))
        if point is not None:
            mesh.v[i] = point
    return mesh.data


def baseline_coat(path):
    return subprocess.check_output(['git', 'show', '9d78465:assets/wild-dog/'+path.name],
                                   cwd=path.resolve().parent)


def before_groom(path, data):
    lod = int(path.stem[-1])
    old = baseline_coat(path)
    from center_iris import center
    from groom_chin import groom as chin
    from steady_head import before_pitch
    result = groom(Leg(bytearray(old)), lod)
    assert chin(center(result,lod),lod) == before_pitch(path,data)
    return old
