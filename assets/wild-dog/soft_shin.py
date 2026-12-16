"""Align the coarse hind shins with the detailed shell in both behaviors."""
import subprocess


def smooth(model):
    for base in (1622, 1878):
        lower = slice(base+42, base+56)
        upper = slice(base+56, base+70)
        # Slot order switches between rings. Remove torso influence below
        # the calf, then blend it back in near the thigh as on LOD0.
        assert (model.j[lower, 2] == 1).all() and (model.j[upper, 1] == 1).all()
        model.w[lower] = [.855, .145, 0, 0]
        model.w[upper] = [.55, .11, .34, 0]
        model.v[lower, 0] += .003
        model.v[upper, 0] += .011
    return model.data


def before_shin(path, data):
    from check_hock import Leg, low
    if path.name != low.name:
        from groom_tail import before_groom
        return before_groom(path, data)
    from round_hock import before_round
    data = before_round(path, data)
    old = subprocess.check_output(['git', 'show', 'e4409db:assets/wild-dog/'+path.name],
                                  cwd=path.resolve().parent)
    from toe_fit import fit
    from check_hock import high
    import numpy as np
    model = Leg(smooth(Leg(bytearray(old))))
    fit(model, Leg(high.read_bytes()))
    current = Leg(data)
    for a,b in [(model.v,current.v),(model.n,current.n)]:
        assert np.allclose(a,b,rtol=0,atol=2e-6)
        a[:] = b
    assert model.data == data
    return old
