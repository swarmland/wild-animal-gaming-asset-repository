"""Check paired clips for coat detail and broad changes in exposure."""
from pathlib import Path
import subprocess
import numpy as np

path = Path(__file__).with_name('flank-coat.mp4')
with subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(path),
                       '-vf','scale=1536:480','-pix_fmt','gray','-f','rawvideo','-'],
                      stdout=subprocess.PIPE) as movie:
    for clip,frames in [('Trot',24),('Listen',96)]:
        measurements = []
        for _ in range(frames):
            pair = np.frombuffer(movie.stdout.read(1536*480), 'u1').reshape(480,1536)
            left,right = np.split(pair.astype(np.float32),2,axis=1)
            def contrast(side):
                # Avoid the ground and spine silhouettes. This still includes markings.
                crop = side[110:310,164:604]
                return sum(np.abs(np.diff(crop,axis=i)).mean() for i in (0,1))*.5
            measurements.append([contrast(left),contrast(right),np.mean(right-left)])
        old,new,offset = np.array(measurements).T
        step = np.abs(np.diff(offset)).max()
        print(clip,'mean neighbor difference',old.mean(),new.mean(),
              'peak step in mean effect',step,'mean brightness shift',offset.mean())
        assert new.mean()>old.mean() and abs(offset.mean())<6 and step<3
    assert movie.stdout.read(1)==b'' and movie.wait()==0
