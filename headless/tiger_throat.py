from pathlib import Path
import json, subprocess
import numpy as np
for lod,count in enumerate([550,140]):
    path=Path('assets/tiger')/f'tiger-lod{lod}.glb'
    data=bytearray(subprocess.check_output(['git','-C','tiger-review','show','e8ebc752c7d6fd6459c626edd5c7fec1ac09687c:'+str(path)]))
    end=20+int.from_bytes(data[12:16],'little')
    gltf=json.loads(data[20:end])
    prim=gltf['meshes'][0]['primitives'][0]
    attrs=prim['attributes']
    def read(index,size):
        acc=gltf['accessors'][index]
        view=gltf['bufferViews'][acc['bufferView']]
        assert 'byteStride' not in view
        offset=end+8+view.get('byteOffset',0)+acc.get('byteOffset',0)
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        return np.frombuffer(data,dtype,acc['count']*size,offset).reshape(-1,size)
    uv=read(attrs['TEXCOORD_0'],2)
    head=np.flatnonzero(np.all(np.isclose(uv*2048,[768,1056],atol=.002),axis=1))[0]
    locks=np.arange(head-4*count,head).reshape(-1,4)
    v=read(attrs['POSITION'],3)
    root=v[locks[:,:3]].mean(1)
    axis=v[locks[:,3]]-root
    length=np.linalg.norm(axis,axis=1)
    # Ease the long guard tufts back into the new undercoat. Preserve
    # the full base triangle and move each tip along its own centreline.
    exposed=np.load('/private/tmp/t64base/'+path.stem+'.npy')
    peak=exposed.max(axis=0)
    excess=np.maximum(peak-.015,0.)
    desired=np.minimum(peak,.015)+(.017 if lod==0 else .014)*(1-np.exp(-excess/.022))
    factor=(1.-(peak-desired)/length)[:,None]
    assert factor.min()>.4 and factor.max()<=1.
    for array in [v,read(attrs['WEIGHTS_0'],4),*[read(t['POSITION'],3) for t in prim['targets']]]:
        center=array[locks[:,:3]].mean(1)
        array[locks[:,3]]=center+factor*(array[locks[:,3]]-center)
    for folder in ['natural','tiger-review']:
        (Path(folder)/path).write_bytes(data)
    print(lod, factor.min(), factor.max())
