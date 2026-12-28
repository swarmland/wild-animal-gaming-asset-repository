"""Check the exported lid margins and their motion on the two carnivores."""
from pathlib import Path
import json
import numpy as np
import sys

for path in [file for directory in sys.argv[1:] for file in sorted(Path(directory).glob('*-lod?.glb'))]:
    dog=path.name.startswith('wild-dog')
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
    print(path.name, len(faces), 'faces, welded edges and UV areas OK')
    u,w=(uv*[2048,2048]).T
    change=read(prim['targets'][0]['POSITION'],3)
    rim=(abs(w-166)<.02)&(abs(u-110)<85)&(abs(change[:,1])>1e-7)
    radius=.019 if dog else .021
    for side in [-1,1]:
        edges=[]
        for direction in [-1,1]:
            use=np.flatnonzero(rim & (side*v[:,2]>0) & (direction*change[:,1]>0))
            edges.append(use[np.argsort(u[use])])
        top,bottom=edges
        assert len(top)==len(bottom) and len(top)>9
        upper=v[top];lower=v[bottom]
        assert np.allclose(upper[:,2], lower[:,2])
        x=upper[:,2]-side*(.0778 if dog else .084)
        height=upper[:,1]-lower[:,1]
        final=height+change[top,1]-change[bottom,1]
        assert height.min()>0 and final.max()<0
        assert np.all(change[top,1]<0) and np.all(change[bottom,1]>0)
        ratio=np.interp([-.75*radius,.75*radius],x,height)/height.max()
        print(side,'aperture 75% from center',np.round(ratio,3),'center mm',round(float(height.max()*1000),3))
    for name in ('GazeNegativeZ','GazePositiveZ'):
        idx=gltf['meshes'][0]['extras']['targetNames'].index(name)
        delta=read(prim['targets'][idx]['POSITION'],3)
        moving=np.abs(delta[:,2])>1e-8
        assert abs(np.abs(delta[:,2]).max()-.0025)<1e-6
        region=faces[moving[faces].any(axis=1)]
        def area(t):
            a,b,c=(v+t*delta)[region].transpose(1,0,2)
            return np.cross(b-a,c-a)
        base=area(0.)
        ratio=min(((area(t)*base).sum(axis=1)/(base*base).sum(axis=1)).min() for t in np.linspace(0,1,21))
        assert ratio>0
        print(name, len(region), 'triangles, minimum projected area ratio', round(float(ratio),3))
