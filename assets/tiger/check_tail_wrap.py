"""Validate the tail wrap chart in these three non-interleaved tiger GLBs."""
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
        dtype = {5121: "u1", 5126: "<f4", 5123: "<u2", 5125: "<u4"}[acc["componentType"]]
        offset = end + 8 + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.frombuffer(data, dtype, acc["count"] * width, offset).reshape(-1, width)

    faces = read(mesh["indices"], 1).reshape(-1, 3)
    xyz = read(mesh["attributes"]["POSITION"], 3)[faces]
    uv = read(mesh["attributes"]["TEXCOORD_0"], 2)[faces] * 2048
    attrs = mesh["attributes"]
    v = read(attrs['POSITION'],3)
    st = read(attrs['TEXCOORD_0'],2)*2048
    bones = [model['nodes'][i]['name'] for i in model['skins'][0]['joints']]
    tail = np.array([name.startswith('tail') for name in bones])[read(attrs['JOINTS_0'],4)[:,0]]
    # Check the extra guard hair mask against every positive joint weight.
    binds = read(attrs['JOINTS_0'],4)
    weights = read(attrs['WEIGHTS_0'],4)
    joint_mask = np.array([name.startswith("tail") for name in bones])[binds]
    mask = (v[:,0] < -.62) & (st[:,0] >= 499) & (st[:,0] <= 613) & (st[:,1] < 485)
    assert np.array_equal(mask, tail)
    assert np.array_equal(mask, (joint_mask & (weights > 0)).any(1))
    # Test the separate haunch mask across every split vertex and face.
    def smooth(a,b,value):
        t = np.clip((value-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    x,y,z = v.T
    rear = (1.-smooth(-.751,-.543,x))*(1.-smooth(.121,.205,np.abs(z)))
    rear *= smooth(.435,.594,y)*(1.-smooth(.941,1.105,y))
    rear[(st[:,0]>=499)&(st[:,0]<=613)&(st[:,1]<485)] = 0.
    assert not tail[faces[(rear[faces]>0).any(1)]].any()
    _,first,rev = np.unique(v,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(rear, rear[first][rev.reshape(-1)])
    cap = np.abs(x+.8056)<1.e-5
    assert cap.any() and (rear[cap]>.99).all()
    print(expected, "rings,", (rear>0).sum(), "haunch vertices, minimum cap weight", rear[cap].min())
    active = mask & (st[:,1] > 31)
    assert tail[faces[active[faces].any(1)]].all()
    print(expected, "rings,", active.sum(), "fur vertices,", mask.sum(), "tail vertices")
    use = tail[faces].all(1)
    low,high = uv[~use].min(1),uv[~use].max(1)
    assert not np.any((low[:,0]<621)&(high[:,0]>=492)&(low[:,1]<492)&(high[:,1]>=21))
    chart = uv[use]
    assert np.all((chart >= [500,28]) & (chart <= [612,484]))
    assert np.ptp(chart[:,:,0],axis=1).max() <= 16.01
    a,b,c = chart.transpose(1,0,2)
    assert np.abs(np.linalg.det(np.stack([b-a,c-a],axis=1))).min()>1.e-5
    def seam(x):
        idx = np.flatnonzero(tail & (st[:,0]==x))
        return idx[np.argsort(st[idx,1])]
    left,right = seam(500),seam(612)
    assert len(left)==len(right)==expected
    assert np.array_equal(st[left,1],st[right,1])
    for name,width in [('POSITION',3),('NORMAL',3),('JOINTS_0',4),('WEIGHTS_0',4)]:
        arr = read(attrs[name],width)
        assert np.array_equal(arr[left],arr[right])
    for target in mesh['targets']:
        for idx in target.values():
            arr = read(idx,3)
            assert np.array_equal(arr[left],arr[right])
    assert len(model['images'])==3
    for img in model['images']:
        view = model['bufferViews'][img['bufferView']]
        start = end+8+view.get('byteOffset',0)
        raw = subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-pix_fmt','rgb24',
            '-f','rawvideo','-'],input=data[start:start+view['byteLength']])
        image = np.frombuffer(raw,np.uint8).reshape(2048,2048,3)
        # Compare the entire padded border on both sides of the cut.
        diff = np.abs(image[21:492,492:509].astype(int)-image[21:492,604:621])
        print(expected,'rings, peak gutter difference',diff.max())
        assert diff.max()<=1

for level,count in enumerate([25,17,9]):
    check((Path(__file__).parent/f'tiger-lod{level}.glb').read_bytes(),count)
