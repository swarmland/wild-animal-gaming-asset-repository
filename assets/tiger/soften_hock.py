"""Redistribute the LOD2 hock bend without changing topology or the sole."""
from stalk_pitch import finish
from hock_flex import Leg, Path, np, json, subprocess


def soften(data):
    from fit_arch import fit
    from knuckles import raise_pad
    return raise_pad(fit(hock_only(data)))


def hock_only(data):
    mesh=Leg(data)
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    attrs=doc['meshes'][0]['primitives'][0]['attributes']
    a=doc['accessors'][attrs['NORMAL']]
    b=doc['bufferViews'][a['bufferView']]
    normals=np.frombuffer(data,'<f4',3*a['count'],end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    rest=mesh.v.copy()
    x,y,z=rest.T
    # Rear and anterior offsets (mm), then transfers to the thigh (per mille).
    # Blend around each ring so the duplicated seam vertices remain identical.
    rows=[(.206,.001,[-10.4,10.2,13.6],[-14.2,21.,23.1],-19.),
          (.286,.001,[0.,3.5,-10.],[1.1,7.7,-27.9],-11.),
          (.37,.02,[-9.8,-16.3,.6],[-12.5,-11.3,8.9],3.)]
    for level,eps,rear,front,dv in rows:
        ids=np.flatnonzero((x<-.3)&(x>-.8)&(abs(y-level)<eps))
        assert len(ids)==30 and not any(m[ids].any() for m in mesh.shapes)
        u=x[ids].astype(float)
        t=((u-u.min())/np.ptp(u))[:,None]
        delta=((1-t)*rear+t*front)*.001
        mesh.v[ids,:2]+=delta[:,:2]
        mesh.uv[ids,1]+=dv/2048
        first=1. if level==.206 else -1.
        mesh.w[ids,0]+=first*delta[:,2]
        mesh.w[ids,1]-=first*delta[:,2]
    # Carry over the change in area-weighted normals, welded at both cuts.
    _,group=np.unique(rest,axis=0,return_inverse=True)
    group=group.flatten()
    def unit(v):
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
    def average(v):
        a,b,c=v[mesh.faces].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        total=np.zeros_like(v,dtype=float)
        for i in range(3):
            np.add.at(total,group[mesh.faces[:,i]],n)
        return unit(total[group])
    moved=(rest!=mesh.v).any(1)
    normals[moved]=unit(normals[moved]+(average(mesh.v)-average(rest))[moved])
    return data


def prior(path):
    return subprocess.check_output(['git','show','ff75f93:assets/tiger/'+path.name],cwd=path.resolve().parent)


def subsequent(data,lod):
    from center_iris import center
    from round_tip import round_tip
    from knuckles import raise_pad
    result=center(bytearray(data),lod)
    from round_naris import round_wing
    return finish(soften(round_tip(result)) if lod==2 else round_wing(raise_pad(result),lod),lod)


if __name__=='__main__':
    path=Path(__file__).with_name('tiger-lod2.glb')
    assert finish(soften(bytearray(prior(path))),2)==path.read_bytes()
