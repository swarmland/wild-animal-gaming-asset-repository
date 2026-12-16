"""Validate the tail base chart in these three non-interleaved tiger GLBs."""
import json, subprocess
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
    cap = (np.abs(xyz[:, :, 0] + .8056) < 1.e-5).all(1)
    assert cap.sum() == expected
    # No other surface may use the reserved rectangle, including its padding.
    low, high = uv[~cap].min(1), uv[~cap].max(1)
    assert not np.any((low[:,0]<1479)&(high[:,0]>=1342)&(low[:,1]<1007)&(high[:,1]>=814))
    target = np.stack([1410+1040*xyz[cap,:,2], 910+1040*(.8321-xyz[cap,:,1])],axis=2)
    error = np.abs(target-uv[cap]).max()
    rings = {}
    for tri, chart in zip(xyz[cap],uv[cap]):
        for point, st in zip(tri,chart):
            rings.setdefault(tuple(point), []).append(st)
    assert len(rings) == expected+2
    discontinuities = sum(np.ptp(values,axis=0).max()>.001 for values in rings.values())
    print(expected, 'triangles, inconsistent shared points',discontinuities,
          'max projection error in pixels',round(float(error),6))

    texture = model['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    image = model['images'][model['textures'][texture]['source']]
    view = model['bufferViews'][image['bufferView']]
    offset = end+8+view.get('byteOffset',0)
    raw = subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo',
                                   '-pix_fmt','rgb24','pipe:1'],input=data[offset:offset+view['byteLength']])
    pixels = np.frombuffer(raw,'u1').reshape(2048,2048,3).astype(float)

    def sample(st):
        x,y = st-.5
        i,j = int(x),int(y)
        a,b = x-i,y-j
        return ((1-a)*pixels[j,i]+a*pixels[j,i+1])*(1-b)+((1-a)*pixels[j+1,i]+a*pixels[j+1,i+1])*b

    flank = {tuple(p):st for p,st in zip(xyz[~cap].reshape(-1,3),uv[~cap].reshape(-1,2))
             if abs(p[0]+.8056)<1.e-5}
    differences = [np.abs(sample(flank[p])-sample(coords[0])).mean() for p,coords in rings.items()]
    print('Mean and peak absolute RGB difference at border vertices',
          round(np.mean(differences),2), round(max(differences),2))
    # Compare both UV paths along each edge. The dorsal wrap duplicates
    # its endpoint, so use the actual triangle for each pair of endpoints.
    boundary = {}
    for tri, chart in zip(xyz[cap],uv[cap]):
        for i in range(3):
            a,b = i,(i+1)%3
            boundary[tuple(tri[a]),tuple(tri[b])] = chart[a],chart[b]
    along = []
    for tri, chart in zip(xyz[~cap],uv[~cap]):
        ids = np.flatnonzero(np.abs(tri[:,0]+.8056) < 1.e-5)
        if len(ids) != 2:
            continue
        a,b = ids
        if (a+1)%3 != b:
            a,b = b,a
        q,p = boundary[tuple(tri[b]),tuple(tri[a])]
        for t in np.linspace(0.,1.,17):
            body_color = sample((1-t)*chart[a]+t*chart[b])
            end_color = sample((1-t)*p+t*q)
            along.append(np.abs(body_color-end_color).mean())
    assert len(along) == 17*len(rings)
    print(len(along), 'edge samples, mean and peak',round(np.mean(along),2),round(max(along),2))
    assert np.mean(along) < 1 and max(along) < 8
    assert discontinuities == 0 and error < .001
    assert np.mean(differences) < 1 and max(differences) < 2


for level, count in enumerate([34,22,14]):
    asset = Path(__file__).with_name(f'tiger-lod{level}.glb')
    print(asset.name)
    check(asset.read_bytes(),count)
