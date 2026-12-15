"""Check tiger paw loading and skinned sole trajectories against Godot samples."""
from pathlib import Path
import json, sys, hashlib
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
    path = Path(__file__).parent / f'tiger-lod{lod}.glb'
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    gltf = json.loads(data[20:end])
    prim = gltf['meshes'][0]['primitives'][0]
    attrs = prim['attributes']

    def read(index, size):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        dtype = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[acc['componentType']]
        return np.frombuffer(data, dtype, acc['count']*size, offset).reshape(-1, size)

    v = read(attrs['POSITION'], 3)
    uv = read(attrs['TEXCOORD_0'], 2)
    faces = read(prim['indices'], 1).reshape(-1, 3)
    bones = [gltf['nodes'][j]['name'] for j in gltf['skins'][0]['joints']]
    joints = read(attrs['JOINTS_0'],4)
    skin = read(attrs['WEIGHTS_0'],4)
    labels = gltf['meshes'][0]['extras']['targetNames']
    delta = np.stack([read(t['POSITION'],3) for t in prim['targets']])
    with (Path(sys.argv[sys.argv.index("--")+1]) / (path.stem+'.paws')).open('rb') as file:
        assert file.readline().strip().decode() == hashlib.sha256(data).hexdigest()
        samples = np.fromfile(file,'<f4').reshape(1600,len(labels)+12*len(bones))
    assert np.isfinite(samples).all()
    weights = samples[:,:len(labels)]
    pose = samples[:,len(labels):].reshape(1600,len(bones),4,3)
    assert not delta[:,v[:,1]<.006].any()
    # All four loads must be independent and preserve the soles through blending.
    for label,bone,offset in [('ForeNear','fore-1foot',0),('ForeFar','fore1foot',200),
                              ('HindNear','hind-1foot',100),('HindFar','hind1foot',300)]:
        index=labels.index('Load'+label)
        w=np.roll(weights[:400,index],offset)
        assert w.max()>.99 and w[290:].max()<.001
        assert .43<weights[400:800,index].min()<weights[400:800,index].max()<.63
        foot=(joints[:,0]==bones.index(bone))&(v[:,1]<.115)
        sole=foot&(v[:,1]<.005)
        assert sole.sum()>10
        band=foot&(v[:,1]>.02)&(v[:,1]<.05)
        spread=np.ptp((v+delta[index])[band,2])-np.ptp(v[band,2])
        compression=-delta[index,foot,1].min()
        # Reconstruct the deformed mesh in short batches, including all shapes.
        positions=[]
        for k in range(0,1600,40):
            points=v[foot]+np.einsum('ti,ijk->tjk',weights[k:k+40],delta[:,foot])
            affine=(pose[k:k+40,joints[foot]]*skin[foot][None,:,:,None,None]).sum(2)
            positions.append(np.einsum('tij,tijk->tik',points,affine[:,:,:3])+affine[:,:,3])
        p=np.concatenate(positions)
        stance=np.roll(p[:400],offset,axis=0)[:289,sole[foot],0]
        drift=abs(stance-stance[:1]+np.arange(289)[:,None]*.96/400).max()
        print(path.stem,bone,'spread, compression, slide, clearance mm',
              np.round(np.array([spread,compression,drift,p[:,:,1].min()])*1000,4))
        assert p[:,:,1].min()>0 and drift<.00025
        assert .006<spread<.02 and .005<compression<.009
        assert np.ptp(p[400:800,sole[foot]],axis=0).max()<.00025
        # Separate the four digit shells and the main pad by connectivity.
        # Weld texture splits before testing for nonadjacent triangle overlap.
        selected=faces[foot[faces].all(1)]
        _,source,ids=np.unique(v,axis=0,return_index=True,return_inverse=True)
        f=ids.reshape(-1)[selected]
        adj={}
        for tri in f:
            for vertex in tri:
                adj.setdefault(vertex,set()).update(tri)
        shells=[]
        while adj:
            todo=[next(iter(adj))]
            group=set()
            while todo:
                k=todo.pop()
                if k in group:
                    continue
                group.add(k)
                todo.extend(adj.pop(k)-group)
            shells.append(f[np.isin(f[:,0],list(group))])
        assert len(shells)==5
        shells.sort(key=lambda face:v[source[face],1].max(),reverse=True)
        parts=[]
        for shell in shells:
            verts,tri=np.unique(shell,return_inverse=True)
            parts.append((source[verts],tri.reshape(-1,3).tolist()))
        for load in np.linspace(0,1,21):
            trees=[]
            for verts,tri in parts:
                points=v[verts]+load*delta[index,verts]
                tree=BVHTree.FromPolygons(points.tolist(),tri,all_triangles=True)
                assert not any(a<b and not set(tri[a]).intersection(tri[b])
                               for a,b in tree.overlap(tree))
                trees.append(tree)
            assert all(trees[0].overlap(t) for t in trees[1:])
        print("All four toes meet the pad at 21 weights")
