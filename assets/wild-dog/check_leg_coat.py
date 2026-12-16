"""Compare fur coverage in the bind mesh at the leg and tail transitions."""
from check_hock import Leg, root
import numpy as np


def smooth(a, b, value):
    t = ((value-a)/(b-a)).clip(0, 1)
    return t*t*(3-2*t)


for lod in range(3):
    mesh = Leg((root/f'wild-dog-lod{lod}.glb').read_bytes())
    x, y, z = mesh.v.T
    tail = ((mesh.w > 0) & (mesh.j >= 17)).any(1)
    flank = smooth(-.56, -.43, x)*(1-smooth(.39, .51, x))
    flank *= smooth(.27, .475, y)*smooth(.054, .109, abs(z))
    ankle = smooth(.006, .016, y)*(1-smooth(.176, .315, y))
    joint = (~tail)*smooth(.133, .206, y)*(1-smooth(.385, .538, y))
    joint *= smooth(.126, .212, abs(x))*smooth(.016, .053, abs(z))
    brush = tail*smooth(-.732, -.608, x)*(1-smooth(-.542, -.466, x))
    old = np.maximum(flank, ankle)
    new = np.maximum(old, joint)
    area = (y >= .21) & (y <= .345)
    print(lod, 'joint vertices', area.sum(), 'low coverage before and after',
          (old[area] < .5).sum(), (new[area] < .5).sum(), 'minimum', new[area].min())
    print('tail root', (brush > .5).sum(), 'of', tail.sum())
    assert not np.any(joint[tail | (y <= .133) | (abs(x) <= .126)])
    assert not np.any(brush[~tail | (x <= -.732)])
    for a in [-1, 1]:
        for b in [-1, 1]:
            leg = area & (x*a > 0) & (z*b > 0)
            assert leg.any() and (old[leg] < .5).any()
            assert new[leg].min() > .85
    assert (brush > .5).any()
    cap = tail*(1-smooth(-1.048, -.955, x))*smooth(-1.118, -1.087, x)
    print('tip vertices', (cap > .5).sum())
    assert not cap[~tail | (x <= -1.118) | (x >= -.955)].any()
    assert (cap > .5).any()
