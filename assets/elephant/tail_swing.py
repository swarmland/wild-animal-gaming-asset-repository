"""Add delayed sagittal motion to the existing five distal tail tracks."""
import json
from pathlib import Path
import subprocess
import numpy as np


def swing(data):
    buf=bytearray(data)
    end=20+int.from_bytes(buf[12:16],'little')
    model=json.loads(buf[20:end])
    for clip in model['animations']:
        count=0
        for ch in clip['channels']:
            name=model['nodes'][ch['target']['node']]['name']
            if not name.startswith('tail_'):
                continue
            assert ch['target']['path']=='rotation'
            i=int(name[-1])-1
            idx=clip['samplers'][ch['sampler']]['output']
            assert sum(s['output']==idx for a in model['animations'] for s in a['samplers'])==1
            acc=model['accessors'][idx]
            view=model['bufferViews'][acc['bufferView']]
            start=end+8+view.get('byteOffset',0)+acc.get('byteOffset',0)
            q=np.frombuffer(buf,'<f4',4*acc['count'],start).reshape(-1,4)
            phase=np.linspace(0,2*np.pi,len(q))
            if clip['name']=='Walk':
                # A smaller pulse follows each step, with a softer trailing brush.
                angle=[0,0,.012,-.017,.003][i]+[0,.002,.023,.046,.028][i]*np.sin(2*phase-.79*i+.5)
            else:
                assert clip['name']=='EarFan'
                # One lift and a smaller recoil, wrapped continuously at the loop.
                t=phase-2.12-.16*i
                pulse=np.exp(12*(np.cos(t)-1))-.47*np.exp(9*(np.cos(t-.61)-1))
                angle=[0,0,.012,-.017,.003][i]+[0,.008,.065,.093,.016][i]*pulse
            c,s=np.cos(angle/2),np.sin(angle/2)
            x,y,z,w=q.T.astype(float)
            q[:]=np.stack([x*c-z*s,y*c+w*s,z*c+x*s,w*c-y*s],axis=1)
            q[-1]=q[0]
            assert np.allclose(np.linalg.norm(q,axis=1),1.,atol=1e-6)
            assert np.linalg.norm(q[1]+q[-2]-2*q[0])<.001
            assert np.linalg.norm(np.diff(q,axis=0),axis=1).max()<.01
            count+=1
        assert count==5
    return bytes(buf)


if __name__=='__main__':
    for path in sorted(Path(__file__).parent.glob('elephant-lod?.glb')):
        old=subprocess.check_output(['git','show','a1def85:assets/elephant/'+path.name],cwd=path.resolve().parent)
        from shape_lobes import sculpt
        assert sculpt(swing(old))==path.read_bytes()
        print(path.name,'verified both loops against a1def85')
