"""Distribute a fraction of swing flexion along the dog’s lower hind leg."""
import subprocess
import numpy as np


def flex(model, strength=.145):
    x, y, z = model.v.T
    for upper in (11, 14):
        lower = upper + 1
        # At stance the two transforms coincide. During recovery the upper
        # leg draws the hock up and back without rotating the toes.
        lo = (model.j == lower)
        hi = (model.j == upper)
        shin = (model.w * lo).sum(1)
        thigh = (model.w * hi).sum(1)
        t = np.clip((y-.082)/.134,0,1)
        target = strength*t*t*(3.-2.*t)
        # Two coarse rings span the whole bend. Fit their travel against
        # the denser side profile, tapering into the first thigh ring.
        if len(model.faces) == 4998:
            target = np.where((y>.19) & (y<.25),.155,np.minimum(target,.13))
        take = np.maximum(0.,target-thigh)
        ids = np.flatnonzero((x<-.24)&(y<.32)&(shin>.6)&(take>0.))
        assert np.all(shin[ids]>take[ids])
        slots = np.where(hi[ids].any(1), hi[ids].argmax(1), model.w[ids].argmin(1))
        assert np.all(model.w[ids,slots]==thigh[ids])
        model.j[ids,slots] = upper
        model.w[ids,slots] += take[ids]
        model.w[ids,lo[ids].argmax(1)] -= take[ids]
    return model.data


def original(path):
    return subprocess.check_output(['git','show','ebad3bc:assets/wild-dog/'+path.name],cwd=path.resolve().parent)
