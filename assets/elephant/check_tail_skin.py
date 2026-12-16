"""Check shared vertices at the rump and tail texture cuts with NumPy and FFmpeg."""
from pathlib import Path
import json
import numpy as np
import subprocess

for lod in range(3):
    path = Path(__file__).resolve().parent / f'elephant-lod{lod}.glb'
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
    ids = np.unique(v, axis=0, return_inverse=True)[1].flatten()
    u, w = (uv*[1536,1024]).T
    patch = (u>1204)&(u<1346)&(w>206)&(w<463)
    shaft = (u>713.9)&(u<1248.1)&(w>=516)&(w<=576)&(v[:,0]<-1.7)
    def pairs(left, right):
        a,b = np.flatnonzero(left), np.flatnonzero(right)
        _,i,j = np.intersect1d(ids[a], ids[b], return_indices=True)
        return a[i], b[j]
    rim = pairs(patch, ~patch)
    cut = pairs(shaft & (w==516), shaft & (w==576))
    assert patch[faces].all(1).sum() == (250,118,46)[lod]
    assert len(rim[0]) == (36,24,16)[lod]
    assert len(cut[0]) == (22,15,8)[lod]
    assert np.allclose(u[cut[0]], u[cut[1]])
    assert abs(np.ptp(u[cut[0]]) - 534) < .01
    assert len(gltf['images']) == 3
    for img, limit in zip(gltf['images'], (15,20,42)):
        buf = gltf['bufferViews'][img['bufferView']]
        start = end + 8 + buf.get('byteOffset', 0)
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'pipe:0',
            '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], input=data[start:start+buf['byteLength']])
        pixels = np.frombuffer(raw, np.uint8).reshape(1024, -1, 3)
        def sample(st):
            xy = st*[pixels.shape[1],1024] - .5
            x,y = np.floor(xy).astype(int).T
            a,b = (xy-np.floor(xy)).T[:,:,None]
            return ((1-b)*((1-a)*pixels[y,x]+a*pixels[y,x+1]) +
                    b*((1-a)*pixels[y+1,x]+a*pixels[y+1,x+1]))
        for label,(a,b) in [('rump',rim), ('tail',cut)]:
            delta = abs(sample(uv[a])-sample(uv[b])).max(axis=1)
            print(path.name, label, 'mean and peak', delta.mean(), delta.max())
            assert delta.max() <= (limit if label == 'rump' else .01)
