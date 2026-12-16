"""Lay high tail tufts along the shaft, retaining every buried root."""
from check_hock import Leg, root, np, subprocess, sys
from groom_tail import tufts


def rake(data, level):
    if level==2:
        return data
    mesh=Leg(data)
    groups=tufts(mesh,level)
    tips=groups[:,3]
    center=mesh.v[groups[:,:3]].astype(float).mean(1)
    normal=mesh.n[tips].astype(float)
    shaft=mesh.v[tips]-center
    height=(shaft*normal).sum(1,keepdims=True)
    # Blend neighboring hairs in small groups. Keep the lower fringe.
    upper=((normal[:,1:2]+.12)/.83).clip(0,1)
    weight=upper*upper*(3-2*upper)
    wave=np.sin(163*center[:,:1]+98*center[:,2:])
    depth=height-weight*(.58+.08*wave)*np.maximum(0,height-.005)
    end=center+normal*depth+(shaft-normal*height)*(1-weight*(.17+.05*wave))
    lookup={tuple(pos):out for pos,out in zip(mesh.v[tips],end)}
    for i in np.flatnonzero(mesh.j[:,0]>=17):
        if tuple(mesh.v[i]) in lookup:
            mesh.v[i]=lookup[tuple(mesh.v[i])]
    return data


def original(path):
    return subprocess.check_output(['git','show','cd36329:assets/wild-dog/'+path.name],
                                   cwd=path.resolve().parent)


def before_rake(path,data):
    old=original(path)
    assert rake(bytearray(old),int(path.stem[-1]))==data
    return old


if __name__=='__main__':
    for level in range(3):
        path=root/f'wild-dog-lod{level}.glb'
        old=original(path)
        new=rake(bytearray(old),level)
        if sys.argv[1:]==['--write'] and old!=new:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert path.read_bytes()==new
        if level==2:
            continue
        a,b=Leg(old),Leg(new)
        tips=tufts(a,level)[:,3]
        moved=(a.v!=b.v).any(1)
        assert set(np.flatnonzero(moved))<=set(tips)
        f=a.faces[moved[a.faces].any(1)]
        def area(m):
            x,y,z=m.v[f].transpose(1,0,2)
            return np.cross(y-x,z-x)
        assert ((area(a)*area(b)).sum(1)>0).all()
        print(path.name,'changed tips',moved.sum(),'max displacement mm',
              np.linalg.norm(a.v-b.v,axis=1).max()*1000)
