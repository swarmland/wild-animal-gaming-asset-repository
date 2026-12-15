"""Check the exported elephant trunk tip using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

for lod in range(3):
    path = Path(__file__).parent / f'elephant-lod{lod}.glb'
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

    xyz,ix,ids=np.unique(v,axis=0,return_index=True,return_inverse=True)
    ids=ids.flatten()
    names=gltf['meshes'][0]['extras']['targetNames']
    delta=read(prim['targets'][names.index('Probe')]['POSITION'],3)
    assert np.allclose(delta[ix][ids],delta)
    area=(xyz[:,0]>2.16)&(xyz[:,1]<.48)
    tri=ids[faces]
    tri=tri[area[tri].all(axis=1)]
    print(path.name,len(faces),'triangles, tip faces',len(tri))
    def normals(p):
        a,b,c=p[tri].transpose(1,0,2)
        return np.cross(b-a,c-a)
    base=normals(xyz)
    # Six midline vertices are shared between the two nasal rims.
    u,h = (uv*[1536,1024]).T
    bridge = ids[(abs(u-1297)<.001)&(h>881)&(h<887)&(v[:,0]>2.3)&(abs(v[:,2])<1.e-6)]
    assert len(bridge) == 6
    bridge = bridge[np.argsort(xyz[bridge,0])]
    adjacent = np.array([np.flatnonzero(np.isin(tri,[i,j]).sum(axis=1)==2)
                         for i,j in zip(bridge[:-1],bridge[1:])])
    assert adjacent.shape == (5,2)
    worst = 0.
    moving=np.linalg.norm(delta,axis=1)>0
    joint_names=[gltf['nodes'][n]['name'] for n in gltf['skins'][0]['joints']]
    assert np.all(read(attrs['JOINTS_0'],4)[moving,0]==joint_names.index('trunk11'))
    assert np.all(read(attrs['WEIGHTS_0'],4)[moving,0]>.9999)
    edges=[]
    for side in [-1,1]:
        selected=np.flatnonzero(area & ((xyz[:,0]-2.41)*side>.035))
        edges.append(selected[np.argmin(xyz[selected,1])])
    span=[]
    depths=[]
    for weight in np.linspace(0,1,21):
        pos=xyz+weight*delta[ix]
        tree=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
        bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tri[i]).intersection(tri[j])]
        span.append(np.linalg.norm(pos[edges[1]]-pos[edges[0]]))
        # A 12 mm probe centered on each passage must clear the rim.
        for side in [-1,1]:
            for angle in np.linspace(0,2*np.pi,12,endpoint=False):
                origin=(2.403+.006*np.cos(angle),.12,side*.034+.006*np.sin(angle))
                hit=tree.ray_cast(origin,(0,1,0),.28)[0]
                assert hit is not None
                depths.append(hit.y)
        if bad:
            print('intersections',len(bad),'first',pos[tri[list(bad[0])]])
            raise AssertionError('Intersection')
        cross = normals(pos)
        assert (np.sum(base*cross,axis=1)>0).all()
        unit = cross / np.linalg.norm(cross,axis=1,keepdims=True)
        a,b = unit[adjacent[:,0]],unit[adjacent[:,1]]
        angles = np.degrees(np.arccos(np.clip((a*b).sum(axis=1),-1.,1.)))
        worst = max(worst,float(angles.max()))
    print("Peak change in face normal across the septum (degrees)",round(worst,2))
    assert worst < [20.,27.,35.][lod]
    print('edge spacing mm',np.round(np.array(span)[[0,-1]]*1000,1),'minimum passage ray Y',round(min(depths),4))
    assert min(depths)>.291
    assert span[0]-span[-1]>.035 and np.all(np.diff(span)<0)
