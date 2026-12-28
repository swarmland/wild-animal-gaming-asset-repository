"""Replay the throat edit, then apply a small head counter-rotation in Stalk."""
from pathlib import Path
import json, subprocess, sys
import numpy as np

def groom(data,lod):
    if lod==2:
        return data
    count=[550,140][lod]
    end=20+int.from_bytes(data[12:16],'little')
    gltf=json.loads(data[20:end])
    prim=gltf['meshes'][0]['primitives'][0]
    attrs=prim['attributes']
    def read(index,size):
        acc=gltf['accessors'][index]
        view=gltf['bufferViews'][acc['bufferView']]
        assert 'byteStride' not in view
        offset=end+8+view.get('byteOffset',0)+acc.get('byteOffset',0)
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        return np.frombuffer(data,dtype,acc['count']*size,offset).reshape(-1,size)
    uv=read(attrs['TEXCOORD_0'],2)
    head=np.flatnonzero(np.all(np.isclose(uv*2048,[768,1056],atol=.002),axis=1))[0]
    locks=np.arange(head-4*count,head).reshape(-1,4)
    v=read(attrs['POSITION'],3)
    root=v[locks[:,:3]].mean(1)
    axis=v[locks[:,3]]-root
    length=np.linalg.norm(axis,axis=1)
    # Ease the long guard tufts back into the new undercoat. Preserve
    # the full base triangle and move each tip along its own centreline.
    peak=np.loadtxt(Path(__file__).with_name('throat_peak_m.txt'))[550*lod:550*lod+count]
    excess=np.maximum(peak-.015,0.)
    desired=np.minimum(peak,.015)+(.017 if lod==0 else .014)*(1-np.exp(-excess/.022))
    factor=(1.-(peak-desired)/length)[:,None]
    assert factor.min()>.4 and factor.max()<=1.
    for array in [v,read(attrs['WEIGHTS_0'],4),*[read(t['POSITION'],3) for t in prim['targets']]]:
        center=array[locks[:,:3]].mean(1)
        array[locks[:,3]]=center+factor*(array[locks[:,3]]-center)
    return data

def stabilize(data):
    end = 20+int.from_bytes(data[12:16],"little")
    doc = json.loads(data[20:end])
    tracks = {}
    outputs = []
    for clip in doc["animations"]:
        for channel in clip["channels"]:
            target = channel["target"]
            sampler = clip["samplers"][channel["sampler"]]
            key = (doc["nodes"][target["node"]]["name"],target["path"])
            outputs.append(sampler["output"])
            if clip["name"]=="Stalk":
                tracks[key] = sampler
    def read(index):
        a = doc["accessors"][index]
        b = doc["bufferViews"][a["bufferView"]]
        assert a["componentType"]==5126 and "byteStride" not in b
        offset = end+8+b.get("byteOffset",0)+a.get("byteOffset",0)
        return np.frombuffer(data,"<f4",b["byteLength"]//4,offset).reshape(a["count"],-1)
    spin = tracks["head","rotation"]
    assert outputs.count(spin["output"])==1
    q = read(spin["output"])
    assert q.shape==(217,4) and not q[:,:2].any()
    lift = np.zeros(216)
    for bone in ["body","head"]:
        movement = tracks[bone,"translation"]
        assert np.array_equal(read(movement["input"]), read(spin["input"]))
        lift += read(movement["output"])[:-1,2]
    # The source rig has a Z-up parent. Positive local Y pitch lowers
    # the muzzle. Delay the correction by three keys across the loop.
    pitch = .46*np.roll(lift-lift.mean(),3)/.554
    half = .5*np.r_[pitch,pitch[0]]
    z,w = q[:,2:].T.astype(float)
    q[:] = np.column_stack([-z*np.sin(half),w*np.sin(half),z*np.cos(half),w*np.cos(half)])
    q[-1] = q[0]
    assert np.abs(np.linalg.norm(q,axis=1)-1).max()<1e-6
    return data

def finish(data,lod):
    return stabilize(groom(bytearray(data),lod))

if __name__=='__main__':
    for lod in range(3):
        path=Path(__file__).with_name(f'tiger-lod{lod}.glb')
        def original(rev):
            return subprocess.check_output(['git','show',rev+':assets/tiger/'+path.name],cwd=path.resolve().parent)
        old=original('2656228')
        assert groom(bytearray(original('e8ebc75')),lod)==old
        new=stabilize(bytearray(old))
        if '--write' in sys.argv:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert new==path.read_bytes()
        print(lod,'verified throat and Stalk tracks')
