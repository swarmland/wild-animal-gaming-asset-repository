"""Add two distal trunk joints to the 37-joint elephant export."""
import json
import struct
import numpy as np


def bend(data):
    end=20+int.from_bytes(data[12:16],'little')
    g=json.loads(data[20:end])
    binary=bytearray(data[end+8:])
    assert len(binary)==g['buffers'][0]['byteLength']
    skin=g['skins'][0]
    names=[g['nodes'][i]['name'] for i in skin['joints']]
    assert len(names)==37 and names[22]=='trunk11'
    attrs=g['meshes'][0]['primitives'][0]['attributes']
    def read(i,n):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        return np.frombuffer(binary,{5121:'u1',5126:'<f4'}[a['componentType']],n*a['count'],
                             b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    def bind():
        v=read(attrs['POSITION'],3)
        joints=read(attrs['JOINTS_0'],4)
        w=read(attrs['WEIGHTS_0'],4)
        # The nasal passages and both probe lobes move as a unit. Each
        # of the two bands above them blends smoothly across its pivot.
        ids=np.flatnonzero((joints[:,0]==22)&(v[:,1]<.65))
        assert np.all(w[ids,0]==1.)
        h=v[ids,1]
        first=np.clip((.65-h)/.20,0.,1.)
        last=np.clip((.499-h)/.152,0.,1.)
        joints[ids,:3]=[38,37,22]
        w[ids,0],w[ids,1],w[ids,2]=last,first-last,1.-first
        assert np.all(w[ids]>=0.)
        order=np.argsort(-w[ids],axis=1)
        joints[ids]=np.take_along_axis(joints[ids],order,axis=1)
        w[ids]=np.take_along_axis(w[ids],order,axis=1)
    bind()
    a=g['accessors'][skin['inverseBindMatrices']]
    inverse=read(skin['inverseBindMatrices'],16).reshape(-1,4,4).copy()
    base=inverse[22].copy()
    parent=skin['joints'][22]
    appended=[]
    for i,(x,y) in enumerate([(2.326,.55),(2.36,.423)]):
        m=base.copy()
        m[3]=[-x,0,-y,1.]
        new=len(g['nodes'])
        g['nodes'][parent]['children']=[new]
        g['nodes'].append(dict(name='trunk'+str(12+i),translation=(base[3,:3]-m[3,:3]).tolist()))
        skin['joints'].append(new)
        parent=new
        base=m
        appended.append(m)
    # Relocate the inverse bind block, keeping all other buffer offsets.
    b=g['bufferViews'][a['bufferView']]
    mats=np.concatenate([inverse,appended]).astype('<f4').tobytes()
    b.update(byteOffset=len(binary),byteLength=len(mats))
    a['count']=39
    binary.extend(mats)
    for clip in g['animations']:
        original=next(c for c in clip['channels'] if c['target']==dict(node=skin['joints'][22],path='rotation'))
        time=clip['samplers'][original['sampler']]['input']
        n=g['accessors'][time]['count']
        phase=np.linspace(0.,2.*np.pi,n)
        for i in range(2):
            # Delay the tip as the trunk reverses direction. Relax the
            # distal bend when the shaft swings toward the front feet.
            if clip['name']=='Walk':
                t=phase-.39*i
                angle=.017+.079*np.cos(t-3.72)+.041*np.sin(2*t+.14)
            else:
                angle=-.091*np.sin(phase*.5)**2*(.77+.23*np.cos(phase-3.6-.46*i))
            q=np.zeros((n,4),'<f4')
            q[:,1],q[:,3]=np.sin(angle*.5),np.cos(angle*.5)
            q[-1]=q[0]
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=q.nbytes))
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=n,type='VEC4'))
            binary.extend(q.tobytes())
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=skin['joints'][37+i],path='rotation')))
            clip['samplers'].append(dict(input=time,output=len(g['accessors'])-1,interpolation='LINEAR'))
    g['buffers'][0]['byteLength']=len(binary)
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    return struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(binary),len(meta),b'JSON')+meta+struct.pack('<I4s',len(binary),b'BIN\0')+binary


def before_bend(path,data):
    import subprocess
    old=subprocess.check_output(['git','show','c9f005c:assets/elephant/'+path.name],cwd=path.resolve().parent)
    from crown_uv import before_crown
    assert bend(old)==before_crown(path,data), "Unexpected change outside the distal trunk revision"
    return old
