"""Validate the outer shoulder edit before replaying earlier asset checks."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

import numpy as np


def prior_verified(path, data, samples_dir=None):
    path = Path(path).resolve()
    baseline = subprocess.check_output(
        ['git','show','f7ec907:assets/tiger/'+path.name],cwd=path.parent)
    end = 20 + int.from_bytes(baseline[12:16],'little')
    doc = json.loads(baseline[20:end])
    p = doc['meshes'][0]['primitives'][0]
    attrs = p['attributes']

    def read(index, width, blob=baseline):
        a = doc['accessors'][index]
        b = doc['bufferViews'][a['bufferView']]
        start = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
        dtype = {5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
        return np.frombuffer(blob,dtype,a['count']*width,start).reshape(-1,width)

    reconstructed = bytearray(baseline)
    from soften_hock import subsequent
    shoulder = subprocess.check_output(['git','show','3dc5ef4:assets/tiger/'+path.name],cwd=path.parent)
    after = read(attrs['TEXCOORD_0'],2,shoulder).copy()
    # Reconstruct the shoulder first, then replay the hock wrap below.
    hock = (after[:,0]*2048<=700)&(after[:,1]*2048>=560)&(after[:,1]*2048<=860)
    after[hock] = read(attrs['TEXCOORD_0'],2)[hock]
    before = read(attrs['TEXCOORD_0'],2)
    read(attrs['TEXCOORD_0'],2,reconstructed)[:] = after
    from round_digits import shape
    shape(reconstructed,int(path.stem[-1]))
    from hock_flex import fold
    fold(reconstructed)
    assert subsequent(reconstructed,int(path.stem[-1])) == data
    v = read(attrs['POSITION'],3)
    f = read(p['indices'],1).reshape(-1,3)
    changed = (before!=after).any(1)
    x,y,z = v.T
    u,w = before.T*2048
    region = (x>.14)&(x<.73)&(y>.30)&(y<1.14)&(u>912)&(u<1215)&(w<437)
    assert region[f[changed[f].any(1)]].all()
    _,ids,n = np.unique(v,axis=0,return_inverse=True,return_counts=True)
    assert (n[ids.ravel()[changed]]==1).all()
    assert np.isfinite(after).all() and np.all((after>=0)&(after<=1))
    shifts = np.linalg.norm(after-before,axis=1)*2048
    assert shifts.max()<24 and shifts.max()>10
    def orientation(st):
        uv = st[f].astype(float)
        return np.sign(np.linalg.det(uv[:,1:]-uv[:,:1]))
    assert np.array_equal(orientation(before),orientation(after))
    print(path.name,'UVs changed',changed.sum(),'peak shift in texels',shifts.max())
    if samples_dir is not None:
        xyz = v[f].mean(1)
        x,y,z = xyz.T
        u,w = (before[f].mean(1)*2048).T
        selected = (x>.17)&(x<.59)&(y>.345)&(y<.97)&(abs(z)>.115)
        selected &= ((u<1536)&(w<500))|((u>=1171)&(u<=1514)&(w>=527)&(w<=671))
        verts,local = np.unique(f[selected],return_inverse=True)
        tri = local.reshape(-1,3)
        skin = read(attrs['JOINTS_0'],4)[verts]
        weights = read(attrs['WEIGHTS_0'],4)[verts]
        targets = np.array([read(t['POSITION'],3)[verts] for t in p['targets']])
        with (samples_dir/(path.stem+'.pose')).open('rb') as stream:
            assert stream.readline().strip().decode()==hashlib.sha256(data).hexdigest()
            samples=np.fromfile(stream,'<f4').reshape(120,len(targets)+12*len(doc['skins'][0]['joints']))
        maps = np.stack([uv[f[selected]] for uv in (before,after)]).astype(float)
        values = []
        for sample in samples:
            pose=sample[len(targets):].reshape(-1,4,3)
            points=v[verts]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
            mat=(pose[skin]*weights[:,:,None,None]).sum(1)
            points=np.einsum('ij,ijk->ik',points,mat[:,:3])+mat[:,3]
            a,b,c=points[tri].astype(float).transpose(1,0,2)
            e,g=b-a,c-a
            d=np.linalg.norm(e,axis=1)
            plane=np.stack([d,d*0,(e*g).sum(1)/d,np.linalg.norm(np.cross(e,g),axis=1)/d],1).reshape(-1,2,2)
            scale=np.linalg.svd(np.linalg.solve(plane,maps[:,:,1:]-maps[:,:,:1]),compute_uv=False)
            values.append(scale[:,:,0]/scale[:,:,1])
        scores=np.percentile(np.asarray(values).reshape(2,60,2,-1),95,axis=(1,3))
        print(len(tri),'triangles, Stalk and LookAround P95 before and after',scores)
        assert np.all(scores[:,1]<scores[:,0]) and scores[:,1].max()<2.8
    return baseline


def before_grooming(path, data):
    """Replay both later edits before comparing older foreleg and sole changes."""
    from groom_cheeks import groom
    from taper_lids import taper
    level = int(path.stem[-1])
    before = subprocess.check_output(['git','show','0a8441f:assets/tiger/'+path.name],cwd=path.resolve().parent)
    replay = bytearray(before)
    groom(replay,level)
    taper(replay,level)
    assert replay == prior_verified(path,data)
    return before


if __name__ == '__main__':
    for lod in range(3):
        path = Path(__file__).with_name(f'tiger-lod{lod}.glb')
        data = path.read_bytes()
        prior_verified(path,data,Path(sys.argv[1]))
