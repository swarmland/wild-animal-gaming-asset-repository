"""Measure the direction of the visible grain below the eye in paired renders."""
from pathlib import Path
import subprocess
import sys
import numpy as np


def measure(path):
    # Crop both sides at once so the two views use identical video conversion.
    cmd = ['ffmpeg','-v','error','-xerror','-i',str(path),'-vf',
           'crop=2000:176:0:322','-pix_fmt','gray','-f','rawvideo','-']
    frames = np.frombuffer(subprocess.check_output(cmd),'u1').reshape(144,176,2,1000)
    for name, clip in [('Walk',frames[:48]),('EarFan',frames[48:])]:
        # At this focal length the former stretched strip crosses the center.
        patch = clip[:,:,:,438:562].astype(float)
        across = np.abs(patch[:,:,:,5:]-patch[:,:,:,:-5]).mean((1,3))
        down = np.abs(patch[:,5:]-patch[:,:-5]).mean((1,3))
        balance = np.minimum(across, down)/np.maximum(across, down)
        print(path.name, name, 'mean gray',patch.mean((0,1,3)).round(2),
              'horizontal',across.mean(0).round(2),'vertical',down.mean(0).round(2),
              'median balance',np.median(balance,0).round(3))


for film in sys.argv[1:] or [Path(__file__).with_name('cheek-grain.mp4')]:
    measure(Path(film))
