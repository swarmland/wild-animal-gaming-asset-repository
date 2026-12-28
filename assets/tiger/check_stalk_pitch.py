"""Compare matching Godot skin transforms from before and after the pitch edit."""
import hashlib
from hock_flex import Leg, np, Path, subprocess
import sys

for lod in range(3):
    path=Path(__file__).with_name(f'tiger-lod{lod}.glb')
    now=path.read_bytes()
    previous=subprocess.check_output(['git','show','2656228:assets/tiger/'+path.name],cwd=path.resolve().parent)
    mesh=Leg(now)
    def poses(folder,data):
        with (Path(folder)/(path.stem+'.paws')).open('rb') as f:
            assert f.readline().strip().decode()==hashlib.sha256(data).hexdigest()
            return np.fromfile(f,'<f4').reshape(1600,len(mesh.shapes)+12*len(mesh.names))
    old=poses(sys.argv[1],previous)
    new=poses(sys.argv[2],now)
    assert np.isfinite(new).all()
    assert np.array_equal(old[400:800], new[400:800])
    assert np.array_equal(old[:,:len(mesh.shapes)],new[:,:len(mesh.shapes)])
    a,b=[p[:,len(mesh.shapes):].reshape(1600,-1,4,3) for p in (old,new)]
    rest=[i for i,n in enumerate(mesh.names) if n not in ('head','ear1','ear-1')]
    assert np.array_equal(a[:,rest],b[:,rest])
    for name,point in [('muzzle',(1.157,.97,0)),('eye L',(1.024,1.111,.084)),('eye R',(1.024,1.111,-.084))]:
        tracks=[np.array([*point,1.])@poses[:400,mesh.names.index('head')] for poses in (a,b)]
        spans=[np.ptp(p[:,1])*1000 for p in tracks]
        print(lod,name,'vertical range (mm)',np.round(spans,2))
        assert .4*spans[0]<spans[1]<.75*spans[0]
        steps=np.linalg.norm(np.diff(tracks[1],axis=0,append=tracks[1][:1]),axis=1)
        assert steps[-1]<1.01*steps[:-1].max()
