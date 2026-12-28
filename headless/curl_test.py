"""Check this export's ears, trunk and tusk clearance in background Blender."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np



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
    lod = int(path.stem[-1])
    first = np.flatnonzero(read(attrs["JOINTS_0"], 4)[:, 0] == names.index("trunk11"))[0]
    width = [40, 28, 20][lod]
    count = 8 * [9, 5, 2][lod] + 1
    rings = ids.reshape(-1)[first:first + count * width].reshape(count, width)
    rest = positions[rings].mean(axis=1)
    lengths = np.linalg.norm(np.diff(rest, axis=0), axis=1)
    if not (rest[0, 1] < .27 and rest[-1, 1] > 1.64 and np.all(np.diff(rest[:, 1]) > 0)):
        raise ValueError("Unexpected trunk ordering")

    ri=source[rings]
    idx=model['meshes'][0]['extras']['targetNames'].index('Probe')
    delta=read(primitive['targets'][idx]['POSITION'],3)[ri]
    centers=[]
    for frame,pose in enumerate(poses[:192]):
        mat=(pose[joints[rings]]*weights[rings][...,None,None]).sum(2)
        xyz=np.einsum('abi,abij->abj',positions[rings]+probe[frame]*delta,mat[:,:,:3])+mat[:,:,3]
        centers.append(xyz.mean(1))
    c=np.array(centers)
    ratios=np.linalg.norm(np.diff(c,axis=1),axis=2)/lengths
    print(lod,ratios.min(),ratios.max(),np.ptp(c[:,0,2]-c[:,-1,2]),c[:,0].min(0),c[:,0].max(0))
    print('last 36cm angle',np.round(np.degrees(np.arctan2(c[::24,count//4,0]-c[::24,0,0],c[::24,count//4,1]-c[::24,0,1])),1))
for path in sorted(Path('natural/assets/elephant').glob('*.glb')):check(path,Path('/private/tmp/curlpose'))
