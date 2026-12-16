"""Bound the short coat's ground clearance at sampled Godot poses."""
from check_hock import Leg, root, poses
from pathlib import Path
import sys
import numpy as np


def smooth(lo, hi, value):
    t = ((value-lo)/(hi-lo)).clip(0, 1)
    return t*t*(3-2*t)


for level in range(3):
    path = root/f'wild-dog-lod{level}.glb'
    m = Leg(path.read_bytes())
    matrices = poses(path)
    with (Path(sys.argv[1])/(path.stem+'.paws')).open('rb') as stream:
        stream.readline()
        weights = np.fromfile(stream, '<f4').reshape(800, -1)[:, :-264]
    u, v = (m.uv*2048).T
    y = m.v[:, 1]
    claw = (u>1135)&(u<1210)&(v>330)&(v<410)&(y<.06)
    mask = smooth(.006, .016, y)*(1-smooth(.176, .315, y))
    mask[claw] = 0
    assert claw.any() and not mask[claw | (y<=.006)].any()
    ids = np.flatnonzero(mask)
    x, h, z = m.v[ids].T
    assert (abs(x)>.10).all() and (abs(z)>.025).all()
    assert len(set(zip(np.sign(x), np.sign(z)))) == 4
    # Below 176 mm the ankle fully overrides the joint comb wherever
    # the latter is active. The upper blend uses a loose
    # 16 mm bound for the full shell including its tangent offset.
    target = .18+.23*smooth(.04, .095, h)
    length = .008*mask[ids]*(1+(target-1)*mask[ids])
    radius = np.where(h<.176, length*np.hypot(1, 1.06*1.20), .016)
    delta = np.array(m.morph)[:, ids]
    for start in (0, 400):
        clearance = []
        for t in range(start, start+400, 20):
            section = slice(t, t+20)
            points = m.v[ids]+np.einsum('tk,kij->tij', weights[section], delta)
            vertical = matrices[section, :, :, 1][:, m.j[ids]]
            rows = (vertical*m.w[ids][None, :, :, None]).sum(2)
            height = (points*rows[:, :, :3]).sum(2)+rows[:, :, 3]
            clearance.append((height-radius).min())
        print(level, len(ids), start, 'clearance mm', min(clearance)*1000)
        assert min(clearance)>0
