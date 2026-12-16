"""Fit two seven-sided rings to the finer tail envelope without changing the cap."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def fit(mesh):
    for start, gain, shift in [(2120, 1.025, 0.), (2127, 1.047, .28)]:
        ring = mesh.v[start:start+7]
        assert np.all(mesh.j[start:start+7,0] >= 17)
        assert not any(a[start:start+7].any() for a in mesh.morph)
        center = ring.mean(0)
        local = ring-center
        # Turn the second ring a fraction of one facet to stagger the corners.
        basis = np.cross(local[0], local[1])
        basis /= np.linalg.norm(basis)
        def rotate(v):
            return v*np.cos(shift)+np.cross(basis,v)*np.sin(shift)+np.outer(v@basis,basis)*(1-np.cos(shift))
        ring[:] = center+gain*rotate(local)
        if shift:
            normals = mesh.n[start:start+7]
            normals[:] = rotate(normals)
    return mesh.data


def before_brush(path, data):
    from steady_head import before_pitch
    data = before_pitch(path,data)
    from check_hock import Leg
    raw = subprocess.check_output(['git','show','bc6bd0f:assets/wild-dog/'+path.name],
                                  cwd=path.resolve().parent)
    trial = Leg(fit(Leg(bytearray(raw))))
    actual = Leg(data)
    for a,b in [(trial.v,actual.v),(trial.n,actual.n)]:
        assert np.allclose(a,b,rtol=0,atol=2.e-7)
        a[:] = b
    assert trial.data == data
    return raw


def skin(mesh, path, ids):
    poses = np.fromfile(path,'<f4').reshape(120,-1,4,3)
    mix = (poses[:,mesh.j[ids]]*mesh.w[ids][None,:,:,None,None]).sum(2)
    return np.einsum('ij,tijk->tik',mesh.v[ids],mix[:,:,:3,:])+mix[:,:,3,:]


if __name__ == '__main__':
    from check_hock import Leg, low, high
    folder = Path(sys.argv[1])
    old = Leg(before_brush(low,low.read_bytes()))
    new = Leg(low.read_bytes())
    fine = skin(Leg(high.read_bytes()),folder/(high.stem+'.pose'),slice(23654,23766))
    a,b = np.meshgrid(np.linspace(0,np.pi/2,19),np.arange(42)*np.pi/21)
    dirs = np.array([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)]).reshape(3,-1)
    x = fine[:,-16:].mean(1)-fine[:,:16].mean(1)
    x /= np.linalg.norm(x,axis=1)[:,None]
    z = np.cross(x,[0,1,0])
    z /= np.linalg.norm(z,axis=1)[:,None]
    rays = (np.stack([x,np.cross(z,x),z],axis=2)@dirs).astype('f')
    target = (fine@rays).max(1)
    def sample(mesh):
        return skin(mesh,folder/(low.stem+'.pose'),slice(2120,2141))
    prev,now = sample(old),sample(new)
    # Check the original pair of rings plus both neighboring sections.
    faces = new.faces[(new.faces.min(1)>=2113)&(new.faces.max(1)<2141)]-2113
    assert len(faces)==42
    def normals(mesh):
        points = skin(mesh,folder/(low.stem+'.pose'),slice(2113,2141))
        t = points[:,faces]
        return np.cross(t[:,:,1]-t[:,:,0],t[:,:,2]-t[:,:,0])
    assert ((normals(new)*normals(old)).sum(2)>0).all()
    for label,frames in [('Trot',slice(60)),('Listen',slice(60,None))]:
        scores=[]
        for points in [prev,now]:
            gap = abs((points@rays).max(1)-target)[frames]*1000
            scores.append([gap.mean(),np.percentile(gap,95),gap.max()])
        print(label,'mean, 95th percentile and peak mm',np.array(scores))
        assert np.all(np.array(scores[1])<scores[0])
