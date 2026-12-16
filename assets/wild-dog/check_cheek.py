"""Check the exported wild-dog cheek tufts using Blender's bundled Python and BVH."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_hock import prior_verified
import json, hashlib
import numpy as np
from mathutils.bvhtree import BVHTree

for lod, count in enumerate([310, 96, 12]):
    path = Path(__file__).parent / f'wild-dog-lod{lod}.glb'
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
    assert np.isfinite(v).all() and np.all((uv >= 0) & (uv <= 1))
    a, b, c = uv[faces].astype(float).transpose(1, 0, 2)
    assert np.all(np.abs(np.linalg.det(np.stack([b-a, c-a], axis=1))) > 1e-14)
    xyz, ids = np.unique(v, axis=0, return_inverse=True)
    f = ids.flatten()[faces]
    edges = np.sort(np.stack([f, np.roll(f, 1, axis=1)], axis=2).reshape(-1, 2))
    assert np.all(np.unique(edges, axis=0, return_counts=True)[1] == 2)
    print(path.name, len(faces), 'faces')
    import subprocess
    prior=subprocess.check_output(['git','show','3347ebb57ac8812d4fc6b0c144408c6ddea95a95:assets/wild-dog/'+path.name])
    oldend=20+int.from_bytes(prior[12:16],'little')
    old=json.loads(prior[20:oldend])
    assert old['animations']==gltf['animations']
    def original(i):
        buf=old['bufferViews'][i]
        off=oldend+8+buf.get('byteOffset',0)
        return prior[off:off+buf['byteLength']]
    def earlier(key,n):
        return np.frombuffer(original(old['accessors'][attrs[key]]['bufferView']),'<f4').reshape(-1,n)
    prev=earlier('POSITION',3)
    u,w=(earlier('TEXCOORD_0',2)*2048).T
    mask=(u>900)&(u<1210)&(w>709)&(w<890)&(prev[:,0]>.55)
    locks=np.flatnonzero(mask).reshape(-1,4)
    assert len(locks)==count
    # Only check_cheek's historical buffer comparison excludes the later eyelid pass.
    # check_blink_path.py verifies that revision separately.
    eyelid=((u>24)&(u<196)&(w>=138)&(w<168))|((u<16)&(w>139)&(w<160))
    # check_muzzle.py verifies the subsequent bridge and whisker displacement.
    muzzle=(prev[:,0]>.785)&(prev[:,1]>.60)&(prev[:,1]<.86)
    muzzle|=(u>=231.9)&(u<=240.1)&(w>=45.9)&(w<=92.1)&(prev[:,0]>.72)
    mutable=list(prim['targets'][0].values())+[attrs[k] for k in ['POSITION','NORMAL','COLOR_0','TEXCOORD_0']]
    mutable.extend(t['POSITION'] for t,k in zip(prim['targets'],gltf['meshes'][0]['extras']['targetNames']) if k.startswith(('Turn','Bob')))
    changed={gltf['accessors'][i]['bufferView'] for i in mutable}
    verified = prior_verified(path,data)
    for i,buf in enumerate(gltf['bufferViews']):
        off=end+8+buf.get('byteOffset',0)
        new=verified[off:off+buf['byteLength']]
        if i in changed:
            def outside(raw):
                region=mask|eyelid
                if i in [gltf['accessors'][attrs[key]]['bufferView'] for key in ('POSITION','NORMAL')]:
                    region=region|muzzle
                return np.frombuffer(raw,'u1').reshape(len(mask),-1)[~region]
            assert np.array_equal(outside(new),outside(original(i)))
        else:
            assert new==original(i)
    start=np.flatnonzero(np.all(np.isclose(uv*2048,[768,1056],atol=.002),axis=1))[0]
    last=start+[104*61,64*37,32*21][lod]
    shell=faces[np.isin(f,ids.ravel()[start:last]).all(1)]
    assert len(shell)==2*(last-start)-4
    def clearances(tree,groups,axis,fixed=False):
        result=[]
        for tuft in groups:
            direction=axis if fixed or tuft[0,2]>0 else -axis
            heights=[]
            for point in tuft:
                hit,_,_,dist=tree.ray_cast(point+.1*direction,-direction,.25)
                assert hit is not None
                heights.append((dist-.1)*1000.)
            result.append(heights)
        return np.array(result)
    static=BVHTree.FromPolygons(prev.tolist(),shell.tolist(),all_triangles=True)
    baseline=clearances(static,prev[locks],np.array([0.,0.,1.]))
    print('Original roots with exposed corners and hidden tips',sum(baseline[:,:3].max(1)>0),sum(baseline[:,3]<0))
    heights=[]
    vertices=np.unique(np.concatenate([shell.flatten(),locks.flatten()]))
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    tri=np.searchsorted(vertices,shell).tolist()
    indices=np.searchsorted(vertices,locks)
    misses=[]
    exposed=[]
    for sample in samples:
        pose=sample[len(targets):].reshape(-1,4,3)
        points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
        affine=(pose[skin]*weights[:,:,None,None]).sum(1)
        points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
        tree=BVHTree.FromPolygons(points.tolist(),tri,all_triangles=True)
        axis=pose[names.index(next(i for i,node in enumerate(gltf['nodes']) if node.get('name')=='head')),2].astype(float)
        axis/=np.linalg.norm(axis)
        groups=points[indices].copy()
        # Side selection uses rest space, including when the head turns.
        for side in (1,-1):
            selected=groups[side*v[locks[:,0],2]>0]
            heights.extend(clearances(tree,selected,axis*side,True))
        root=points[indices[:,:3]].mean(1)
        direction=points[indices[:,3]]-root
        lengths=np.linalg.norm(direction,axis=1)
        misses.append(0)
        for a,d,r in zip(root.tolist(),direction.tolist(),lengths):
            hit,normal,_,distance=tree.ray_cast(a,d,float(r))
            if hit is None or np.dot(normal,d)<=0:
                misses[-1]+=1
            else:
                exposed.append((r-distance)*1000)
    print("exposed length in mm, min/median/max",np.percentile(exposed,[0,50,100]))
    print(count,'tufts, misses per pose min/max',min(misses),max(misses),'total',sum(misses))
    distances=np.array(heights)
    print('Worst root and minimum tip along lateral axis in mm',distances[:,:3].max(),distances[:,3].min())
    assert len(distances)==count*120
    assert distances[:,:3].max()<0 and distances[:,3].min()>0
    assert not any(misses)
