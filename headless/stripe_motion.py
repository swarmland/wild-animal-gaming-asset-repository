"""Measure directional stretch on the outer shoulders of these tightly packed GLBs."""
import json
from pathlib import Path
import numpy as np


def measure(path):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:end])

    def read(index, width):
        accessor = doc['accessors'][index]
        view = doc['bufferViews'][accessor['bufferView']]
        assert 'byteStride' not in view
        start = end + 8 + view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        dtype = {5121: 'u1', 5126: '<f4', 5123: '<u2', 5125: '<u4'}[accessor['componentType']]
        return np.frombuffer(data, dtype, width * accessor['count'], start).reshape(-1, width)

    mesh = doc['meshes'][0]['primitives'][0]
    faces = read(mesh['indices'], 1).reshape(-1, 3)
    attrs=mesh['attributes']
    vertices=read(attrs['POSITION'],3)
    triangles=vertices[faces]
    uv = read(mesh['attributes']['TEXCOORD_0'], 2)[faces]
    x, y, z = triangles.mean(axis=1).T
    u,w=(uv.mean(1)*2048).T
    region = (x > .17) & (x < .59) & (y > .345) & (y < .97) & (abs(z) > .115) & (((u < 1536) & (w < 500)) | ((u >= 1171) & (u <= 1514) & (w >= 527) & (w <= 671)))
    ids, tri = np.unique(faces[region],return_inverse=True)
    tri=tri.reshape(-1,3)
    joints=read(attrs['JOINTS_0'],4)[ids]
    weights=read(attrs['WEIGHTS_0'],4)[ids]
    positions=vertices[ids]
    prefix='/private/tmp/'+path.stem
    curves=np.fromfile(prefix+'.scap','<f4').reshape(120,2)
    poses=np.fromfile(prefix+'.pose','<f4').reshape(120,-1,4,3)
    morphs=np.array([read(t['POSITION'],3)[ids] for t in mesh['targets']])
    assert not np.any(morphs[:-2])
    dt=uv[region,1:]-uv[region,:1]
    values=[]
    for pose,coeff in zip(poses,curves):
        points=positions+np.einsum('i,ijk->jk',coeff,morphs[-2:])
        mat=(pose[joints]*weights[:,:,None,None]).sum(1)
        xyz=np.einsum('ij,ijk->ik',points,mat[:,:3,:])+mat[:,3,:]
        corners=xyz[tri]
        a,b=(corners[:,1:]-corners[:,:1]).transpose(1,0,2)
        length=np.linalg.norm(a,axis=1)
        y0=(a*b).sum(1)/length
        y1=np.linalg.norm(np.cross(a,b),axis=1)/length
        base=np.stack([length,np.zeros_like(length),y0,y1],axis=1).reshape(-1,2,2)
        scales=np.linalg.svd(np.linalg.solve(base,dt),compute_uv=False)
        values.append(scales[:,0]/scales[:,1])
    print(path, len(tri), 'P95 Stalk, LookAround', np.percentile(np.asarray(values).reshape(2,-1),95,axis=1))

if __name__ == '__main__':
    import sys
    for root in sys.argv[1:] or ['natural']:
        for lod in range(3):
            measure(Path(root)/'assets/tiger'/f'tiger-lod{lod}.glb')
