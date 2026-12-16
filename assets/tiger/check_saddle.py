"""Measure raster artifacts near the spine and contrast farther down the coat."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def check(movie):
    cmd = ['ffmpeg','-v','error','-xerror','-i',str(movie),'-pix_fmt','gray','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as reader:
        for name,length in [('Stalk',54),('LookAround',96)]:
            spikes,contrast,changes = [],[],[]
            previous = None
            for _ in range(length):
                raw = reader.stdout.read(2400*620)
                frame = np.frombuffer(raw,'u1').reshape(620,2,1200).astype(np.int16)
                # Detect one-row lines between brighter or darker neighbors.
                diff = np.diff(frame[74:304,:,310:820],axis=0)
                isolated = ((diff[1:]>20)&(diff[:-1]<-20))|((diff[1:]<-20)&(diff[:-1]>20))
                spikes.append(isolated.sum(axis=(0,2)))
                if previous is not None:
                    changes.append((previous!=isolated).sum(axis=(0,2)))
                previous = isolated
                # Broad stripe contrast in the lower, more front-facing patch.
                side = frame[320:492,:,335:735]
                contrast.append(abs(side[:,:,32:]-side[:,:,:-32]).mean(axis=(0,2)))
            a,b = np.mean(spikes,axis=0)
            c,d = np.mean(contrast,axis=0)
            print(movie,name,'mean one-row outliers',a,b,'32-pixel contrast',c,d)
            old,new = np.mean(changes,axis=0)
            print(name,'outlier mask changes per frame',old,new)
            assert new<old
            assert b<a and .90<d/c<1.10
        assert not reader.stdout.read(1) and reader.wait()==0


for item in sys.argv[1:] or [Path(__file__).with_name("saddle.mp4")]:
    check(item)
