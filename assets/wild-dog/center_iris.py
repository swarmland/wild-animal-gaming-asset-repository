"""Verify the wild-dog's corneal UV adjustment against the previous GLBs."""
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
    eye = (u > 10) & (u < 209) & (v < 135) & (y > .81) & (y < .865)
    eye &= (x > .70) & (x < .81) & (abs(z) < .11)
    assert eye.sum() == [504, 252, 100][lod]
    side = np.sign(z[eye])
    lateral = (z[eye] - .0778 * side) / .019
    np.testing.assert_allclose(u[eye], 110 + 82 * (lateral - .125 * side), atol=.0001)
    # Keep a slight outward offset and keep some foreshortening in the frontal view.
    uv[eye, 0] = (110 + 72 * (lateral - .015 * side)) / 2048
    return data


if __name__ == "__main__":
    for level in range(3):
        target = Path(f"assets/wild-dog/wild-dog-lod{level}.glb")
        original = subprocess.check_output(["git", "show", "e37cddd:" + str(target)])
        expected = center(bytearray(original), level)
        from groom_chin import groom
        from fit_brush import before_brush
        current = target.read_bytes()
        if level == 2:
            current = before_brush(target, current)
        else:
            from steady_head import before_pitch
            current = before_pitch(target, current)
        assert current == groom(expected, level)
        print(level, "verified iris and subsequent chin adjustments")
