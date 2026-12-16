"""Distribute the LOD2 bend over two adjacent ring edges."""
import subprocess
import numpy as np


def round_hock(mesh):
    front = .5 + .5*np.cos(np.arange(14)*np.pi/7)
    for base in (1622, 1878):
        lower = slice(base+14, base+28)
        upper = slice(base+28, base+42)
        mesh.v[lower, 0] += (.5*front-.75)*.001
        mesh.v[lower, 1] -= .00375
        mesh.v[upper, 0] -= (front+2.5)*.001
        mesh.v[upper, 1] -= .001
        # The first slot is the thigh in the lower ring and shin in the upper.
        mesh.w[lower, :2] = [.130, .870]
        mesh.w[upper, :2] = [.835, .165]
    return mesh.data


def before_round(path, data):
    from fit_brush import before_brush
    data = before_brush(path, data)
    from check_hock import Leg
    old = subprocess.check_output(['git', 'show', '44974ae:assets/wild-dog/'+path.name],
                                  cwd=path.resolve().parent)
    trial = Leg(round_hock(Leg(bytearray(old))))
    from center_iris import center
    center(trial.data, 2)
    current = Leg(data)
    assert np.allclose(trial.v, current.v, rtol=0, atol=1.e-7)
    trial.v[:] = current.v
    assert trial.data == data
    return old
