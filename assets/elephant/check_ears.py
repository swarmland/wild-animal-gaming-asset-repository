"""Check this export's connected ear, skull and torso shells in background Blender."""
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
        poses = np.fromfile(stream, "<f4").reshape(576, len(names), 4, 3)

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

    # None of these four shells uses the separate eyelid morph.
    vertices = np.unique(np.concatenate(shells))
    points = positions[vertices]
    skin = joints[vertices]
    factors = weights[vertices, :, None, None]
    polygons = [np.searchsorted(vertices, f) for f in shells]
    for frame, pose in enumerate(poses):
        transforms = (pose[skin] * factors).sum(axis=1)
        xyz = np.einsum("ij,ijk->ik", points, transforms[:, :3]) + transforms[:, 3]
        trees = [BVHTree.FromPolygons(xyz.tolist(), f.tolist(), all_triangles=True)
                 for f in polygons]
        for side, ear in enumerate(trees[2:]):
            label = f"{path.name} sample {frame} ear {side}"
            if ear.overlap(trees[0]):
                raise ValueError(label + " crosses torso")
            if not ear.overlap(trees[1]):
                raise ValueError(label + " detached from skull")
            f = polygons[2 + side]
            if any(a < b and not set(f[a]).intersection(f[b]) for a, b in ear.overlap(ear)):
                raise ValueError(label + " self-intersection")
    print(path.name, "passed 192 Walk and 384 EarFan poses for both ears")


directory = Path(sys.argv[sys.argv.index("--") + 1])
for level in range(3):
    check(Path(__file__).with_name(f"elephant-lod{level}.glb"), directory)
