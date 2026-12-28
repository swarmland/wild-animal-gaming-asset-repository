import numpy as np,json,subprocess
from pathlib import Path
for lod in range(3):
    path=Path('assets/tiger')/f'tiger-lod{lod}.glb'
    d=bytearray(subprocess.check_output(['git','-C','tiger-review','show','457f435:'+str(path)]))
    end=20+int.from_bytes(d[12:16],'little')
    doc=json.loads(d[20:end])
    clip=next(c for c in doc['animations'] if c['name']=='Stalk')
    node=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='head')
    ch=next(c for c in clip['channels'] if c['target']==dict(node=node,path='translation'))
    idx=clip['samplers'][ch['sampler']]['output']
    a=doc['accessors'][idx]
    assert 'min' not in a and 'max' not in a
    off=end+8+doc['bufferViews'][a['bufferView']].get('byteOffset',0)
    track=np.frombuffer(d,'<f4',a['count']*3,off).reshape(-1,3)
    track+=np.array([.020,0,-.045])
    assert np.allclose(track[0],track[-1])
    print(lod,idx,a['bufferView'])
    names=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    p=doc['meshes'][0]['primitives'][0]
    def attr(name,kind,k):
        a=doc['accessors'][p['attributes'][name]]
        off=end+8+doc['bufferViews'][a['bufferView']].get('byteOffset',0)
        return np.frombuffer(d,kind,a['count']*k,off).reshape(-1,k)
    v=attr('POSITION','<f4',3)
    skin=attr('JOINTS_0','u1',4)
    weights=attr('WEIGHTS_0','<f4',4)
    x,y,z=v.T
    def smooth(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    body=skin==names.index('body')
    fore=np.isin(skin,[names.index('fore1'),names.index('fore-1')])
    fraction=.36*smooth((x-.405)/.14)*smooth((y-.345)/.16)*body.any(1)
    loss=weights*fore*fraction[:,None]
    weights-=loss
    weights[np.arange(len(x)),body.argmax(1)]+=loss.sum(1)
    print('reweighted',np.count_nonzero(loss),loss.max())
    for base in ['natural','tiger-review']:(Path(base)/path).write_bytes(d)
