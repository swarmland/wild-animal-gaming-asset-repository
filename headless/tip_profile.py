"""Compare distal support distances at the 120 poses from scapula.gd.

The reference has seven distal rings of 16 vertices each. Follow its
moving axis, sampling 13 inclinations around 24 azimuths per pose.
Only the last 136 mm of the bind centerline is included.
"""
from pathlib import Path
import subprocess
import numpy as np
def mesh(i, current=False):
 data=Path(f'natural/assets/tiger/tiger-lod{i}.glb').read_bytes() if current else bytearray(subprocess.check_output(['git','-C','tiger-review','show',f'4065b51:assets/tiger/tiger-lod{i}.glb']))
 import json
 end=20+int.from_bytes(data[12:16],'little')
 doc=json.loads(data[20:end])
 p=doc['meshes'][0]['primitives'][0]['attributes']
 def read(k,w):
  a=doc['accessors'][p[k]];view=doc['bufferViews'][a['bufferView']]
  offset=end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(data,{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*w,offset).reshape(-1,w)
 pos=read('POSITION',3);j=read('JOINTS_0',4);w=read('WEIGHTS_0',4)
 uv=read("TEXCOORD_0",2)*2048
 sel=(uv[:,0]>=500)&(uv[:,0]<=612)&(uv[:,1]>426)&(uv[:,1]<484)&(pos[:,0]<-1.48)
 poses=np.fromfile(f'/private/tmp/tiger-lod{i}.pose','<f4').reshape(120,-1,4,3)
 mats=(poses[:,j[sel]]*w[sel][None,:,:,None,None]).sum(2)
 def posed():
  return np.einsum('ij,tijk->tik',pos[sel],mats[:,:,:3,:])+mats[:,:,3,:]
 return pos,uv,posed
pos,uv,ref=mesh(0)
fine=ref()
a,b=np.meshgrid(np.linspace(.0,1.28,13),np.arange(24)*np.pi/12)
dirs=np.array([-np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)]).reshape(3,-1)
axis=fine[:,0:16].mean(1)-fine[:,96:112].mean(1)
axis/=np.linalg.norm(axis,axis=1)[:,None]
z=np.cross(axis,[0,1,0]);z/=np.linalg.norm(z,axis=1)[:,None]
frame=np.stack([axis,np.cross(z,axis),z],axis=2)
rays=(frame@dirs).astype('f')
def outline(v):return (v@rays).max(1)
target=outline(fine)
pos,uv,coarse=mesh(2)

_,_,updated=mesh(2,True)
before=np.abs(outline(coarse())-target)*1000
after=np.abs(outline(updated())-target)*1000
for clip,frames in [('Stalk',slice(None,60)),('LookAround',slice(60,None)),('both',slice(None))]:
 for distances in [before[frames],after[frames]]:
  print(clip, "mean, p95, peak mm", distances.mean(),np.percentile(distances,95),distances.max())
 assert after[frames].mean()<before[frames].mean()
 assert after[frames].max()<before[frames].max()
