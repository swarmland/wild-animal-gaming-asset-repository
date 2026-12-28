"""Add a travelling bend to the 12 local rotations of a freshly generated elephant."""
from pathlib import Path
import json
import numpy as np

def shape(path):
    data=bytearray(path.read_bytes())
    end=20+int.from_bytes(data[12:16],"little")
    gltf=json.loads(data[20:end])
    changed=set()
    for clip in gltf['animations']:
        for channel in clip['channels']:
            target=channel['target']
            name=gltf['nodes'][target['node']]['name']
            if not name.startswith('trunk') or target['path']!='rotation':
                continue
            k=int(name[5:])
            sampler=clip['samplers'][channel['sampler']]
            acc=gltf['accessors'][sampler['output']]
            view=gltf['bufferViews'][acc['bufferView']]
            offset=end+8+view.get('byteOffset',0)+acc.get('byteOffset',0)
            assert offset not in changed
            changed.add(offset)
            q=np.frombuffer(data,'<f4',4*acc['count'],offset).reshape(-1,4)
            assert np.abs(q[:,[0,2]]).max()<1e-5
            phase=np.linspace(0.,2*np.pi,len(q))
            t=k/11.
            pitch=2*np.arctan2(q[:,1],q[:,3]).astype(float)
            if clip['name']=='Walk':
                # Counter the head sway with a transverse bend. Let the distal
                # end lag the base as it changes direction at either extreme.
                roll=(.003+.025*t)*np.sin(phase-1.95*t+.44)
                pitch+=.036*t**3*np.sin(phase-2.98)+.015*t**2*np.sin(2*phase-.82)
            else:
                # Start lifting at the base. Reduce flexion near joint six
                # and let the tip finish curling after the head turns.
                lag=.76*(t-.35)
                scale=[.85,.93,1.,1.,.93,.91,.89,.91,.96,.99,.98,.89][k]
                pitch=-.074*scale*(1-np.cos(phase-lag))
                pitch-=.048*t**4*np.sin(phase-3.62)*np.sin(phase/2)**2
                roll=(.002+.041*t*t)*np.sin(phase-2.15*t)*np.sin(phase/2)**2
            # Bind coordinates are Z-up. Compose local X roll with Y flexion.
            x,y=roll*.5,pitch*.5
            q[:]=np.stack([np.sin(x)*np.cos(y),np.cos(x)*np.sin(y),
                           -np.sin(x)*np.sin(y),np.cos(x)*np.cos(y)],axis=1)
            q[-1]=q[0]
            assert np.allclose(np.linalg.norm(q,axis=1),1.)
    assert len(changed)==24
    path.write_bytes(data)

if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        shape(Path(f))
