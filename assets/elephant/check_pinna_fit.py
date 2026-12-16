"""Check both animated rim outlines against LOD0 at matching poses."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from crown_uv import read
from fit_pinna import angle, error

folder=Path(__file__).resolve().parent
def motion(level,previous=False):
    path=folder/f'elephant-lod{level}.glb'
    data=path.read_bytes()
    mesh=data
    if previous:
        mesh=subprocess.check_output(['git','show','eaf8f41:assets/elephant/'+path.name],cwd=folder)
    v,uv,_=read(mesh)
    end=20+int.from_bytes(mesh[12:16],'little')
    g=json.loads(mesh[20:end])
    primitive=g['meshes'][0]['primitives'][0]
    attrs=primitive['attributes']
    def array(index,width):
        acc=g['accessors'][index]
        buf=g['bufferViews'][acc['bufferView']]
        offset=end+8+buf.get('byteOffset',0)+acc.get('byteOffset',0)
        dtype={5121:'u1',5123:'<u2',5126:'<f4'}[acc['componentType']]
        return np.frombuffer(mesh,dtype,acc['count']*width,offset).reshape(-1,width)
    with (Path(sys.argv[1])/(path.stem+'.earposes')).open('rb') as stream:
        assert stream.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        transforms=np.fromfile(stream,'<f4').reshape(576,-1)[:,1:].reshape(576,-1,4,3)
    u,w=(uv*[1536,1024]).T
    n=32 if level==0 else 14
    for lo,hi in [(1007,1198),(1355,1535)]:
        rim=np.flatnonzero((u>lo)&(u<hi)&(w>127)&(w<491)).reshape(-1,n)[:,n//2]
        for t in primitive['targets']:
            assert not array(t['POSITION'],3)[rim].any()
        joints=array(attrs['JOINTS_0'],4)[rim]
        weights=array(attrs['WEIGHTS_0'],4)[rim]
        matrices=(transforms[:,joints]*weights[None,:,:,None,None]).sum(axis=2)
        yield np.einsum('ij,tijk->tik',v[rim],matrices[:,:,:3])+matrices[:,:,3]

for side,(fine,before,after) in enumerate(zip(motion(0),motion(2,True),motion(2))):
    for label,section in [('Walk',slice(0,192)),('EarFan',slice(192,None))]:
        results=[]
        for coarse in (before,after):
            distances=[]
            bends=[]
            for a,b in zip(coarse[section],fine[section]):
                samples=(b[:-1,None]+np.arange(10)[None,:,None]*.1*np.diff(b,axis=0)[:,None]).reshape(-1,3)
                distances.append(error(a,samples))
                bends.append(angle(a).max())
            results.append([np.sqrt(np.mean(np.square(distances))),np.max(distances),np.max(bends)])
        print(side,label,'RMS mm, peak mm, peak angle',np.round(results,2))
        assert np.all(np.asarray(results[1])<np.asarray(results[0]))
