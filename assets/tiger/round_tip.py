"""Reconstruct the LOD2 tip adjustment and verify it against 4065b51."""
from stalk_pitch import finish
import json
from pathlib import Path
import subprocess

import numpy as np


def round_tip(data):
    end = 20 + int.from_bytes(data[12:16], "little")
    model = json.loads(data[20:end])
    attrs = model["meshes"][0]["primitives"][0]["attributes"]

    def view(name, width):
        a = model["accessors"][attrs[name]]
        b = model["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and "byteStride" not in b
        offset = end + 8 + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(data, "<f4", a["count"] * width, offset).reshape(-1, width)

    pos = view("POSITION", 3)
    normal = view("NORMAL", 3)
    uv = view("TEXCOORD_0", 2)
    u, v = uv.T * 2048
    ring = (v > 462) & (v < 463) & (pos[:, 0] < -1.59)
    assert ring.sum() == 8
    # The same physical point appears on both sides of the texture cut.
    angle = np.mod(u[ring].astype(float) - 500, 112) * np.pi / 56
    tilt = .08
    axis = np.array([-np.cos(tilt), -np.sin(tilt), 0])
    up = np.array([-np.sin(tilt), np.cos(tilt), 0])
    radial = np.outer(np.sin(angle), up) + np.outer(np.cos(angle), [0, 0, 1])
    pos[ring] = [-1.628, .496, 0] + .037 * radial
    # Blend the shallow shaft taper with the steeper final segment.
    normal[ring] = np.cos(.38) * radial + np.sin(.38) * axis
    uv[ring, 1] = 466.5 / 2048
    assert np.allclose(pos.min(0), model["accessors"][attrs["POSITION"]]["min"])
    return data


if __name__ == "__main__":
    path = Path("assets/tiger/tiger-lod2.glb")
    raw = subprocess.check_output(["git", "show", "4065b51:" + str(path)])
    from soften_hock import soften
    assert finish(soften(round_tip(bytearray(raw))),2) == path.read_bytes()
    print("Verified LOD2 penultimate ring. Verified subsequent hock adjustment.")
