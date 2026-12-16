"""Count isolated highlights on paired tail crops."""
import subprocess, sys
import numpy as np
from pathlib import Path

root = Path(__file__).resolve().parent
for path in sys.argv[1:] or [root/'tail-rake.mp4']:
    counts=[]
    with subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(path),
                           '-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE) as proc:
        for frame in range(120):
            raw=proc.stdout.read(2400*640)
            pair=np.frombuffer(raw,'u1').reshape(640,2,1200)
            upper=pair[40:320,:,240:940].astype(np.int16)
            spikes=(upper[1:-1]>175)&(upper[1:-1]-upper[:-2]>24)&(upper[1:-1]-upper[2:]>24)
            counts.append(spikes.sum((0,2)))
        assert not proc.stdout.read(1) and proc.wait()==0
    print(Path(path).name,'mean isolated highlights, before and after')
    for label,clip in [('Trot',counts[:24]),('Listen',counts[24:])]:
        print(label,np.mean(clip,axis=0).round(2))
