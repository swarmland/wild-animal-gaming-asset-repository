"""Measure the paired head-tracking views in whisker-pads.mp4."""
from pathlib import Path
import subprocess
import sys
import numpy as np

path = sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('whisker-pads.mp4')
cmd = ['ffmpeg','-v','error','-xerror','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for clip,count in [('Stalk',54), ('LookAround',96)]:
        contrast,steps,nose = [],[],[]
        for i in range(count):
            data = proc.stdout.read(1728*420)
            pair = np.frombuffer(data,np.uint8).reshape(420,1728).astype(np.float32)
            a,b = np.split(pair,2,axis=1)
            steps.append((b-a).mean())
            if abs(.59+.64*np.sin(2*np.pi*i/count))<.08:
                nose.append(np.abs(a-b)[196:226,392:472].mean())
                # Sample vertical differences across the pale pads, clear of the nose.
                contrast.append([np.abs(im[286:336,240:624]-im[284:334,240:624]).mean()
                                 for im in (a,b)])
        old,new = np.mean(contrast,axis=0)
        step = np.max(np.abs(np.diff(steps)))
        print(clip,'frontal views',len(nose),'contrast',old,new,'nose MAE peak',max(nose),'mean step peak',step)
        assert len(nose)>=5 and new>old and max(nose)<3 and step<1
    assert not proc.stdout.read(1) and proc.wait()==0
