"""Compare cheek edits with the original c031e7a GLBs in this checkout."""
import json
from pathlib import Path
import subprocess

import numpy as np


def unpack(blob):
    end = 20 + int.from_bytes(blob[12:16], 'little')
    doc = json.loads(blob[20:end])
    views = [blob[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']]
             for b in doc['bufferViews']]
    prim = doc['meshes'][0]['primitives'][0]

    def attr(name, width):
        acc = doc['accessors'][prim['attributes'][name]]
        assert acc['componentType']==5126
        i = acc['bufferView']
        data = np.frombuffer(views[i], '<f4').reshape(-1,width)
        if name in ('POSITION','NORMAL'):
            views[i] = None
            for key,actual in [('min',data.min(0)),('max',data.max(0))]:
                if key in acc:
                    assert np.allclose(acc.pop(key),actual)
        return data

    idx = doc['accessors'][prim['indices']]
    faces = np.frombuffer(views[idx['bufferView']],{5123:'<u2',5125:'<u4'}[idx['componentType']])
    return (doc,views),attr('POSITION',3),attr('NORMAL',3),attr('TEXCOORD_0',2),faces.reshape(-1,3)


root = Path(__file__).resolve().parent
for level in range(3):
    path = root/f'elephant-lod{level}.glb'
    baseline = subprocess.check_output(['git','show','c031e7a:assets/elephant/'+path.name],cwd=root)
    old, v, previous, uv, faces = unpack(baseline)
    from check_flank import prior_verified
    new, pos, normals, _, _ = unpack(prior_verified(path,path.read_bytes()))
    assert old == new  # Includes UVs, skin weights, morph targets and all animations.
    assert np.isfinite(normals).all() and np.allclose(np.linalg.norm(normals,axis=1),1,atol=.0001)
    mask = (v!=pos).any(1)
    u,w = (uv*[1536,1024]).T
    assert np.all((u[mask]>715)&(u[mask]<1113)&(w[mask]>799)&(w[mask]<990))
    offset = pos-v
    assert np.all(offset[:,0]==0) and offset[:,1].max()==0
    assert np.all(offset[:,2]*v[:,2]>=0)
    assert np.allclose(abs(offset).max(0),[0,.08,.044],atol=.002)
    # Keep texture seams welded.
    _, first, ids = np.unique(v,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(pos,pos[first[ids.ravel()]])
    tri = faces[mask[faces].any(1)]

    def area(points):
        a,b,c = points[tri].transpose(1,0,2)
        return np.cross(b-a,c-a)

    a,b = area(v),area(pos)
    ratio = np.linalg.norm(b,axis=1)/np.linalg.norm(a,axis=1)
    assert np.all((a*b).sum(1)>0) and ratio.min()>.91 and ratio.max()<1.31
    print(path.name,mask.sum(),'vertices, area ratios',ratio.min(),ratio.max())
