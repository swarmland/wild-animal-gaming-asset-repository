"""Compare skinned poses with and without Inhale using sample_throat.gd output."""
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
    channels = gltf['meshes'][0]['extras']['targetNames']
    breath = channels.index('Inhale')
    delta = read(prim['targets'][breath]['POSITION'], 3)
    _, unique, inverse = np.unique(v, axis=0, return_index=True, return_inverse=True)
    assert np.array_equal(delta, delta[unique][inverse.flatten()])
    moved = np.any(delta != 0, axis=1)
    x,y,z = v[moved].T
    assert x.min() >= -.28 and x.max() <= .34 and y.min() >= .305 and y.max() <= .784
    faces = faces[moved[faces].any(axis=1)]
    vertices = np.unique(faces)
    faces = np.searchsorted(vertices, faces)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()

    def areas(points):
        a,b,c = points[faces].transpose(1,0,2)
        return np.cross(b-a,c-a)

    width = []
    least = np.inf
    for sample in samples:
        pose = sample[len(targets):].reshape(-1,4,3).astype(float)
        affine = (pose[skin]*weights[:,:,None,None]).sum(1)
        w = sample[:len(targets)].copy()
        expansion = w[breath]
        w[breath] = 0
        base = v[vertices].astype(float) + np.einsum('i,ijk->jk',w,targets)
        points = np.einsum('ij,ijk->ik',base,affine[:,:3])+affine[:,3]
        shift = np.einsum('ij,ijk->ik',delta[vertices],affine[:,:3])*expansion
        width.append(1000*np.ptp(shift[:,2]))
        a,b = areas(points), areas(points+shift)
        ratio = (a*b).sum(1)/(a*a).sum(1)
        assert np.isfinite(ratio).all() and ratio.min() > .8
        least = min(least, ratio.min())
    print(path.name, moved.sum(), 'moved vertices, minimum projected area ratio', least)
    print('maximum lateral displacement range in mm, Trot and Listen',max(width[:60]),max(width[60:]))
    assert 3 < max(width[:60]) < 8 and 10 < max(width[60:]) < 20
