"""Measure the dark flecks on the wild dog temple in the LOD2 comparison."""
from pathlib import Path
import subprocess
import numpy as np

clip=Path(__file__).with_name('temple.mp4')
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(clip),'-pix_fmt','gray','-f','rawvideo','pipe:1'])
image=np.frombuffer(raw,'u1').reshape(120,720,2304)
for x in (68,1220):
    crop=image[68:105,184:352,x:x+172]
    counts=(crop<115).sum(axis=(1,2))
    print('previous' if x==68 else 'current',counts.min(),np.median(counts),counts.max())
    if x==68:
        assert counts.min()>400
    else:
        assert counts.max()<10
