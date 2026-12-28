import json,struct,math
from pathlib import Path
import numpy as np

def refine(path, output):
    raw=path.read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:end])
    binary=bytearray(raw[end+8:])
    names=[n['name'] for n in doc['nodes']]
    def read(i):
        a=doc['accessors'][i]
        view=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(binary,dtype='<f4',offset=view.get('byteOffset',0),count=a['count']*3).reshape(-1,3).copy()
    def add(values):
        b=values.astype('<f4').tobytes()
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(b)))
        binary.extend(b)
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1,componentType=5126,count=len(values),type='VEC3'))
        return len(doc['accessors'])-1
    for clip in doc['animations']:
        samplers=clip['samplers']
        timing=max((s['input'] for s in samplers),key=lambda i:doc['accessors'][i]['count'])
        count=doc['accessors'][timing]['count']
        phase=np.linspace(0,math.tau,count)
        moving=clip['name'] in ['Walk','Stalk','Trot']
        scale={'elephant':1,'tiger':.53,'wild-dog':.4}[path.stem.split('-lod')[0]]
        lift={'Walk':.041,'Stalk':.022,'Trot':.064}.get(clip['name'],.012)
        bob=-np.cos(2*phase-.45)*lift if moving else np.sin(phase)*lift
        sway=np.sin(phase+.4)*(.034 if moving else .008)
        motion=np.column_stack((np.zeros(count),sway,bob))*scale
        for channel in clip['channels']:
            target=channel['target']
            name=names[target['node']]
            if target['path']!='translation' or name not in ['body','fore1','fore-1','hind1','hind-1','head']:continue
            sampler=samplers[channel['sampler']]
            v=read(sampler['output'])
            if len(v)==2:v=np.repeat(v[:1],count,axis=0)
            assert len(v)==count
            if name=='body':v+=motion
            elif name=='head':
                v-=motion*.48
                v[:,2]+=scale*.017*np.sin(phase*(2 if moving else 1)-.7)
            else:v-=motion
            channel['sampler']=len(samplers)
            samplers.append(dict(input=timing,output=add(v),interpolation='LINEAR'))
    doc['buffers'][0]['byteLength']=len(binary)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    output.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(binary),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

for name in ['elephant','tiger','wild-dog']:
    folder=Path('field/assets')/name
    folder.mkdir(exist_ok=True)
    for source in Path('.').glob(name+'-lod?.glb'):
        assert source.read_bytes()==(Path(name+'-review/assets')/name/source.name).read_bytes()
        refine(source,folder/source.name)
