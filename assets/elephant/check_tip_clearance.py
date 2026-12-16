"""Measure sampled trunk-to-foot distances, including the nail shells."""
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

    with (directory / (path.stem + ".chestposes")).open("rb") as stream:
        if stream.readline().strip().decode() != hashlib.sha256(data).hexdigest():
            raise ValueError("Regenerate the poses for " + path.name)
        samples = np.fromfile(stream, "<f4").reshape(576, len(primitive["targets"]) + len(names)*12)
        curves = samples[:, :len(primitive["targets"])]
        probe = curves[:,model["meshes"][0]["extras"]["targetNames"].index("Probe")]
        poses = samples[:, len(primitive["targets"]):].reshape(576, len(names), 4, 3)
        assert np.isfinite(samples).all()
        assert probe.min() >= 0 and probe.max() <= 1
        assert .18 < probe[:192].max() < .19 and probe[192:].max() > .99


    v=read(attrs['POSITION'],3)
    faces=read(primitive['indices'],1).reshape(-1,3)
    feet=faces[((v[:,0]>.3)&(v[:,0]<1.7)&(v[:,1]<.50))[faces].all(1)]
    tip=faces[((v[:,0]>1.9)&(v[:,1]<.85))[faces].all(1)]
    assert len(feet)>100 and len(tip)>100
    u,w=(read(attrs['TEXCOORD_0'],2)*[1536,1024]).T
    nail=(u>1065)&(u<1276)&(w<99)
    assert np.any(nail[feet].all(1))
    used=np.unique(np.concatenate([feet,tip]))
    foot=np.searchsorted(used,feet).tolist()
    shaft=np.searchsorted(used,tip).tolist()
    sample_tip=np.unique(shaft)
    joints=read(attrs['JOINTS_0'],4)[used]
    weights=read(attrs['WEIGHTS_0'],4)[used]
    delta=np.stack([read(t['POSITION'],3)[used] for t in primitive['targets']])
    minimum=float('inf')
    for frame,pose in enumerate(poses[:192]):
        affine=(pose[joints]*weights[:,:,None,None]).sum(1)
        xyz=np.einsum('ij,ijk->ik',v[used]+np.einsum('i,ijk->jk',curves[frame],delta),affine[:,:3])+affine[:,3]
        points=xyz.tolist()
        tree=BVHTree.FromPolygons(points,foot,all_triangles=True)
        assert not tree.overlap(BVHTree.FromPolygons(points,shaft,all_triangles=True))
        # Query only tip vertices inside the current best distance from the foot box.
        part=xyz[foot]
        lo,hi=part.min((0,1)),part.max((0,1))
        q=xyz[sample_tip]
        gap=np.linalg.norm(q-np.clip(q,lo,hi),axis=1)
        for i in np.argsort(gap):
            if gap[i]>=minimum:break
            minimum=min(minimum,tree.find_nearest(q[i])[3])
    print(path.name,'minimum sampled vertex to front foot triangle distance (mm)',minimum*1000)

directory=Path(sys.argv[sys.argv.index("--")+1])
for lod in range(3):
    check(Path(__file__).with_name(f'elephant-lod{lod}.glb'),directory)
