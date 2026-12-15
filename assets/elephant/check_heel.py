"""Check the elephant heel seam on the three embedded maps. Requires NumPy and FFmpeg."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np


def unpack(path):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    g = json.loads(data[20:end])
    def view(i):
        b = g['bufferViews'][i]
        start = end + 8 + b.get('byteOffset', 0)
        return data[start:start + b['byteLength']]
    maps = [view(image['bufferView']) for image in g['images']]
    streams = [view(a['bufferView']) for a in g['accessors']]
    return maps, streams


def seam(blob):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'pipe:0',
        '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], input=blob)
    image = np.frombuffer(raw, np.uint8).reshape(1024, -1, 3)
    rows = np.r_[39:237, 289:488]
    def sample(x):
        u = x * image.shape[1] / 1536 - .5
        i = int(u)
        return image[rows,i] * (1 - (u-i)) + image[rows,i+1] * (u-i)
    delta = np.abs(sample(726) - sample(974)).max(axis=1)
    return np.array([delta.mean(), delta.max()])


for lod in range(3):
    path = Path(__file__).parent / f'elephant-lod{lod}.glb'
    maps, streams = unpack(path)
    if len(sys.argv) > 1:
        previous, old = unpack(Path(sys.argv[1]) / path.name)
        assert old == streams, 'GLB accessor data changed'
        print(path.name, 'unchanged accessor data')
        print('previous', [seam(img).round(3).tolist() for img in previous])
    assert len(maps) == 3
    result = np.array([seam(img) for img in maps])
    print(path.name, 'mean and peak color, roughness and normal map differences', result.round(3).tolist())
    assert result[:,1].max() <= 1.01
