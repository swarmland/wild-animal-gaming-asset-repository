"""Evaluate both hind legs in the 400 Godot samples of each behavior."""
from check_hock import Leg, root, poses
from soft_shin import before_shin
from flex_hock import flex, original
import numpy as np


def posed(mesh, ids, matrices):
    assert not any(np.any(a[ids]) for a in mesh.morph)
    mat = (matrices[:,mesh.j[ids]]*mesh.w[ids][None,...,None,None]).sum(2)
    return np.einsum('ik,tikl->til',mesh.v[ids],mat[...,:3,:])+mat[...,3,:]


def normals(points, faces):
    edges = points[:,faces[:,1:]]-points[:,faces[:,:1]]
    return np.cross(edges[:,:,0],edges[:,:,1])


for lod in range(3):
    path = root/f'wild-dog-lod{lod}.glb'
    before = Leg(original(path))
    after = Leg(before_shin(path, path.read_bytes()))
    assert flex(Leg(bytearray(before.data))) == after.data
    ids = np.flatnonzero((before.w!=after.w).any(1))
    assert len(ids)==[640,264,84][lod]
    assert np.all(after.w[ids]>=0.) and np.allclose(after.w[ids].sum(1),1.)
    tri = after.faces[np.isin(after.faces,ids).any(1)]
    vertices, remap = np.unique(tri,return_inverse=True)
    faces = remap.reshape(-1,3)
    matrices = poses(path)
    old, new = [posed(m,vertices,matrices) for m in (before,after)]
    distance = np.linalg.norm(new-old,axis=2)*1000
    assert distance[400:].max()<.001
    n0,n1 = [normals(p,faces) for p in (old,new)]
    a0,a1 = [np.linalg.norm(n,axis=2) for n in (n0,n1)]
    cosine = (n0*n1).sum(2)/(a0*a1)
    print(lod, 'area ratio', (a1/a0).min(),(a1/a0).max(),'min normal dot',cosine.min())
    assert (a1/a0).min()>.75 and (a1/a0).max()<1.25 and cosine.min()>.9
    for side, phase in [(-1,0),(1,200)]:
        leg = after.v[vertices,2]*side>0
        delta = np.roll(distance[:400,leg],phase,axis=0)
        # Compare ring centers near the pastern, hock and lower shin.
        x,y,z = after.v.T
        x,y,z = after.v.T
        ring = np.flatnonzero((x<-.24)&(abs(y-.080)<.002)&(z*side>0))
        assert len(ring)==[32,22,14][lod]
        clusters = [ring+len(ring)*j for j in [(0,5,10),(0,3,7),(0,1,3)][lod]]
        def bend(mesh):
            centers = np.stack([posed(mesh,ring,matrices[:400]).mean(1)[:,:2] for ring in clusters],axis=1)
            seg = np.diff(centers,axis=1)
            angle = np.arctan2(seg[:,:,0],seg[:,:,1])
            return np.degrees(angle[:,1]-angle[:,0])
        diff = np.roll(bend(after)-bend(before),phase)
        print(side,'peak displacement mm',delta.max(),'stance mm',delta[:177].max(),
              'added bend degrees',diff.max())
        assert delta[:177].max()<.01 and 12<delta.max()<18 and diff.max()>4
