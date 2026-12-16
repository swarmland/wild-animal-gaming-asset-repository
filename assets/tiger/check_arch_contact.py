"""Run in background Blender with the same --paws samples as fit_arch.py."""
from pathlib import Path
import sys
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit_arch import load, skin, Leg, subprocess
sys.argv = [sys.argv[0],sys.argv[sys.argv.index('--')+1]]
mesh,poses = load(2)
old = Leg(subprocess.check_output(['git','show','5e4b4d7:assets/tiger/tiger-lod2.glb'],
                                 cwd=Path(__file__).resolve().parent))
from knuckles import raise_pad
old = Leg(raise_pad(bytearray(old.data)))
moved = (old.v!=mesh.v).any(1)
assert moved.sum()==8
# Include complete hind legs, the tail and all torso triangles reaching
# behind the center plane. Ignore pairs touching at a welded vertex.
faces = mesh.faces[(mesh.v[mesh.faces,0]<0).any(1)]
patch = moved[faces].any(1)
ids,local = np.unique(faces,return_inverse=True)
local = local.reshape(-1,3)
_,weld = np.unique(mesh.v[ids],axis=0,return_inverse=True)
groups = [set(row) for row in weld.ravel()[local]]
other = local.tolist()
changed = local[patch].tolist()
source = np.flatnonzero(patch)
def collisions(points):
    values = points.tolist()
    a = BVHTree.FromPolygons(values,changed,all_triangles=True)
    b = BVHTree.FromPolygons(values,other,all_triangles=True)
    return {(source[i],j) for i,j in a.overlap(b) if groups[source[i]].isdisjoint(groups[j])}
for label,part in [('Stalk',poses[:400]),('LookAround',poses[400:800]),('switches',poses[800:])]:
    counts=[]
    for block in np.split(part, len(part)//20):
        for points in skin(mesh,ids,block):
            counts.append(len(collisions(points)))
    print(label,len(part),'poses, peak nonadjacent overlaps',max(counts))
    assert max(counts)==0
