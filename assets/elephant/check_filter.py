"""Compare high-frequency crown artifacts with broader forehead detail."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def measure(path):
    cmd = ['ffmpeg','-v','error','-xerror','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as reader:
        for name,length in [('Walk',48),('EarFan',96)]:
            peaks,folds = [],[]
            for _ in range(length):
                raw = reader.stdout.read(2400*530)
                view = np.frombuffer(raw,'u1').reshape(530,2,1200).astype(np.float32)
                # Horizontal second difference catches alternating bright and
                # dark dots. Use the upper center to avoid the moving ear tips.
                top = view[94:284,:,336:864]
                ripple = np.abs(np.diff(top,2,axis=2))
                peaks.append(np.percentile(ripple,99.9,axis=(0,2)))
                # A separate coarser measure where the hide faces the lens.
                skin = view[350:476,:,520:680]
                folds.append(abs(skin[8:]-skin[:-8]).mean(axis=(0,2)))
            old,new = np.mean(peaks,axis=0)
            a,b = np.mean(folds,axis=0)
            print(path.name,name,'crown',old,new,'forehead',a,b)
            assert new<old and .88<b/a<1.12
        assert not reader.stdout.read(1) and reader.wait()==0


for movie in sys.argv[1:] or [Path(__file__).with_name('skin-filter.mp4')]:
    measure(Path(movie))
