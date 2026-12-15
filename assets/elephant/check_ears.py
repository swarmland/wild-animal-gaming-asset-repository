"""Check this export's ears, trunk and tusk clearance in background Blender."""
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
    neighbors = [set() for _ in positions]
    for a, b, c in faces:
        neighbors[a].update((b, c))
        neighbors[b].update((a, c))
        neighbors[c].update((a, b))

    def component(seed):
        seen = set()
        stack = [seed]
        while stack:
            index = stack.pop()
            if index not in seen:
                seen.add(index)
                stack.extend(neighbors[index] - seen)
        return faces[np.isin(faces[:, 0], list(seen))]

    # Vertex zero belongs to the torso in this generator. The trunk joins the skull.
    torso = component(ids.reshape(-1)[0])
    skull = component(np.argmin(np.linalg.norm(positions - [2.4, .28, 0], axis=1)))
    ears = []
    for side in ("-1", "1"):
        influence = (weights * (joints == names.index("pinna" + side))).sum(axis=1)
        ears.append(component(influence.argmax()))
    shells = [torso, skull, *ears]
    if any(len(f) < 360 for f in shells) or len({f.min() for f in shells}) != 4:
        raise ValueError("Check the shell seeds for this topology")

    # Separate ivory shells meet the skull at the sockets. Test the free shaft.
    for sign in (-1, 1):
        tip = [2.849, 1.47, sign * .506]
        shells.append(component(np.argmin(np.linalg.norm(positions - tip, axis=1))))
    if len({f.min() for f in shells}) != 6:
        raise ValueError("Missing tusk component")

    # The shaft rings precede the duplicated UV seams and nasal passages.
    lod = int(path.stem[-1])
    first = np.flatnonzero(read(attrs["JOINTS_0"], 4)[:, 0] == names.index("trunk11"))[0]
    width = [40, 28, 20][lod]
    count = 8 * [9, 5, 2][lod] + 1
    rings = ids.reshape(-1)[first:first + count * width].reshape(count, width)
    rest = positions[rings].mean(axis=1)
    lengths = np.linalg.norm(np.diff(rest, axis=0), axis=1)
    if not (rest[0, 1] < .27 and rest[-1, 1] > 1.64 and np.all(np.diff(rest[:, 1]) > 0)):
        raise ValueError("Unexpected trunk ordering")
    peak = 0.
    # None of these shells uses the separate eyelid morph.
    vertices = np.unique(np.concatenate(shells))
    points = positions[vertices]
    index = model["meshes"][0]["extras"]["targetNames"].index("Probe")
    squeeze = read(primitive["targets"][index]["POSITION"], 3)[source][vertices]
    skin = joints[vertices]
    factors = weights[vertices, :, None, None]
    polygons = [np.searchsorted(vertices, f) for f in shells]
    rings = np.searchsorted(vertices, rings)
    free = points[polygons[1], 1].min(axis=1) < 1.72
    for frame, pose in enumerate(poses):
        transforms = (pose[skin] * factors).sum(axis=1)
        xyz = np.einsum("ij,ijk->ik", points + probe[frame]*squeeze, transforms[:, :3]) + transforms[:, 3]
        trees = [BVHTree.FromPolygons(xyz.tolist(), f.tolist(), all_triangles=True)
                 for f in polygons]
        centers = xyz[rings].mean(axis=1)
        ratios = np.linalg.norm(np.diff(centers, axis=0), axis=1) / lengths
        peak = max(peak, float(ratios.max() - 1))
        if ratios.min() < .995 or ratios.max() > 1.014:
            raise ValueError(f"{path.name} sample {frame} excessive trunk deformation")
        head = trees[1]
        f = polygons[1]
        if any(a < b and not set(f[a]).intersection(f[b]) for a, b in head.overlap(head)):
            raise ValueError(f"{path.name} sample {frame} trunk or skull self-intersection")
        for tusk in trees[4:]:
            if any(free[a] for a, b in head.overlap(tusk)):
                raise ValueError(f"{path.name} sample {frame} tusk touches free shaft")
        for side, ear in enumerate(trees[2:4]):
            label = f"{path.name} sample {frame} ear {side}"
            if ear.overlap(trees[0]):
                raise ValueError(label + " crosses torso")
            if not ear.overlap(trees[1]):
                raise ValueError(label + " detached from skull")
            f = polygons[2 + side]
            if any(a < b and not set(f[a]).intersection(f[b]) for a, b in ear.overlap(ear)):
                raise ValueError(label + " self-intersection")
    print(path.name, f"passed 192 Walk and 384 EarFan poses, peak shaft extension {peak:.2%}")


directory = Path(sys.argv[sys.argv.index("--") + 1])
for level in range(3):
    check(Path(__file__).with_name(f"elephant-lod{level}.glb"), directory)
