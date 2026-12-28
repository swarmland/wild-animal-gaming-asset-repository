"""Verify the tiger's corneal UV adjustment against the previous GLBs."""
from stalk_pitch import finish
import json
from pathlib import Path
import subprocess

import numpy as np


def center(data, lod):
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])
    attrs = doc["meshes"][0]["primitives"][0]["attributes"]

    def read(name, width):
        accessor = doc["accessors"][attrs[name]]
        view = doc["bufferViews"][accessor["bufferView"]]
        offset = end + 8 + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        assert view.get("byteStride", width * 4) == width * 4
        assert accessor["componentType"] == 5126
        return np.frombuffer(data, "<f4", accessor["count"] * width, offset).reshape(-1, width)

    x, y, z = read("POSITION", 3).T
    uv = read("TEXCOORD_0", 2)
    u, v = uv.T * 2048
    eye = (u > 10) & (u < 209) & (v < 135) & (y > 1.08) & (y < 1.14)
    eye &= (x > .96) & (x < 1.08) & (abs(z) < .11)
    assert eye.sum() == [504, 252, 160][lod]
    side = np.sign(z[eye])
    lateral = (z[eye] - .084 * side) / .021
    np.testing.assert_allclose(u[eye], 110 + 82 * (lateral - .125 * side), atol=.0001)
    # Center on each shell and keep some foreshortening in the frontal view.
    uv[eye, 0] = (110 + 70 * lateral) / 2048
    return data


if __name__ == "__main__":
    for level in range(3):
        target = Path(f"assets/tiger/tiger-lod{level}.glb")
        original = subprocess.check_output(["git", "show", "104df7b:" + str(target)])
        expected = center(bytearray(original), level)
        if level == 2:
            from round_tip import round_tip
            from soften_hock import soften
            expected = soften(round_tip(expected))
        else:
            from knuckles import raise_pad
            from round_naris import round_wing
            expected = round_wing(raise_pad(expected),level)
        assert target.read_bytes() == finish(expected,level)
        print(level, "verified cornea edit and subsequent LOD2 tip adjustment")
