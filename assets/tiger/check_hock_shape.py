"""Compare both directions of each lateral outline using Godot poses."""
from check_hock_flex import Leg, skin, normals, profile, Path, np, hashlib, sys
from soften_hock import prior, soften, hock_only


def load(level):
    p=Path(__file__).with_name(f'tiger-lod{level}.glb')
    mesh=Leg(p.read_bytes())
    with (Path(sys.argv[1])/(p.stem+'.paws')).open('rb') as f:
        assert f.readline().strip().decode()==hashlib.sha256(mesh.data).hexdigest()
        poses=np.fromfile(f,'<f4').reshape(1600,len(mesh.shapes)+12*len(mesh.names))
    return mesh,poses


def gap(points,line):
    edges=np.diff(line,axis=2)
    v=points[:,:,1:-1,None]-line[:,:,None,:-1]
    t=(v*edges[:,:,None]).sum(-1)/(edges*edges).sum(-1)[:,:,None]
    return np.linalg.norm(v-t.clip(0,1)[...,None]*edges[:,:,None],axis=-1).min(-1)


def turn(line):
    d=np.diff(line,axis=2)
    return abs(np.diff(np.degrees(np.arctan2(d[...,0],d[...,1])),axis=2))


high,poses=load(0)
low,samples=load(2)
old=Leg(prior(Path(__file__).with_name('tiger-lod2.glb')))
from stalk_pitch import finish
assert finish(soften(bytearray(old.data)),2)==low.data
low=Leg(hock_only(bytearray(old.data)))
assert np.array_equal(old.faces,low.faces) and len(low.faces)==4996
assert np.allclose(low.w.sum(1),1.,atol=1e-5) and low.w.min()>=0
moved=(old.v!=low.v).any(1)
assert moved.sum()==90
_,first,ids=np.unique(old.v,axis=0,return_index=True,return_inverse=True)
for values in [low.v,low.j,low.w]:
    assert np.array_equal(values[moved],values[first[ids.ravel()[moved]]])
tri=low.faces[moved[low.faces].any(1)]
vertices,local=np.unique(tri,return_inverse=True)
local=local.reshape(-1,3)
def area(mesh):
    uv=mesh.uv[tri].astype(float)
    return np.linalg.det(uv[:,1:]-uv[:,:1])
assert (area(old)*area(low)>0).all()
ratios=[]
for block in np.split(samples,16):
    a,b=[normals(skin(m,vertices,block),local) for m in (old,low)]
    ratios.append((a*b).sum(-1)/(a*a).sum(-1))
print('faces',len(tri),'projected area ratio',np.min(ratios),np.max(ratios))
assert np.min(ratios)>.4 and np.max(ratios)<1.7
fine=[(k,.001) for k in [.107,.137,.173,.206,.235,.261,.286,.31,.334,.36,.395]]
coarse=[(.107,.001),(.215,.019),(.29,.01),(.365,.023),(.45,.026)]
for side in [-1,1]:
    ref=profile(high,poses,fine,side)*1000.
    lines=[profile(m,samples,coarse,side)*1000. for m in (old,low)]
    for label,part in [('Stalk',slice(400)),('LookAround',slice(400,800)),('switches',slice(800,None))]:
        results=[]
        for line in lines:
            e=gap(ref[part],line[part])
            r=gap(line[part],ref[part])
            results.append([np.percentile(e,95),e.max(),r.max(),turn(line[part]).max()])
        a,b=np.array(results)
        print(side,label,'p95/peak, reverse peak mm, turn degrees',a.round(3),b.round(3))
        assert b[0]<a[0] and max(b[1:3])<max(a[1:3]) and b[3]<a[3]
