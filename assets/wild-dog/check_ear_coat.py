"""Check the Godot ear undercoat against the uncompressed texture coordinates."""
from pathlib import Path
import json
import numpy as np

for lod in range(3):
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
    x,y = (uv*2048).T
    q = (x[:,None]-1384)*np.array([32,22,14],np.float32)/272
    shell = (x>=1248)&(x<=1520)&(y<490)&(abs(q-np.round(q)).min(1)<.00002)
    # The two end caps have separate UVs. Reject any triangle split by the mask.
    inside = shell[faces]
    assert np.array_equal(inside.any(1),inside.all(1))
    for side in [False,True]:
        mask = shell & ((y>250)==side)
        triangles = faces[mask[faces].all(1)]
        points,ids = np.unique(v[triangles].reshape(-1,3),axis=0,return_inverse=True)
        f = ids.reshape(-1,3)
        edges = np.sort(np.stack([f,np.roll(f,-1,axis=1)],axis=2).reshape(-1,2))
        unique,n = np.unique(edges,axis=0,return_counts=True)
        print(path.name,side,len(points),len(triangles),len(unique),points.min(0),points.max(0))
        # Only the first and last rings can border the uncoated end caps.
        columns = [32,22,14][lod]
        boundary = points[unique[n==1]]
        assert len(triangles)==[1152,528,168][lod]
        assert n.max()==2 and len(boundary)==2*columns
        assert len(points)-len(unique)+len(triangles)==0
        for height in [points[:,1].min(),points[:,1].max()]:
            assert (boundary[:,:,1]==height).all(1).sum()==columns
        # Reassemble the full ear by welding shared positions across UV islands.
        match = np.isin(v.view('V12').ravel(),points.view('V12').ravel())
        merged = faces[match[faces].all(1)]
        assert len(merged)==len(triangles)+2*(columns-2)
        _,ids = np.unique(v[merged].reshape(-1,3),axis=0,return_inverse=True)
        f = ids.reshape(-1,3)
        edges = np.sort(np.stack([f,np.roll(f,-1,axis=1)],axis=2).reshape(-1,2))
        assert (np.unique(edges,axis=0,return_counts=True)[1]==2).all()
        assert (points[:,2]*(1 if side else -1)>0).all()
        assert points[:,1].min()>.78 and points[:,1].max()>1.04
