"""Verify the tiger nose chart and light response in a paired portrait capture."""
from pathlib import Path
import sys
import subprocess
import numpy as np
from hock_flex import Leg

root = Path(__file__).parent
for lod in range(3):
    mesh=Leg((root/f'tiger-lod{lod}.glb').read_bytes())
    u,v=(mesh.uv*2048).T
    points=mesh.v[(abs(u-768)<73)&(abs(v-1360)<78)]
    print(lod,len(points),'nasal vertices')
    assert len(points)>0 and (points[:,0]>1.12).all()
    assert (abs(points[:,1]-.965)<.05).all() and (abs(points[:,2])<.065).all()

for path in sys.argv[1:] or [root/'nose-light.mp4']:
    print(path)
    cmd=['ffmpeg','-v','error','-xerror','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for name,count in [('Stalk',54),('LookAround',96)]:
            glints=[]
            dark=[]
            for frame in range(count):
                data=proc.stdout.read(1640*640)
                pair=np.frombuffer(data,np.uint8).reshape(640,2,820)
                left,right=pair[210:460,0,170:650],pair[210:460,1,170:650]
                delta=right.astype(float)-left
                glints.append(np.partition(delta.ravel(),-200)[-200:].mean())
                # Hair and nostril recesses stay dark throughout the orbit.
                shade=left<25
                if shade.sum()>500:
                    dark.append(delta[shade].mean())
            print(name,'brightest 200 pixels, mean gain range',round(min(glints),2),round(max(glints),2),
                  'maximum mean shadow lift',round(max(dark),2))
            assert max(glints)>8 and np.ptp(glints)>3 and max(dark)<2
        assert not proc.stdout.read(1) and proc.wait()==0
