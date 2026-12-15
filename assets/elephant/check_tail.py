"""Check this export's tail motion and attachment in background Blender."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree


def check(path, directory):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    model = json.loads(data[20:end])
    primitive = model["meshes"][0]["primitives"][0]
    attrs = primitive["attributes"]
    names = [model["nodes"][i]["name"] for i in model["skins"][0]["joints"]]

    # These GLBs store contiguous, non-interleaved arrays.
    def read(index, width):
        info = model["accessors"][index]
        view = model["bufferViews"][info["bufferView"]]
        offset = end + 8 + view.get("byteOffset", 0) + info.get("byteOffset", 0)
        dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[info["componentType"]]
        return np.frombuffer(data, dtype, width * info["count"], offset).reshape(-1, width)

    with (directory / (path.stem + ".earposes")).open("rb") as stream:
        if stream.readline().strip().decode() != hashlib.sha256(data).hexdigest():
            raise ValueError("Regenerate the poses for " + path.name)
        samples = np.fromfile(stream, "<f4").reshape(576, 1 + len(names)*12)
        probe = samples[:, 0]
        poses = samples[:, 1:].reshape(576, len(names), 4, 3)
        assert np.isfinite(samples).all()
        assert probe.min() >= 0 and probe.max() <= 1
        assert .18 < probe[:192].max() < .19 and probe[192:].max() > .99

    # Weld UV cuts for connected-component and shared-corner tests.
    positions, source, ids = np.unique(read(attrs["POSITION"], 3), axis=0,
                                      return_index=True, return_inverse=True)
    faces = ids.reshape(-1)[read(primitive["indices"], 1).reshape(-1, 3)]
    joints = read(attrs["JOINTS_0"], 4)[source]
    weights = read(attrs["WEIGHTS_0"], 4)[source]

    use = np.argsort(source)
    use = use[np.array([names[j].startswith("tail") for j in joints[use, 0]])]
    lod = int(path.stem[-1])
    sides = [16, 11, 7][lod]
    rings = [22, 15, 8][lod]
    shaft = rings*sides
    tail = positions[use]
    assert len(tail) == shaft + 20*[100, 44, 17][lod]
    remap = np.full(len(positions), -1)
    remap[use] = np.arange(len(use))
    faces = remap[faces]
    surface = faces[(faces.min(1) >= 0) & (faces.max(1) < shaft)].tolist()
    assert len(surface) == 2*shaft-4

    def lengths(x):
        centers = x[:shaft].reshape(rings, sides, 3).mean(1)
        return np.linalg.norm(np.diff(centers, axis=0), axis=1)

    rest = lengths(tail)
    skin = joints[use]
    factors = weights[use, :, None, None]
    ratios, excursions = [], []
    outside = 0
    for pose in poses:
        transforms = (pose[skin] * factors).sum(axis=1)
        xyz = np.einsum("ij,ijk->ik", tail, transforms[:, :3]) + transforms[:, 3]
        ratios.append(lengths(xyz)/rest)
        strands = xyz[shaft:].reshape(-1, 4, 5, 3).mean(2)
        excursions.append(strands[:, -1, 2].mean() - xyz[shaft-sides:shaft, 2].mean())
        # Nearest oriented surface must enclose each brush root centroid.
        tree = BVHTree.FromPolygons(xyz[:shaft].tolist(), surface, all_triangles=True)
        for root in strands[:, 0]:
            point, normal, _, _ = tree.find_nearest(root)
            outside += np.dot(root - np.asarray(point), normal) > 0
    if outside or np.min(ratios) < .99 or np.max(ratios) > 1.014:
        raise ValueError(path.name + " detached root or excessive stretch")
    if not (.20 < np.ptp(excursions[:192]) < .23 and .24 < np.ptp(excursions[192:]) < .27):
        raise ValueError(path.name + " unexpected tuft travel")
    print(path.name, f"shaft {np.min(ratios):.3%} to {np.max(ratios):.3%}",
          "outside", outside, "lateral travel (m)", np.ptp(excursions[:192]), np.ptp(excursions[192:]))

for level in range(3):
    check(Path(__file__).parent / f"elephant-lod{level}.glb", Path(sys.argv[-1]))
