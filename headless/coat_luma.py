"""Measure frame-to-frame changes in mean luma added by the optional coat."""
import sys, subprocess
import numpy as np

def clips(path):
    with subprocess.Popen(['ffmpeg','-v','error','-i',path,'-vf','crop=960:480:240:96,scale=480:240','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE) as proc:
        for _ in range(4):
            yield np.frombuffer(proc.stdout.read(480*240*96),np.uint8).reshape(96,240,480).astype(float)
        assert not proc.stdout.read(1) and proc.wait()==0

for (a,b),name in zip(zip(clips(sys.argv[1]),clips(sys.argv[2])),['Stalk','LookAround','Trot','Listen']):
    delta=b-a
    brightness=delta.mean(axis=(1,2))
    step=np.diff(brightness)
    print(name,'mean abs change',round(np.abs(delta).mean(),3),'largest luma step',round(np.abs(step).max(),3),'at frame',np.argmax(np.abs(step))+1)
    assert np.mean(np.abs(delta))>0
