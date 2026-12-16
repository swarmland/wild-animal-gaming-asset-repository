"""Compare matched Godot bridge close-ups, including nose and eye controls."""
from pathlib import Path
import subprocess
import sys
import numpy as np

for path in sys.argv[1:] or [Path(__file__).with_name("guard-grain.mp4")]:
    command = ["ffmpeg","-v","error","-xerror","-i",str(path),"-pix_fmt","gray","-f","rawvideo","-"]
    with subprocess.Popen(command,stdout=subprocess.PIPE) as proc:
        print(path)
        for name, count in [("Trot",24),("Listen",96)]:
            shifts = []
            for i in range(count):
                pixels = proc.stdout.read(1840*700)
                pair = np.frombuffer(pixels,np.uint8).reshape(700,2,920).astype(np.float32)
                diff = pair[:,1]-pair[:,0]
                shifts.append(diff.mean())
                if name=="Trot" and i==6:
                    # Background just outside the upper face in three-quarter view.
                    noise = pair[122:144,:,356:377].std((0,2))
                    print("profile background deviation",noise)
                    assert noise[1]<1
                if name == "Listen" and i == 0:
                    # Frontal view, short hairs above the nose.
                    patch = pair[250:455,:,356:564]
                    detail = np.abs(patch[:,:,2:]-patch[:,:,:-2]).mean((0,2))
                    nose = abs(diff[623:680,387:530]).mean()
                    eye = abs(diff[15:64,90:164]).mean()
                    print("two-pixel contrast",detail,"nose and eye differences",nose,eye)
                    assert detail[1]>detail[0] and nose<3 and eye<3
            peak = np.abs(np.diff(shifts)).max()
            print(name,"peak frame change in mean shift",peak)
            assert peak<1
        assert not proc.stdout.read(1) and proc.wait()==0
