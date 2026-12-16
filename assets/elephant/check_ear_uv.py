"""Measure minimum directional color texel density on each exported ear."""
from pathlib import Path
import json
import re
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

        # Compare the rest-pose shell with the shader's quantized section lookup.
        n = [32,22,14][lod]
        m = np.flatnonzero(mask).reshape(-1,n)
        pairs = m[:,(-np.arange(n))%n]
        assert np.allclose(pix[m,0],pix[pairs,0])
        separation = np.linalg.norm(v[m]-v[pairs],axis=2)
        distance = 1185-pix[m,0] if a==1007 else pix[m,0]-1366
        source = Path(__file__).with_name('ear_light.gd').read_text()
        rows = np.array([[float(z) for z in t.split(',')] for t in re.findall(r'Vector4\(([\d.,]+)\)',source)])
        assert rows.shape == (37,4)
        if lod==0 and a==1007:
            measured = np.c_[pix[m[:,0],1],distance.min(1),distance.max(1),separation.max(1)]
            assert np.allclose(measured,rows,atol=1.e-6,rtol=0)

        def sample(col,scale):
            lut = np.interp(np.arange(146,478),rows[::-1,0],rows[::-1,col])
            lut = np.rint(lut*255/scale)*scale/255
            return np.interp(pix[m,1],np.arange(146,478),lut)

        lo, hi = sample(1,160), sample(2,160)
        t = np.clip((distance-lo)/np.maximum(hi-lo,1.),0,1)
        estimate = sample(3,.12)*np.sqrt(4*t*(1-t))*(1.35-.89*t)
        mm = 1000*abs(estimate-separation)
        print(lod,a,'error mm median p95 peak',np.percentile(mm,[50,95,100]))
        assert np.median(mm)<1 and np.percentile(mm,95)<10 and mm.max()<27
