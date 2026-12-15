"""Measure shoulder texture stretch on poses exported by sample_throat.gd."""
from pathlib import Path
import json, sys, hashlib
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
    faces = read(prim['indices'], 1).reshape(-1, 3)
    x,y,_ = v.T
    uv = read(attrs['TEXCOORD_0'], 2).astype(float)*2048
    u,w = uv.T
    keep = (x>.145)&(x<.515)&(y>.275)&(y<.755)&(u<1350)&(w<480)
    faces = faces[keep[faces].all(1)]
    assert len(faces) == [1024,438,153][lod]
    texture = uv[faces][:,1:] - uv[faces][:,:1]
    vertices = np.unique(faces)
    faces = np.searchsorted(vertices, faces)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        digest=file.readline().strip().decode()
        assert digest==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()


    def stretch(points):
        a,b,c = points[faces].transpose(1,0,2)
        ab,ac = b-a,c-a
        d = np.linalg.norm(ab,axis=1)
        plane = np.stack([d,np.zeros_like(d),(ac*ab).sum(1)/d,
                          np.linalg.norm(np.cross(ab,ac),axis=1)/d],axis=1)
        high,low = np.linalg.svd(np.linalg.solve(plane.reshape(-1,2,2),texture),
                                 compute_uv=False).T
        return high/low

    ratios = []
    for sample in samples:
        pose = sample[len(targets):].reshape(-1,4,3).astype(float)
        affine = (pose[skin]*weights[:,:,None,None]).sum(1)
        w = sample[:len(targets)].copy()
        base = v[vertices].astype(float) + np.einsum('i,ijk->jk',w,targets)
        points = np.einsum('ij,ijk->ik',base,affine[:,:3])+affine[:,3]
        ratios.append(stretch(points))
    for name, values in [('Bind',stretch(v[vertices].astype(float))),
                         ('Trot',ratios[:60]),('Listen',ratios[60:])]:
        p95 = np.percentile(values,95)
        print(path.name,name,'p95',round(p95,2),'max',round(np.max(values),2))
        assert np.isfinite(values).all() and p95 < 9
