"""Test the ivory atlas selection and the paired headless Godot recording."""
from pathlib import Path
import subprocess
import numpy as np
from crown_uv import read

root = Path(__file__).resolve().parent
for level in range(3):
    points,uv,faces = read((root/f'elephant-lod{level}.glb').read_bytes())
    coords = uv*[1536,1024]
    lo,hi = coords[faces].min(1),coords[faces].max(1)
    hit = (hi[:,0]>260)&(lo[:,0]<630)&(hi[:,1]>12)&(lo[:,1]<116)
    vertices = np.unique(faces[hit])
    xyz = points[vertices]
    # The two tusks occupy disjoint sides of the head. No triangle from
    # the trunk, eye, foot or cheek can sample this part of the atlas.
    assert len(vertices) == [1720,756,284][level]
    assert xyz[:,0].min()>1.5 and xyz[:,1].min()>1.39 and xyz[:,1].max()<2.30
    assert (np.abs(xyz[:,2])>.10).all()
    assert np.all((lo[hit]>[260,12]) & (hi[hit]<[630,116]))
    print(level,len(vertices),'socket and tusk vertices')

film=root/'luster.mp4'
records=[]
with subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(film),
                       '-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE) as proc:
    for frame in range(144):
        a,b = np.frombuffer(proc.stdout.read(1344*1176),np.uint8).reshape(2,588,1344)
        delta=b.astype(np.int16)-a
        records.append([(delta>9).sum(),(delta<-9).sum(),(b>=254).sum(),b.max()])
    assert not proc.stdout.read(1) and proc.wait()==0
for label,clip in [('Walk',records[:48]),('EarFan',records[48:])]:
    bright,dark,white,peak=np.array(clip).T
    print(label,'median brighter and darker',np.median(bright),np.median(dark),
          'peak near-white count',white.max(),'peak gray',peak.max())
    assert np.median(bright)>100 and np.median(dark)>100
    assert white.max()==0
