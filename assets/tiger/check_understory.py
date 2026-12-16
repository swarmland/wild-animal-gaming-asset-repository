"""Compare matched strips in the Godot Web recording with ffmpeg and numpy."""
from pathlib import Path
import subprocess
import numpy as np

path = Path(__file__).with_name('understory.mp4')
with subprocess.Popen(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path),
                       '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                      stdout=subprocess.PIPE) as video:
    samples = []
    for frame in range(150):
        pair = np.frombuffer(video.stdout.read(1440*1000), np.uint8).reshape(2,500,1440)
        delta = pair[1].astype(np.int16) - pair[0]
        samples.append([(np.abs(delta[:66])>10).mean(),
                        (delta[228:]>8).mean(), (delta[228:]<-8).mean()])
    assert not video.stdout.read(1)
    assert video.wait() == 0
for clip, values in [('Stalk',samples[:54]), ('LookAround',samples[54:])]:
    upper, lighter, darker = np.median(values,axis=0)
    print(clip, 'median fractions changed above ground, lighter below, darker below',
          np.round([upper,lighter,darker],5))
    assert upper < .01 and lighter > .005 and darker > .005
