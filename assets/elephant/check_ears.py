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

    # Midsection of the tusks, away from the skin and the polished ends.
    raw = read(attrs["POSITION"], 3)
    uv = read(attrs["TEXCOORD_0"], 2) * [1536, 1024]
    triangles = read(primitive["indices"], 1).reshape(-1, 3)
    in_tusks = np.isin(ids.reshape(-1), np.unique(np.concatenate(shells[4:])))
    use = in_tusks & (raw[:, 0] > 2.15) & (raw[:, 0] < 2.68)
    mid = triangles[use[triangles].all(1)]
    a, b = (raw[mid[:, 1:]] - raw[mid[:, :1]]).transpose(1, 0, 2)
    length = np.linalg.norm(a, axis=1)
    plane = np.stack([length, np.zeros_like(length), (a*b).sum(1)/length,
                      np.linalg.norm(np.cross(a, b), axis=1)/length], axis=1).reshape(-1, 2, 2)
    st = uv[mid]
    scales = np.linalg.svd(np.linalg.solve(plane, st[:, 1:] - st[:, :1]), compute_uv=False)
    stretch = np.percentile(scales[:, 0] / scales[:, 1], 95)
    print(path.name, len(mid), "mid-tusk faces, P95 stretch", round(float(stretch), 3))
    assert len(mid) >= 60 and stretch < 2

    # The shaft rings precede the duplicated UV seams and nasal passages.
    lod = int(path.stem[-1])
    first = np.flatnonzero(read(attrs["JOINTS_0"], 4)[:, 0] == names.index("trunk13"))[0]
    width = [40, 28, 20][lod]
    count = 8 * [9, 5, 2][lod] + 1
    rings = ids.reshape(-1)[first:first + count * width].reshape(count, width)
    rest = positions[rings].mean(axis=1)
    lengths = np.linalg.norm(np.diff(rest, axis=0), axis=1)
    if not (rest[0, 1] < .27 and rest[-1, 1] > 1.64 and np.all(np.diff(rest[:, 1]) > 0)):
        raise ValueError("Unexpected trunk ordering")
    peak = 0.
    sweep = []
    floor = float("inf")
    walk_angles = []
    local_bend = []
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
    # The two tusks are rigid in head space. Check the complete surface
    # once, then test the sockets against the moving cheek in every pose.
    caps = []
    min_depth = float("inf")
    for shell in shells[4:]:
        indices = np.unique(shell)
        ordered = indices[np.argsort(source[indices])]
        assert len(indices) == [640, 297, 98][lod]
        assert np.all(joints[indices, 0] == names.index("head"))
        assert np.all(weights[indices, 0] == 1)
        assert not np.any(squeeze[np.searchsorted(vertices, indices)])
        tree = BVHTree.FromPolygons(positions.tolist(), shell.tolist(), all_triangles=True)
        if any(a < b and not set(shell[a]).intersection(shell[b]) for a,b in tree.overlap(tree)):
            raise ValueError(path.name + " intersecting tusk faces")
        cap = ordered[:[16,11,7][lod]]
        caps.append(np.searchsorted(vertices, cap))
    if "--switches" in sys.argv:
        with (directory / (path.stem + ".switches")).open("rb") as stream:
            assert stream.readline().strip().decode() == hashlib.sha256(data).hexdigest()
            samples = np.fromfile(stream, "<f4").reshape(1024, len(primitive["targets"]) + len(names)*12)
        assert np.isfinite(samples).all()
        # Test the moving ear caps against the full skull and torso during
        # transitions, including blends initiated mid-stride.
        groups = [polygons[1][free], polygons[0], *polygons[4:], polygons[1], *polygons[2:4]]
        used = np.unique(np.concatenate(groups))
        local = [np.searchsorted(used, f).tolist() for f in groups]
        shapes = np.stack([read(t["POSITION"], 3)[source][vertices][used] for t in primitive["targets"]])
        for frame, sample in enumerate(samples):
            pose = sample[len(shapes):].reshape(len(names),4,3)
            transforms = (pose[skin[used]] * factors[used]).sum(axis=1)
            xyz = np.einsum("ij,ijk->ik", points[used]+np.einsum("i,ijk->jk",sample[:len(shapes)],shapes), transforms[:,:3])+transforms[:,3]
            floor = min(floor, float(xyz[local[0],1].min()))
            verts = xyz.tolist()
            shaft = BVHTree.FromPolygons(verts,local[0],all_triangles=True)
            body = BVHTree.FromPolygons(verts,local[1],all_triangles=True)
            skull = BVHTree.FromPolygons(verts,local[4],all_triangles=True)
            for faces in local[5:]:
                blade = BVHTree.FromPolygons(verts,faces,all_triangles=True)
                if blade.overlap(body) or not blade.overlap(skull):
                    raise ValueError(f"{path.name} transition {frame} ear attachment")
                if any(a<b and not set(faces[a]).intersection(faces[b]) for a,b in blade.overlap(blade)):
                    raise ValueError(f"{path.name} transition {frame} ear self-intersection")
            for other in local[1:4]:
                if shaft.overlap(BVHTree.FromPolygons(verts,other,all_triangles=True)):
                    raise ValueError(f"{path.name} transition sample {frame} shaft collision")
        print(path.name, "1024 transition poses, minimum free shaft height (m)", floor)
        assert floor>0
        return
    for frame, pose in enumerate(poses):
        transforms = (pose[skin] * factors).sum(axis=1)
        xyz = np.einsum("ij,ijk->ik", points + probe[frame]*squeeze, transforms[:, :3]) + transforms[:, 3]
        trees = [BVHTree.FromPolygons(xyz.tolist(), f.tolist(), all_triangles=True)
                 for f in polygons]
        centers = xyz[rings].mean(axis=1)
        sweep.append(centers[0, 2] - centers[-1, 2])
        ratios = np.linalg.norm(np.diff(centers, axis=0), axis=1) / lengths
        peak = max(peak, float(ratios.max() - 1))
        if ratios.min() < .995 or ratios.max() > 1.014:
            raise ValueError(f"{path.name} sample {frame} excessive trunk deformation")
        head = trees[1]
        if frame < 192:
            line = centers[count//4]-centers[0]
            walk_angles.append(np.degrees(np.arctan2(line[0],line[1])))
            upper = centers[count//2]-centers[count//4]
            local_bend.append(walk_angles[-1]-np.degrees(np.arctan2(upper[0],upper[1])))
        floor = min(floor, float(xyz[polygons[1][free],1].min()))
        if any(free[a] for a,b in head.overlap(trees[0])):
            raise ValueError(f"{path.name} sample {frame} free trunk touches torso or legs")
        f = polygons[1]
        if any(a < b and not set(f[a]).intersection(f[b]) for a, b in head.overlap(head)):
            raise ValueError(f"{path.name} sample {frame} trunk or skull self-intersection")
        for tusk,cap in zip(trees[4:], caps):
            if not head.overlap(tusk):
                raise ValueError(f"{path.name} sample {frame} detached socket")
            for point in xyz[cap]:
                near, normal, _, _ = head.find_nearest(point)
                depth = np.dot(np.asarray(near) - point, normal)
                min_depth = min(min_depth, depth)
                if depth < .02:
                    raise ValueError(f"{path.name} sample {frame} exposed tusk root {depth}")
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
    print(path.name, "minimum free trunk height (m)", floor, "Walk distal angle range", min(walk_angles), max(walk_angles))
    assert floor>0 and min(walk_angles)<0<max(walk_angles)
    print("Walk tip relative bend range (degrees)",np.ptp(local_bend))
    assert 6.<np.ptp(local_bend)<7.
    travel = np.ptp(sweep[:192])
    print(path.name, "Walk tip lateral range relative to upper shaft (m)", travel)
    assert .30 < travel < .34
    peak_frame = {}
    clip = next(a for a in model["animations"] if a["name"] == "EarFan")
    for channel in clip["channels"]:
        target = channel["target"]
        name = model["nodes"][target["node"]]["name"]
        if name in ("trunk0", "trunk11", "trunk13") and target["path"] == "rotation":
            sampler = clip["samplers"][channel["sampler"]]
            rot = read(sampler["output"], 4)
            seconds = read(sampler["input"], 1).ravel()
            assert np.allclose(rot[0], rot[-1])
            peak_frame[name] = seconds[np.argmin(2*np.arctan2(rot[:, 1], rot[:, 3]))]
    delay = peak_frame["trunk13"] - peak_frame["trunk0"]
    print("EarFan delay between peak base and tip flexion (s)", delay)
    assert 0 < delay < 1
    print(path.name, f"passed 192 Walk and 384 EarFan poses, peak shaft extension {peak:.2%}, minimum root depth {1000*min_depth:.1f} mm")


directory = Path(sys.argv[sys.argv.index("--") + 1])
for level in range(3):
    check(Path(__file__).with_name(f"elephant-lod{level}.glb"), directory)
