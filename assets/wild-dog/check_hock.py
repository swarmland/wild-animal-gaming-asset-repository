"""Reconstruct two LOD2 hock rings from the LOD0 shell and compare posed outlines."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

import numpy as np


class Leg:
    def __init__(self, data):
        self.data = data
        end = 20 + int.from_bytes(data[12:16], 'little')
        doc = json.loads(data[20:end])
        p = doc['meshes'][0]['primitives'][0]

        def read(index, width):
            a = doc['accessors'][index]
            b = doc['bufferViews'][a['bufferView']]
            offset = end+8+b.get('byteOffset', 0)+a.get('byteOffset', 0)
            kind = {5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
            return np.frombuffer(data,kind,a['count']*width,offset).reshape(-1,width)

        self.v,self.n,self.uv,self.j,self.w = [
            read(p['attributes'][name], width) for name,width in
            [('POSITION',3),('NORMAL',3),('TEXCOORD_0',2),('JOINTS_0',4),('WEIGHTS_0',4)]]
        self.faces = read(p['indices'],1).reshape(-1,3)
        self.morph = [read(t['POSITION'],3) for t in p['targets']]

    def profile(self, start, n, rows, poses):
        ids = start + np.arange(rows)[:,None]*n + np.array([0,n//2])
        assert not any(np.any(a[ids]) for a in self.morph)
        mat = (poses[:,self.j[ids]]*self.w[ids][None,...,None,None]).sum(3)
        xyz = np.einsum('ijk,tijkl->tijl', self.v[ids],mat[...,:3,:])+mat[...,3,:]
        return xyz.transpose(0,2,1,3)[...,:2]


root = Path(__file__).resolve().parent
low = root/'wild-dog-lod2.glb'
high = root/'wild-dog-lod0.glb'
rings = [(21426,1622),(22588,1878)]


def baseline():
    return subprocess.check_output(['git','show','fd68456:assets/wild-dog/'+low.name],cwd=root)


def revised():
    src = Leg(before_thigh(high, high.read_bytes()))
    dst = Leg(bytearray(baseline()))
    # Sample the curved sections at the reduced mesh's fourteen azimuths.
    col = np.arange(14)*32/14
    for first,base in rings:
        for k,row in enumerate([5.2,7.6]):
            for field in ('v','n','uv'):
                a,b = getattr(src,field),getattr(dst,field)
                i = first + int(row)*32
                ring = a[i:i+32]*(1-row%1)+a[i+32:i+64]*(row%1)
                values = np.array([np.interp(col,np.arange(32),c,period=32) for c in ring.T]).T
                if field == 'n':
                    values /= np.linalg.norm(values,axis=1,keepdims=True)
                idx = base+14*(k+1)
                b[idx:idx+14] = values
    return dst.data


def before_thigh(path, data):
    from flex_hock import original, flex
    from soft_shin import before_shin
    data = before_shin(path, data)
    pre_flex = original(path)
    assert flex(Leg(bytearray(pre_flex))) == data
    data = pre_flex
    baseline = subprocess.check_output(['git','show','f8080fa:assets/wild-dog/'+path.name],cwd=root)
    before = Leg(bytearray(baseline))
    after = Leg(data)
    changed = (before.uv!=after.uv).any(1)
    assert changed.sum()==[434,176,56][int(path.stem[-1])]
    assert np.isfinite(after.uv).all() and ((after.uv>=0)&(after.uv<=1)).all()
    assert np.linalg.norm(after.uv-before.uv,axis=1).max()*2048<16
    x,y,z = before.v.T
    u,w = before.uv.T*2048
    tail = ((before.j>=17)&(before.w>0)).any(1)
    region = (x<-.18)&(y>.31)&(y<.77)&(u>430)&(u<825)&(w<322)&~tail
    tri = before.faces[changed[before.faces].any(1)]
    assert region[tri].all()
    _,ids,n = np.unique(before.v,axis=0,return_inverse=True,return_counts=True)
    assert (n[ids.ravel()[changed]]==1).all()
    def winding(mesh):
        st = mesh.uv[tri].astype(float)
        return np.linalg.det(st[:,1:]-st[:,:1])
    assert (winding(before)*winding(after)>0).all()
    before.uv[:] = after.uv
    assert before.data==data
    return baseline


def prior_verified(path, data):
    data = before_thigh(path, data)
    if path.name != low.name:
        return data
    want = Leg(revised())
    got = Leg(data)
    # Allow for floating point differences in interpolation.
    for name in ('v','n','uv'):
        a,b = getattr(want,name),getattr(got,name)
        assert np.allclose(a,b,rtol=0,atol=2e-7)
        for _,base in rings:
            a[base+14:base+42] = b[base+14:base+42]
    assert want.data == data
    return baseline()


def poses(path):
    with (Path(sys.argv[1])/(path.stem+'.paws')).open('rb') as stream:
        assert stream.readline().decode().strip() == hashlib.sha256(path.read_bytes()).hexdigest()
        return np.fromfile(stream,'<f4').reshape(800,len(Leg(path.read_bytes()).morph)+264)[:,-264:].reshape(800,22,4,3)


def measure(ref, curve):
    d = np.diff(curve,axis=2)
    a = ref[:,:,4:9,None,:] - curve[:,:,None,:-1,:]
    t = (a*d[:,:,None]).sum(-1)/(d*d).sum(-1)[:,:,None]
    error = np.linalg.norm(a-t.clip(0,1)[...,None]*d[:,:,None],axis=-1).min(-1)*1000
    unit = d/np.linalg.norm(d,axis=-1,keepdims=True)
    turn = np.degrees(np.arccos((unit[:,:,1:]*unit[:,:,:-1]).sum(-1).clip(-1,1)))
    return error,turn


if __name__ == '__main__':
    from soft_shin import before_shin
    after = Leg(before_shin(low, low.read_bytes()))
    before = Leg(prior_verified(low,low.read_bytes()))
    src = Leg(high.read_bytes())
    assert len(after.faces)==4998
    changed = np.flatnonzero(np.any(before.v!=after.v,axis=1))
    assert len(changed)==56
    assert np.allclose(np.linalg.norm(after.n[changed],axis=1),1,atol=1e-5)
    assert ((after.uv>=0)&(after.uv<=1)).all()
    def determinant(mesh):
        uv = mesh.uv[mesh.faces].astype(float)
        return np.linalg.det(uv[:,1:]-uv[:,:1])
    assert (determinant(before)*determinant(after)>0).all()
    hi,lo = poses(high),poses(low)
    for first,base in rings:
        ref = src.profile(first,32,10,hi)
        old,new = [measure(ref,m.profile(base,14,4,lo)) for m in (before,after)]
        for clip,t in [('Trot',slice(400)),('Listen',slice(400,None))]:
            for label,a,b in zip(['distance mm','turn degrees'],old,new):
                print(first,clip,label,'peak',a[t].max(),b[t].max(),'P95',np.percentile(a[t],95),np.percentile(b[t],95))
                assert b[t].max() < a[t].max()
                assert np.percentile(b[t],95) < np.percentile(a[t],95)
