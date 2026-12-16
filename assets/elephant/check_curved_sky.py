"""Check matched Walk, EarFan and optional lossless blink captures."""
from pathlib import Path
import numpy as np
import subprocess
import sys


def compare(path):
    cmd=['ffmpeg','-v','error','-xerror','-i',str(path),'-vf',
         'crop=1920:180:0:210','-f','rawvideo','-pix_fmt','gray','-']
    data = np.frombuffer(subprocess.check_output(cmd),'u1').reshape(144,180,2,960)
    for name,frames in [('Walk',data[:48]),('EarFan',data[48:])]:
        # A sharp horizontal band gives a large downward change in the
        # column-averaged profile just above the center of the pupil.
        patch = frames[:,43:99,:,448:512].astype(float)
        profile = patch.mean(axis=3)
        slope = (profile[:,:-5]-profile[:,5:]).max(1)
        peak = frames[:,:90,:,380:580].max(axis=(0,1,3))
        print(path.name,name,'median peak drop',np.median(slope,axis=0),'max Y',peak)
        assert np.median(slope[:,1])<np.median(slope[:,0])
        if name=='EarFan':
            assert peak[1]>175


def blink(folder):
    cmd=['ffmpeg','-v','error','-xerror','-i',str(folder/'%04d.png'),
         '-pix_fmt','rgb24','-f','rawvideo','-']
    rgb=np.frombuffer(subprocess.check_output(cmd),'u1').reshape(24,900,1440,3)
    delta=np.abs(rgb[:12].astype(np.int16)-rgb[12:]).max(axis=3)
    changed=(delta>8).sum(axis=(1,2)).reshape(6,2)
    print(folder.name,'open / closed',changed.tolist())
    assert (changed[:,0]>500).all() and not changed[:,1].any()


for item in sys.argv[1:] or [Path(__file__).with_name('curved-sky.mp4')]:
    path=Path(item)
    (blink if path.is_dir() else compare)(path)
