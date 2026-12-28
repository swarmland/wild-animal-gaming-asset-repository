"""Measure RGB changes between matched 36-frame headless eye captures."""
from pathlib import Path
import subprocess,sys,numpy as np

def frames(path):
    with subprocess.Popen(['ffmpeg','-v','error','-i',str(Path(path)/'%04d.jpg'),'-frames:v','36','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as process:
        for _ in range(36):
            yield np.frombuffer(process.stdout.read(1440*900*3),'u1').reshape(900,1440,3)
        assert process.wait()==0
counts=[]
for a,b in zip(frames(sys.argv[1]),frames(sys.argv[2])):
    delta=np.abs(a.astype(np.int16)-b).max(2)
    counts.append(np.count_nonzero(delta>8))
for label,views in zip(['elephant','tiger','wild-dog'],np.asarray(counts).reshape(3,6,2)):
    print(label,'open',views[:,0],'closed',views[:,1])
    assert (views[:,0]>0).all() and (views[:,1]==0).all(), label
