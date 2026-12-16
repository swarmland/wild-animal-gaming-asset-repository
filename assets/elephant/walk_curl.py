"""Add a traveling bend to the final five joints of the walking elephant."""
import json
from pathlib import Path
import subprocess
import numpy as np


def previous(path):
    return subprocess.check_output(['git','show','5959057:assets/elephant/'+path.name],
                                   cwd=path.resolve().parent)


def curl(data):
    buf=bytearray(data)
    end=20+int.from_bytes(buf[12:16],'little')
    doc=json.loads(buf[20:end])
    clip=next(c for c in doc['animations'] if c['name']=='Walk')
    def view(idx,size):
        a=doc['accessors'][idx]
        v=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'byteStride' not in v
        return np.frombuffer(buf,'<f4',size*a['count'],end+8+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
    for i,amplitude in enumerate([-0.083,-0.058,0.073,0.117,0.145]):
        node=next(j for j,n in enumerate(doc['nodes']) if n.get('name')=='trunk'+str(i+9))
        ch=next(c for c in clip['channels'] if c['target']==dict(node=node,path='rotation'))
        sampler=clip['samplers'][ch['sampler']]
        assert sum(s['output']==sampler['output'] for a in doc['animations'] for s in a['samplers'])==1
        time=view(sampler['input'],1).ravel().astype(float)
        q=view(sampler['output'],4)
        assert len(time)==193 and np.allclose(time,np.arange(193)/120)
        # As the shaft swings forward, the end trails behind it. Ease out
        # before the next foot approaches. Each joint follows 40 ms later.
        phase=time*2*np.pi/time[-1]-.15708*i+.90
        angle=amplitude*(.5+.5*np.cos(phase))**2
        s,c=np.sin(angle*.5),np.cos(angle*.5)
        x,y,z,w=q.T.astype(float)
        q[:]=np.stack([x*c-z*s,y*c+w*s,z*c+x*s,w*c-y*s],axis=1)
        q[-1]=q[0]
        assert np.allclose(np.linalg.norm(q,axis=1),1.,atol=1e-6)
        assert np.linalg.norm(q[1]+q[-2]-2*q[0])<.001
        assert np.linalg.norm(np.diff(q,axis=0),axis=1).max()<.005
    return bytes(buf)


if __name__=='__main__':
    import sys
    for i in range(3):
        path=Path(__file__).with_name(f'elephant-lod{i}.glb')
        from seat_tusks import seat
        from tail_swing import swing
        from shape_lobes import sculpt
        updated=sculpt(swing(seat(curl(previous(path)))))
        if sys.argv[1:]==['--write']:
            assert path.read_bytes() in (previous(path),updated)
            path.write_bytes(updated)
        assert updated==path.read_bytes()
        print(path.name,'Walk rotations verified')
