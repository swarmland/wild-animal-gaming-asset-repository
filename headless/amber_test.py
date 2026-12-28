import sys
import subprocess
import numpy as np
from pathlib import Path

for folder in sys.argv[1:]:
    cmd = ['ffmpeg', '-v', 'error', '-i', str(Path(folder)/'%04d.png'),
           '-frames:v','24','-f','rawvideo','-pix_fmt','rgb24','-']
    raw = subprocess.check_output(cmd)
    a,b = np.frombuffer(raw,'u1').reshape(2,12,900,1440,3)
    count = (np.abs(a.astype(np.int16)-b).max(3)>8).sum((1,2))
    print(folder, 'open', count[::2], 'closed', count[1::2])
    assert count[::2].min()>0 and count[1::2].max()==0
