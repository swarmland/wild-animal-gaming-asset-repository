"""Compare fine detail and hair direction in paired Godot wrist close-ups."""
from pathlib import Path
import subprocess
import sys
import numpy as np

for path in sys.argv[1:] or [Path(__file__).with_name("wrist-flow.mp4")]:
    print(path)
    cmd=["ffmpeg","-v","error","-xerror","-i",str(path),"-vf","crop=1720:140:0:260",
         "-pix_fmt","gray","-f","rawvideo","-"]
    frames=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(144,140,2,860)
    for name,clip in [("Trot front",frames[:24]),("Trot rear",frames[24:48]),
                      ("Listen front",frames[48:96]),("Listen rear",frames[96:])]:
        # The hind shaft angles back from the foot pivot. Track it from
        # manually selected centers every six frames in the reference view.
        centers=[430]*(1+len(clip)//6)
        if name=="Trot rear": centers=[367,230,256,328,367]
        if name=="Listen rear": centers=[194,214,267,339,352,334,267,214,194]
        xs=np.interp(np.arange(len(clip)),np.arange(len(centers))*6,centers).astype(int)
        patch=np.stack([view[:,:,x-54:x+54] for x,view in zip(xs,clip)]).astype(float)
        # Fixed central sample around the tracked joint. Near-vertical
        # hairs create more contrast across the limb than along it.
        across=abs(patch[:,:,:,3:]-patch[:,:,:,:-3]).mean(axis=(1,3))
        down=abs(patch[:,3:]-patch[:,:-3]).mean(axis=(1,3))
        ratio=across.mean(0)/down.mean(0)
        shift=patch.mean(axis=(1,3))
        print(name,"across/down",ratio.round(2),"mean gray",shift.mean(0).round(2))
        assert np.isfinite(ratio).all() and abs(shift.mean(0)[1]-shift.mean(0)[0])<6
        if name!="Trot rear":
            assert ratio[1]>ratio[0]
        # The airborne rear leg swings obliquely through the frame.
        # A vertical direction test would misclassify that motion.
