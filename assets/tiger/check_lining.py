"""Check the shader mask and its triangle footprint on the three tiger meshes."""
import json
from pathlib import Path

import numpy as np


def check(path):
    raw = path.read_bytes()
    end = 20 + int.from_bytes(raw[12:16], "little")
    doc = json.loads(raw[20:end])
    primitive = doc["meshes"][0]["primitives"][0]
    attrs = primitive["attributes"]

    def read(index, width):
        a = doc["accessors"][index]
        b = doc["bufferViews"][a["bufferView"]]
        start = end + 8 + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        return np.frombuffer(raw, dtype, a["count"] * width, start).reshape(-1, width)

    vertices = read(attrs["POSITION"], 3)
    faces = read(primitive["indices"], 1).reshape(-1, 3)
    u, v = read(attrs["TEXCOORD_0"], 2).T * 2048
    row = v - np.where(v > 250, 272, 20)
    active = (abs(u - 1384) < 69) & (v < 490) & (row > 0) & (row < 177)
    # Adjacent triangles receive interpolated coverage up to the next ring.
    affected = faces[active[faces].any(axis=1)]
    ids = np.unique(affected)
    assert np.max(abs(u[ids] - 1384)) < 79
    assert np.min(vertices[ids, 1]) > 1.12
    assert np.all(np.ptp(vertices[affected, 2], axis=1) < .12)
    bones = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    # Include the turned edge and the rounded cap, but leave the
    # middle of each rear spot free of new layers.
    arc = abs(u - 1384)
    cap_end = 21 if (len(vertices)+255)//256 == 15 else 33
    rim = (arc < 137) & (v < 490) & (row < 203) & (
        ((arc > 35) & (arc < 110)) | (row < cap_end))
    border = faces[rim[faces].any(axis=1)]
    outer = np.unique(border)
    core = (arc >= 123) & (arc <= 137) & (row > 67) & (row < 137) & (v < 490)
    assert core.any() and not core[outer].any()
    assert np.all(np.ptp(vertices[border, 2], axis=1) < .12)
    assert np.min(vertices[outer, 1]) > 1.12
    for side in (-1, 1):
        assert (rim & (vertices[:, 2] * side > .1)).sum() >= 30
    print(path.name, int(rim.sum()), "rim vertices,", len(border), "adjacent triangles")
    ids = np.union1d(ids, outer)
    joints = read(attrs["JOINTS_0"], 4)[ids]
    weights = read(attrs["WEIGHTS_0"], 4)[ids]
    assert {bones[i] for i in joints[weights > 0]} == {"head", "ear1", "ear-1"}
    for sign in (-1, 1):
        assert (active & (vertices[:, 2] * sign > .1)).sum() >= 30
    print(path.name, int(active.sum()), "masked vertices,", len(affected), "adjacent triangles")


if __name__ == "__main__":
    for level in range(3):
        check(Path(__file__).with_name(f"tiger-lod{level}.glb"))
