"""Soften the protruding upper nasal wing while retaining the recessed nostril profile."""
from stalk_pitch import finish
from hock_flex import Leg, Path, np, subprocess

def round_wing(data,lod):
    if lod==2:  # The coarse profile already has a single edge here.
        return data
    mesh=Leg(data)
    u,v=(mesh.uv*2048).T
    before=mesh.v.copy()
    # Horizontal displacements in mm, symmetric around the nasal groove.
    edits=[[(43,1390,-2.5),(43,1376,1.15),(28,1390,.78),(43,1403,-.38),(57,1390,-.80)],
           [(46,1390,-2.7),(23,1390,.96),(46,1411,-.40),(46,1367,-1.90)]][lod]
    for col,row,mm in edits:
        ids=(np.abs(abs(u-768)-col)<.51)&(abs(v-row)<.55)
        assert ids.sum()==2 and all(not a[ids].any() for a in mesh.shapes)
        mesh.v[ids,0]+=mm*.001
    changed=(mesh.v!=before).any(1)
    faces=mesh.faces[changed[mesh.faces].any(1)]
    assert np.all(mesh.w[faces,0]==1.) and np.all(mesh.j[faces,0]==mesh.names.index("head"))
    def unit(a):
        return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1.e-12)
    def area(v):
        a,b,c=v[faces].astype(float).transpose(1,0,2)
        return np.cross(b-a,c-a)
    old,new=area(before),area(mesh.v)
    assert np.min((old*new).sum(1)/(old*old).sum(1))>.60
    delta=np.zeros_like(mesh.v,dtype=float)
    total=np.zeros_like(delta)
    a,b,c=before[mesh.faces].astype(float).transpose(1,0,2)
    for i in range(3):
        np.add.at(total,mesh.faces[:,i],np.cross(b-a,c-a))
        np.add.at(delta,faces[:,i],new-old)
    ring=np.unique(faces)
    assert all(not a[ring].any() for a in mesh.shapes)
    mesh.n[ring]=unit(mesh.n[ring]+unit(total[ring]+delta[ring])-unit(total[ring]))
    return data

if __name__=='__main__':
    import sys
    for lod in range(3):
        path=Path(__file__).with_name(f'tiger-lod{lod}.glb')
        base=subprocess.check_output(['git','show','15b4c25:assets/tiger/'+path.name],cwd=path.resolve().parent)
        out=finish(round_wing(bytearray(base),lod),lod)
        if '--apply' in sys.argv:
            assert path.read_bytes()==base or path.read_bytes()==out
            path.write_bytes(out)
        assert out==path.read_bytes()
        print(lod,'verified')
