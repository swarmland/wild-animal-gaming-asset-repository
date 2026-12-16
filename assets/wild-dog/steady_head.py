"""Add a delayed pitch response to the existing Trot head swivel."""
from pathlib import Path
import json
import subprocess
import numpy as np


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
            if clip["name"]=="Trot":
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
    assert q.shape==(97,4) and not q[:,:2].any()
    lift = np.zeros(96)
    for bone in ["body","head"]:
        movement = tracks[bone,"translation"]
        assert np.array_equal(read(movement["input"]), read(spin["input"]))
        lift += read(movement["output"])[:-1,2]
    # The source rig has a Z-up parent. Positive local Y pitch lowers
    # the muzzle. Delay the correction by two keys across the loop.
    pitch = .46*np.roll(lift-lift.mean(),2)/.316
    half = .5*np.r_[pitch,pitch[0]]
    z,w = q[:,2:].T.astype(float)
    q[:] = np.column_stack([-z*np.sin(half),w*np.sin(half),z*np.cos(half),w*np.cos(half)])
    q[-1] = q[0]
    assert np.abs(np.linalg.norm(q,axis=1)-1).max()<1e-6
    return data


def original(path):
    return subprocess.check_output(["git","show","1209597:assets/wild-dog/"+path.name],
                                   cwd=path.resolve().parent)


def before_pitch(path,data):
    old = original(path)
    from paw_load import before_load
    assert stabilize(bytearray(old))==before_load(path,data)
    return old


if __name__=="__main__":
    import hashlib,sys
    for level in range(3):
        path = Path(__file__).with_name(f"wild-dog-lod{level}.glb")
        new = path.read_bytes()
        old = before_pitch(path,new)
        doc = json.loads(new[20:20+int.from_bytes(new[12:16],"little")])
        names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
        def poses(folder,raw):
            with (Path(folder)/(path.stem+".paws")).open("rb") as f:
                assert f.readline().strip().decode()==hashlib.sha256(raw).hexdigest()
                return np.fromfile(f,"<f4").reshape(800,-1)
        a,b = poses(sys.argv[1],old),poses(sys.argv[2],new)
        b = np.delete(b, [-12*len(names)-2,-12*len(names)-1],axis=1)
        assert np.array_equal(a[400:],b[400:])
        def joints(d):
            return d[:400,-12*len(names):].reshape(400,-1,4,3)
        fixed=[i for i,n in enumerate(names) if n not in ["head","ear1","ear-1"]]
        assert np.array_equal(joints(a)[:,fixed],joints(b)[:,fixed])
        for z in [-.0778,.0778]:
            spans=[]
            for d in [a,b]:
                head=joints(d)[:,names.index("head")]
                eye=np.array([.756,.837,z,1.])@head
                spans.append(np.ptp(eye[:,1])*1000)
            print(level,z,"vertical eye travel mm",np.round(spans,3))
            assert .4*spans[0]<spans[1]<.75*spans[0]
