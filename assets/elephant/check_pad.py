"""Validate the separate elephant tip chart with NumPy and FFmpeg."""
from pathlib import Path
import json
import subprocess
import numpy as np

for lod, count in enumerate([40,28,20]):
    file = Path(__file__).with_name(f'elephant-lod{lod}.glb')
    data = file.read_bytes()
    end = 20 + int.from_bytes(data[12:16],'little')
    g = json.loads(data[20:end])
    prim = g['meshes'][0]['primitives'][0]

    def buffer(i):
        view = g['bufferViews'][i]
        start = end+8+view.get('byteOffset',0)
        return data[start:start+view['byteLength']]

    def read(i,width):
        acc = g['accessors'][i]
        dtype = {5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[acc['componentType']]
        return np.frombuffer(buffer(acc['bufferView']),dtype).reshape(-1,width)

    v = read(prim['attributes']['POSITION'],3)
    uv = read(prim['attributes']['TEXCOORD_0'],2)*[1536,1024]
    f = read(prim['indices'],1).reshape(-1,3)
    radius = np.linalg.norm(uv-[1233,728],axis=1)
    mask = radius < 99
    assert np.all(mask[f].all(1)==mask[f].any(1))
    faces = f[mask[f].all(1)]
    a,b,c = uv[faces].transpose(1,0,2)
    signed = np.linalg.det(np.stack([b-a,c-a],axis=1))
    expected = count*98**2*np.sin(2*np.pi/count)/2
    assert np.all(signed>0) and abs(signed.sum()/2-expected)<.05
    outside = uv[f[~mask[f].any(1)]]
    gaps = np.maximum(outside.min(1)-[1233,728],[1233,728]-outside.max(1))
    assert np.max(gaps,1).min()>116
    bridge = mask & (abs(v[:,2])<1.e-6) & (radius<95)
    assert bridge.sum()==6 and abs(np.ptp(uv[bridge,0])-140)<.01
    print(file.name,len(faces),"triangles",round(signed.sum()/2,2),"square texels")
    rim = np.flatnonzero(abs(radius-98)<.01)
    assert len(rim)==count
    shaft = np.array([np.flatnonzero((~mask)&(v==v[i]).all(1))[0] for i in rim])
    for im in g["images"]:
        raw = subprocess.check_output(["ffmpeg","-v","error","-i","pipe:0",
            "-pix_fmt","rgb24","-f","rawvideo","-"], input=buffer(im["bufferView"]))
        pixels = np.frombuffer(raw,"u1").reshape(1024,-1,3)
        def sample(ids):
            xy = uv[ids]*[pixels.shape[1]/1536,1]-.5
            x,y = np.floor(xy).astype(int).T
            a,b = (xy-np.floor(xy)).T[:,:,None]
            return ((1-b)*((1-a)*pixels[y,x]+a*pixels[y,x+1]) +
                    b*((1-a)*pixels[y+1,x]+a*pixels[y+1,x+1]))
        diff = abs(sample(rim)-sample(shaft)).max(1)
        print("Mean and peak channel delta",round(diff.mean(),2),round(diff.max(),2))
        assert diff.max() <= 1.0
