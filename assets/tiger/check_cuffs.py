"""Compare the outer foreleg pigment against b6a5ae3, from the repository root."""
from pathlib import Path
import json, subprocess
import numpy as np


def unpack(data):
    stop = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:stop])
    color = doc['images'][0]['bufferView']
    parts = []
    for i, view in enumerate(doc['bufferViews']):
        start = stop + 8 + view.pop('byteOffset', 0)
        part = data[start:start + view.pop('byteLength')]
        if i == color:
            raw = subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0',
                '-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=part)
            image = np.frombuffer(raw,'u1').reshape(2048,2048,3)
        else:
            parts.append(part)
    del doc['buffers'][0]['byteLength']
    return doc,parts,image


for lod in range(3):
    path = Path('assets/tiger') / f'tiger-lod{lod}.glb'
    base = 'b6a5ae39716a20f0634e105194be2c4e8a802dad'
    old,parts,before = unpack(subprocess.check_output(['git','show',base+':'+str(path)]))
    new,latest,after = unpack(path.read_bytes())
    # Compare complete buffers at the texture revision, then verify that
    # today's base color still matches. Later lid and gait edits have separate checks.
    painted,buffers,rgb = unpack(subprocess.check_output(['git','show','193c07eab45c57b833ad27a33da1ff34a86a05dc:'+str(path)]))
    assert old == painted and parts == buffers
    assert np.array_equal(rgb,after)
    y,x = np.where((before != after).any(2))
    # check_join.py covers the later inner shoulder patches.
    join=(x>=1164)&(x<1522)&(y>=520)&(y<679)
    x,y=x[~join],y[~join]
    assert ((x>=786)&(x<887)&(((y>=132)&(y<258))|((y>=327)&(y<453)))).all()
    print(path.name, len(x), 'changed color texels')
    for offset in (0,195):
        # Scan across the orange coat from the old bars toward the front.
        for lo,hi in [(151,191),(191,225)]:
            def extent(rgb):
                patch = rgb[offset+lo:offset+hi,790:886,0].astype(float)
                # Trace the continuous core back from the old stripe. Ignore isolated hairs.
                core = (patch[:-2]+patch[1:-1]+patch[2:])/3 < 108
                columns = core.any(0)
                assert columns[-1]
                x = np.arange(np.flatnonzero(~columns)[-1]+1,len(columns))
                return int(x.min())+790, int(x.max())+790, len(x)
            a,b = extent(before),extent(after)
            assert 18 <= a[0]-b[0] <= 48 and a[1] == b[1]
            assert b[2] >= 42
            print(offset,lo,a,b)
