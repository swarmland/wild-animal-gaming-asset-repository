import json,subprocess,numpy as np
from pathlib import Path
for lod in range(3):
    path=Path('assets/elephant')/f'elephant-lod{lod}.glb'
    d=bytearray(subprocess.check_output(['git','-C','elephant-review','show','afb0ae9:'+str(path)]))
    end=20+int.from_bytes(d[12:16],'little')
    g=json.loads(d[20:end])
    clip=next(c for c in g['animations'] if c['name']=='Walk')
    for ch in clip['channels']:
        t=ch['target']
        name=g['nodes'][t['node']].get('name','')
        if t['path']!='rotation' or not name.startswith('trunk'):continue
        j=int(name[5:])
        if j<6:continue
        idx=clip['samplers'][ch['sampler']]['output']
        a=g['accessors'][idx]
        assert a['count']==193 and 'max' not in a and 'min' not in a
        off=end+8+g['bufferViews'][a['bufferView']].get('byteOffset',0)
        q=np.frombuffer(d,'<f4',193*4,off).reshape(-1,4)
        # Ease the tip under, with the muscular bend reaching the end last.
        phase=np.linspace(0,2*np.pi,193)-.24*(j-6)
        angle=np.deg2rad([.7,1.6,2.9,4.2,5.1,5.8][j-6])*(1+.43*np.cos(phase-.55))
        c,s=np.cos(angle*.5),np.sin(angle*.5)
        x,y,z,w=q.T.astype(float)
        q[:]=np.stack([c*x+s*z,c*y+s*w,c*z-s*x,c*w-s*y],1)
        q[-1]=q[0]
        if not lod:print(j,(2*np.rad2deg(np.arcsin(q[:,1]))).min(),(2*np.rad2deg(np.arcsin(q[:,1]))).max())
    for base in ['natural','elephant-review']:(Path(base)/path).write_bytes(d)
