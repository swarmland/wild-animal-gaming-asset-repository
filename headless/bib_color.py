"""Measure base color mismatch at tiger chest UV splits."""
from pathlib import Path
import json, sys
import numpy as np


for lod, count in enumerate([550, 140, 0]):
    path = Path(sys.argv[1]) / f'tiger-lod{lod}.glb'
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


    import subprocess
    tex=gltf['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    view=gltf['bufferViews'][gltf['images'][gltf['textures'][tex]['source']]['bufferView']]
    offset=end+8+view['byteOffset']
    raw=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=data[offset:offset+view['byteLength']])
    image=np.frombuffer(raw,'u1').reshape(2048,2048,3).astype(float)
    pix=uv*2048
    # Match the torso atlas to the corresponding leg texel across UV splits.
    index = ids.reshape(-1)
    leg = {}
    for i in np.flatnonzero(pix[:,0] < 1350):
        leg.setdefault(index[i], i)
    diff=[]
    for i in np.flatnonzero((pix[:,0]>1540)&(v[:,0]>.32)&(v[:,0]<.72)&(v[:,1]<.8)):
        k = leg.get(index[i])
        if k is not None:
            x,y=pix[[i,k]].astype(int).T
            a,b=image[y,x]
            diff.append(np.abs(a-b).mean())
    print(len(diff),'split points, mean absolute RGB difference',round(np.mean(diff),2))
