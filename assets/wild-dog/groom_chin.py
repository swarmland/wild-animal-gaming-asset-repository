"""Shorten the exposed portions of wild dog chin tufts in the two furred meshes."""
from pathlib import Path
import subprocess
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_hock import Leg


def groom(data, lod):
    if lod == 2:
        return data
    mesh = Leg(data)
    first = [13234, 4394][lod]
    count = [348, 88][lod]
    base = first + 4 * np.arange(count)[:, None] + np.arange(3)
    tips = base[:, 0] + 3
    centers = mesh.v[base].mean(1)
    assert centers[:, 1].max() < .71
    assert np.all(mesh.v[tips, 1] < centers[:, 1])
    assert all(not np.any(delta[base]) for delta in mesh.morph)
    # Retain the embedded length and shorten the exposed hair. Avoid
    # recessing shallow tufts by keeping at least 2.3 mm along the normal.
    shafts = mesh.v[tips] - centers
    depth = (shafts * mesh.n[base[:, 0]]).sum(1)
    scale = np.clip(np.maximum(.43 + .0011 / depth, .0023 / depth), .52, 1.)
    mesh.v[base] = centers[:, None] + .56 * (mesh.v[base] - centers[:, None])
    mesh.v[tips] = centers + scale[:, None] * shafts
    for delta in mesh.morph:
        delta[tips] *= scale[:, None]
    return data


if __name__ == '__main__':
    for level in range(3):
        path = Path(f'assets/wild-dog/wild-dog-lod{level}.glb')
        old = subprocess.check_output(['git','show','6be0893:' + str(path)])
        from fit_brush import before_brush
        current = path.read_bytes()
        if level == 2:
            current = before_brush(path, current)
        else:
            from steady_head import before_pitch
            current = before_pitch(path, current)
        assert current == groom(bytearray(old), level)
        print(level, 'verified chin edit')
