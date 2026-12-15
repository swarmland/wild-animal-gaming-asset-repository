"""Measure minimum directional color texel density on each exported ear."""
from pathlib import Path
import json
import numpy as np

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
    pix=uv*[1536,1024]
    for a,b in [(1007,1198),(1355,1535)]:
        mask=(pix[:,0]>=a)&(pix[:,0]<=b)&(pix[:,1]>=127)&(pix[:,1]<491)
        f=faces[mask[faces].all(1)]
        tri=v[f]
        du,dv=(pix[f][:,1:]-pix[f][:,:1]).transpose(1,0,2)
        e,g=(tri[:,1:]-tri[:,:1]).transpose(1,0,2)
        scale=np.linalg.norm(e,axis=1)
        twice=np.linalg.norm(np.cross(e,g),axis=1)
        basis=np.stack([scale,np.zeros_like(scale),(e*g).sum(1)/scale,twice/scale],1).reshape(-1,2,2)
        singular=np.linalg.svd(np.linalg.solve(basis,np.stack([du,dv],1)),compute_uv=False)
        lower=tri[:,:,1].mean(1)<2.06
        # Minimum singular value gives texels per metre in the most stretched direction.
        p5, median = np.percentile(singular[lower,1],[5,50])
        print(path.name, a, "lower ear p5 and median", round(p5,2), round(median,2))
        assert len(f) == [2364,1096,360][lod]
        assert np.all(twice>0) and np.all(singular[:,1]>0)
        assert p5>30 and median>87
        other = pix[faces[~mask[faces].all(1)]]
        intersects = (other.max(1)>=[a,127]) & (other.min(1)<=[b,490])
        assert not intersects.all(1).any()
