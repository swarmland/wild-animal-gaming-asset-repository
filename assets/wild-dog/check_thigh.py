"""Compare the same hind-leg triangles before and after the UV edit in Godot poses."""
from check_hock import Leg, before_thigh, root
import hashlib
from pathlib import Path
import sys
import numpy as np


def stretch(vertices, faces, uv):
    corners = vertices[:,faces]
    a = corners[:,:,1]-corners[:,:,0]
    b = corners[:,:,2]-corners[:,:,0]
    length = np.linalg.norm(a,axis=-1)
    height = np.linalg.norm(np.cross(a,b),axis=-1)/length
    along = (a*b).sum(-1)/length
    du = uv[:,0]/length[...,None]
    dv = (uv[:,1]-du*along[...,None])/height[...,None]
    # Frobenius norm squared divided by absolute determinant equals r + 1/r.
    q = (du*du+dv*dv).sum(-1)/abs(du[...,0]*dv[...,1]-du[...,1]*dv[...,0])
    return (q+np.sqrt(np.maximum(0,q*q-4)))*.5


for lod in range(3):
    path = root/f'wild-dog-lod{lod}.glb'
    model = Leg(path.read_bytes())
    old = Leg(before_thigh(path,model.data))
    changed = (old.uv!=model.uv).any(1)
    triangles = model.faces[changed[model.faces].any(1)]
    ids,inv = np.unique(triangles,return_inverse=True)
    faces = inv.reshape(-1,3)
    st = [m.uv[triangles].astype(float) for m in (old,model)]
    shapes = np.array([a[ids] for a in model.morph])
    n = len(shapes)
    with (Path(sys.argv[1])/(path.stem+'.paws')).open('rb') as f:
        assert f.readline().strip().decode()==hashlib.sha256(model.data).hexdigest()
        samples = np.fromfile(f,'<f4').reshape(800,n+22*12)
    for clip,part in zip(['Trot','Listen'],np.split(samples,2)):
        results = []
        for pose in np.split(part.astype(float),20):
            skin = pose[:,n:].reshape(-1,22,4,3)
            transforms = (skin[:,model.j[ids]]*model.w[ids][None,:,:,None,None]).sum(2)
            base = model.v[ids]+np.einsum('tk,kij->tij',pose[:,:n],shapes)
            points = np.einsum('tij,tijk->tik',base,transforms[:,:,:3])+transforms[:,:,3]
            results.append([stretch(points,faces,q[:,1:]-q[:,:1]) for q in st])
        values = np.concatenate(results,axis=1)
        p95 = np.percentile(values,95,axis=(1,2))
        print(lod,clip,len(faces),'P95',p95,'peak',values.max(axis=(1,2)))
        assert np.isfinite(values).all() and p95[1]<p95[0]
