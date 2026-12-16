"""Validate the planar crown chart in these three non-interleaved tiger GLBs."""
import json
from pathlib import Path
import numpy as np


def check(data, expected):
    end = 20 + int.from_bytes(data[12:16], "little")
    model = json.loads(data[20:end])
    mesh = model["meshes"][0]["primitives"][0]

    def read(index, width):
        acc = model["accessors"][index]
        view = model["bufferViews"][acc["bufferView"]]
        dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[acc["componentType"]]
        offset = end + 8 + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.frombuffer(data, dtype, acc["count"] * width, offset).reshape(-1, width)

    faces = read(mesh["indices"], 1).reshape(-1, 3)
    xyz = read(mesh["attributes"]["POSITION"], 3)[faces]
    uv = read(mesh["attributes"]["TEXCOORD_0"], 2)[faces] * 2048
    top = (np.abs(xyz[:, :, 1] - 1.25264) < 1.e-5).all(1)
    if top.sum() != expected:
        raise ValueError("Crown topology or height has changed")
    # Model X points forward and Z runs across the head.
    projected = np.stack((xyz[top, :, 2], .862 - xyz[top, :, 0]), axis=-1)
    predicted = [1384., 736.] + projected * 2100.
    error = np.max(np.abs(uv[top] - predicted))
    if not np.isfinite(error) or error > .002:
        raise ValueError("Crown UVs differ from the planar mapping")
    if not ((uv[top] > [1316, 668]).all() and (uv[top] < [1452, 804]).all()):
        raise ValueError("Crown samples fall outside their texture patch")
    return error


for lod, count in enumerate([102, 62, 30]):
    asset = Path(__file__).with_name(f"tiger-lod{lod}.glb")
    maximum = check(asset.read_bytes(), count)
    print(f"{asset.name}  {count} triangles  max error {maximum:.6f} pixels")
