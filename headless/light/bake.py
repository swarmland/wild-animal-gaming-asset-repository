"""Bake short-range occlusion from twelve Godot poses in background Blender."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

def bake(path):
    d=path.read_bytes()
    end=20+int.from_bytes(d[12:16],'little')
    g=json.loads(d[20:end])
    def arr(i,k):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    primitive=g['meshes'][0]['primitives'][0]
    attrs=primitive['attributes']
    v=arr(attrs['POSITION'],3)
    norm=arr(attrs['NORMAL'],3)
    joint=arr(attrs['JOINTS_0'],4)
    weights=arr(attrs['WEIGHTS_0'],4)
    faces=arr(primitive['indices'],1).reshape(-1,3)
    height={'elephant':3.2,'tiger':1.10,'wild-dog':.85}[path.parent.name]
    reach=height*.41
    poses=np.fromfile('/private/tmp/'+path.stem+'.occlusion','<f4').reshape(12,-1,4,3)
    assert poses.shape[1]==len(g['skins'][0]['joints'])
    # Deterministic cosine-weighted hemisphere samples around each skinned normal.
    samples=12
    hits=[]
    for k,pose in enumerate(poses):
        mat=(pose[joint]*weights[:,:,None,None]).sum(1)
        xyz=np.einsum('ij,ijk->ik',v,mat[:,:3,:])+mat[:,3,:]
        N=np.einsum('ij,ijk->ik',norm,mat[:,:3,:])
        N/=np.linalg.norm(N,axis=1)[:,None]
        T=np.cross(N,np.where((abs(N[:,1])>.93)[:,None],[1,0,0],[0,1,0]))
        T/=np.linalg.norm(T,axis=1)[:,None]
        B=np.cross(N,T)
        tree=BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True)
        start=[Vector(x) for x in (xyz+N*(.002*height)).tolist()]
        blocked=np.zeros(len(v))
        for j in range(samples):
            r=np.sqrt((j+.5)/samples)
            a=2.39996323*j+1.9416*k
            directions=(N*np.sqrt(1-r*r)+T*(r*np.cos(a))+B*(r*np.sin(a))).tolist()
            for i,(p,q) in enumerate(zip(start,directions)):
                dist=tree.ray_cast(p,Vector(q),reach)[3]
                if dist is not None:blocked[i]+=(1-dist/reach)**1.5
        hits.append(blocked/samples)
    # Reduce shading that only occurs briefly (ears, crossed paws and swinging tail).
    ao=np.mean(hits,axis=0)*.75+np.quantile(hits,.2,axis=0)*.25
    _,ids=np.unique(v,axis=0,return_inverse=True)
    ids=ids.reshape(-1)
    edges=np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    a,b=ids[edges].T
    for _ in range(2):
        base=np.bincount(ids,weights=ao)/np.bincount(ids)
        ao=(.52*base+.48*np.bincount(a,weights=base[b])/np.bincount(a))[ids]
    assert np.isfinite(ao).all()
    np.save('/private/tmp/'+path.stem+'-ao.npy',ao)
    print(path.stem,np.round(np.percentile(ao,[5,50,95,100]),3),flush=True)
for path in sorted(Path('natural/assets').glob('*/*.glb')):
    bake(path)
