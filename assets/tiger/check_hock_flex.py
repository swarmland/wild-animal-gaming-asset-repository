"""Measure the two hocks in exported Godot poses, including direct blends."""
import hashlib
import sys
from hock_flex import Leg, fold, original, Path, np


def skin(mesh, ids, samples):
    n = len(mesh.shapes)
    matrices = samples[:,n:].reshape(len(samples),-1,4,3)
    deltas = np.stack([delta[ids] for delta in mesh.shapes])
    points = mesh.v[ids]+np.einsum('ti,ijk->tjk',samples[:,:n],deltas)
    m = (matrices[:,mesh.j[ids]]*mesh.w[ids][None,...,None,None]).sum(2)
    return np.einsum('tik,tikl->til',points,m[...,:3,:])+m[...,3,:]


def normals(points, faces):
    a,b,c = points[:,faces].transpose(2,0,1,3)
    return np.cross(b-a,c-a)


def check(path, data):
    before = Leg(original(path))
    from soften_hock import subsequent
    folded=fold(bytearray(before.data))
    assert subsequent(folded,int(path.stem[-1]))==data
    after = Leg(folded)  # isolate the earlier flexion revision
    with (Path(sys.argv[1])/(path.stem+'.paws')).open('rb') as stream:
        assert stream.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples = np.fromfile(stream,'<f4').reshape(1600,len(after.shapes)+12*len(after.names))
    moved = (before.uv!=after.uv).any(1)
    assert (before.v[moved,0]<-.44).all() and (before.v[moved,1]>.125).all()
    assert np.array_equal(before.uv[:,0],after.uv[:,0])
    assert np.abs(before.uv-after.uv).max()*2048<=6.001
    patch = after.faces[moved[after.faces].any(1)]
    def signed_area(mesh):
        uv = mesh.uv[patch].astype(float)
        return np.linalg.det(uv[:,1:]-uv[:,:1])
    ratio = signed_area(after)/signed_area(before)
    assert ratio.min()>.94 and ratio.max()<1.09
    changed = (before.w!=after.w).any(1)
    assert (after.w>=0.).all() and np.allclose(after.w.sum(1),1.,atol=1e-5)
    assert not changed[after.v[:,1]<.125].any()
    _,first,group = np.unique(after.v,axis=0,return_index=True,return_inverse=True)
    for stream in (after.j,after.w):
        assert np.array_equal(stream[changed],stream[first[group.ravel()[changed]]])
    tri = after.faces[changed[after.faces].any(1)]
    vertices,inv = np.unique(tri,return_inverse=True)
    faces = inv.reshape(-1,3)
    lo,hi,dot = 1.,1.,1.
    offsets = []
    for block in np.split(samples,16):
        x,y = [skin(mesh,vertices,block) for mesh in (before,after)]
        offsets.append(np.linalg.norm(y-x,axis=2)*1000)
        n0,n1 = [normals(p,faces) for p in (x,y)]
        a,b = [np.linalg.norm(n,axis=2) for n in (n0,n1)]
        lo = min(lo,(b/a).min())
        hi = max(hi,(b/a).max())
        dot = min(dot,((n0*n1).sum(2)/(a*b)).min())
    movement = np.concatenate(offsets)
    print(path.name,changed.sum(),'vertices, area ratio',lo,hi,'minimum normal dot',dot)
    print('LookAround max and blend max mm',movement[400:800].max(),movement[800:].max())
    coarse = path.stem.endswith('2')
    assert lo>(.70 if coarse else .80) and hi<1.22 and dot>.95
    assert movement[400:800].max() < (.8 if coarse else .001) and movement[800:].max()<25
    for sign,phase in [(1,100),(-1,300)]:
        mask = after.v[vertices,2]*sign>0
        delta = np.roll(movement[:400,mask],phase,axis=0)
        print('side',sign,'peak stance and swing mm',delta[:289].max(),delta[289:].max())
        x,y,z = after.v.T
        # Only the coarse mesh changes the earlier torso blend on the
        # upper ring. Check the rest of the leg separately during stance.
        lower = after.v[vertices[mask],1]<.34
        assert delta[:289,lower].max()<.01 and 18<delta[289:,lower].max()<21
        rings = []
        for level,eps in [(.107,.001),(.286,.001),(.36,.021)]:
            ids = np.flatnonzero((x<-.30)&(z*sign>0)&(abs(y-level)<eps))
            rings.append(ids[np.unique(after.v[ids],axis=0,return_index=True)[1]])
        def bend(mesh):
            centers = np.stack([skin(mesh,r,samples[:400]).mean(1)[:,:2] for r in rings],axis=1)
            segments = np.diff(centers,axis=1)
            sides = np.arctan2(segments[:,:,0],segments[:,:,1])
            return np.degrees(sides[:,1]-sides[:,0])
        print("peak absolute bend", bend(before).max(),bend(after).max())
        gain = np.roll(bend(after)-bend(before),phase)
        print('peak extra bend in profile',gain.max(),'degrees, ring counts',list(map(len,rings)))
        assert 56.<bend(after).max()<58.
    return before,after,samples


def profile(mesh,samples,levels,side):
    x,y,z = mesh.v.T
    out = []
    for level,eps in levels:
        ids = np.flatnonzero((x>-.82)&(x<-.28)&(z*side>0)&(abs(y-level)<eps))
        pair = ids[[x[ids].argmin(),x[ids].argmax()]]
        out.append(skin(mesh,pair,samples)[:,:,:2])
    return np.stack(out,2)


def compare(high,low,side):
    # Compare the front and back of the same leg in the lateral plane.
    # Project each interior high-detail sample to the closest coarse segment.
    fine = [(a,.001) for a in [.107,.137,.173,.206,.235,.261,.286,.31,.334,.36,.395]]
    coarse = [(.107,.001),(.206,.001),(.286,.001),(.36,.021),(.45,.026)]
    errors = []
    for i in [0,1]:
        ref = profile(high[i],high[2],fine,side)
        curve = profile(low[i],low[2],coarse,side)
        d = np.diff(curve,axis=2)
        a = ref[:,:,1:-1,None,:]-curve[:,:,None,:-1,:]
        t = (a*d[:,:,None]).sum(-1)/(d*d).sum(-1)[:,:,None]
        errors.append(np.linalg.norm(a-t.clip(0,1)[...,None]*d[:,:,None],axis=-1).min(-1)*1000)
    for label,part in [('Stalk',slice(400)),('LookAround',slice(400,800)),('blends',slice(800,None))]:
        old,new = [np.percentile(e[part],[95,100]) for e in errors]
        print('side',side,label,'p95/peak mm before',old.round(3),'after',new.round(3))
        assert new[1]<8
        if label!='LookAround':
            assert new[1]<old[1] and new[0]<old[0]


if __name__=='__main__':
    results = [check(path,path.read_bytes()) for path in sorted(Path(__file__).parent.glob('tiger-lod?.glb'))]
    for side in [-1,1]:
        compare(results[0],results[2],side)
