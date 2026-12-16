"""Reconstruct the two low-detail underside sections and check animated fit."""
from check_hock_flex import Leg, normals, skin, np, Path, hashlib, sys
import subprocess


def fit(data):
    mesh = Leg(data)
    old = mesh.v.copy()
    offsets = {23:(-25,-13,13), 27:(-30,-17,-13), 39:(-16,-21,15), 41:(-28,-18,-15)}
    for i,delta in offsets.items():
        ids = np.flatnonzero((old==old[i]).all(1))
        assert len(ids)==2 and all(np.array_equal(a[ids[0]],a[ids[1]]) and abs(a[ids]).max()<1.e-7 for a in mesh.shapes)
        mesh.v[ids] += np.array(delta)*.001
        # The inner seam sits closer to the torso center after the move.
        mesh.w[ids,1:] *= .58 if i<30 else .78
        mesh.w[ids,0] = 1.-mesh.w[ids,1:].sum(1)
    # Preserve the artist's normal adjustment while carrying the change
    # in the area-weighted average across both copies of each seam.
    _,group = np.unique(old,axis=0,return_inverse=True)
    group = group.ravel()
    def unit(a):
        return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
    def smooth(v):
        a,b,c = v[mesh.faces].transpose(1,0,2)
        area = np.cross(b-a,c-a)
        total = np.zeros_like(v,dtype=float)
        for col in mesh.faces.T:
            np.add.at(total,group[col],area)
        return unit(total[group])
    moved = (old!=mesh.v).any(1)
    mesh.n[moved] = unit(mesh.n[moved]+(smooth(mesh.v)-smooth(old))[moved])
    return data


def load(level):
    path = Path(__file__).with_name(f'tiger-lod{level}.glb')
    mesh = Leg(path.read_bytes())
    with (Path(sys.argv[1])/(path.stem+'.paws')).open('rb') as f:
        assert f.readline().decode().strip()==hashlib.sha256(mesh.data).hexdigest()
        poses = np.fromfile(f,'<f4').reshape(1600,-1)
    return mesh,poses


def sections(mesh, poses, ids):
    # Sample at equal lateral offsets on the two sloping edges. The
    # aligned center vertices are shared by all levels in the bind pose.
    points = skin(mesh,np.array(ids).ravel(),poses).reshape(len(poses),2,3,3)
    center = points[:,:,1:2]
    end = points[:,:,[0,2]]
    span = abs(mesh.v[np.array(ids)[:,[0,2]],2])
    return center+(end-center)*(.020/span)[None,:,:,None]


if __name__=='__main__':
    fine,hi = load(0)
    new,lo = load(2)
    raw = subprocess.check_output(['git','show','5e4b4d7:assets/tiger/tiger-lod2.glb'],
                                  cwd=Path(__file__).resolve().parent)
    old = Leg(raw)
    from knuckles import raise_pad
    arch = fit(bytearray(raw))
    assert raise_pad(bytearray(arch))==new.data
    new = Leg(arch)
    moved = (new.v!=old.v).any(1)
    assert moved.sum()==8
    _,first,inv = np.unique(old.v,axis=0,return_index=True,return_inverse=True)
    for a in [new.v,new.n,new.j,new.w]:
        assert np.allclose(a[moved],a[first[inv.ravel()[moved]]],rtol=0,atol=1e-6)
    patch = new.faces[moved[new.faces].any(1)]
    ids,local = np.unique(patch,return_inverse=True)
    a,b = [normals(skin(m,ids,lo),local.reshape(-1,3)) for m in (old,new)]
    ratio = (a*b).sum(2)/(a*a).sum(2)
    print(len(patch),'faces, projected area ratios',ratio.min(),ratio.max())
    assert ratio.min()>.4 and ratio.max()<1.6
    ref = sections(fine,hi,[[134,135,136],[195,196,197]])
    for clip,part in [('Stalk',slice(400)),('LookAround',slice(400,800)),('blends',slice(800,None))]:
        results=[]
        for mesh in [old,new]:
            diff=sections(mesh,lo,[[23,25,27],[39,40,41]])-ref
            gap=np.linalg.norm(diff[part],axis=-1)*1000
            results.append([gap.mean(),np.percentile(gap,95),gap.max()])
        print(clip,'mean, p95, peak gap mm',np.round(results,3))
        assert np.all(np.array(results[1])<results[0])
