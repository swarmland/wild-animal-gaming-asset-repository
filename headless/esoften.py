"""Check the exported elephant eyelids using Blender's bundled Python and BVH."""
from pathlib import Path
import json
import numpy as np

for lod in range(3):
    path = Path('natural/assets/elephant') / f'elephant-lod{lod}.glb'
    import subprocess
    data = subprocess.check_output(["git","-C","elephant-review","show","545ec76:assets/elephant/"+path.name])
    end = 20 + int.from_bytes(data[12:16], 'little')
    gltf = json.loads(data[20:end])
    prim = gltf['meshes'][0]['primitives'][0]
    attrs = prim['attributes']

    def read(index, size):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        dtype = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[acc['componentType']]
        return np.frombuffer(data, dtype, acc['count']*size, offset).reshape(-1, size)

    v = read(attrs['POSITION'], 3)
    uv = read(attrs['TEXCOORD_0'], 2)
    faces = read(prim['indices'], 1).reshape(-1, 3)
    assert np.isfinite(v).all() and np.all((uv >= 0) & (uv <= 1))
    a, b, c = uv[faces].astype(float).transpose(1, 0, 2)
    assert np.all(np.abs(np.linalg.det(np.stack([b-a, c-a], axis=1))) > 1e-14)
    u,w=(uv*[1536,1024]).T
    hair=(u<21)&(w>94)&(w<131)
    lid=(u<232)&(w>=139)&(w<178)
    eye=(u<230)&(u>22)&(w<137)&(v[:,1]>2.4)
    change=read(prim['targets'][0]['POSITION'],3)
    lid&=np.arange(len(v))<=np.flatnonzero(lid)[[828,540,396][lod]-1]
    row=np.zeros(len(v),int)
    row[lid]=np.arange(lid.sum())%9
    normals=read(attrs['NORMAL'],3).copy()
    delta=read(prim['targets'][0]['NORMAL'],3).copy()
    color=read(attrs['COLOR_0'],4).copy()
    def unit(x):return x/np.linalg.norm(x,axis=1)[:,None]
    for side in [-1,1]:
        base=np.array([1.882,2.556,.557*side])
        axis=np.array([.5,0,.8660254*side])
        coord=(v-base)@np.stack([[-.8660254*side,0,.5],[0,1,0],axis],1)
        ids=np.flatnonzero(lid&(v[:,2]*side>0)&(row<=4))
        cand=(np.linalg.norm(coord,axis=1)<.4)&~(lid|eye|hair)&(u>900)&(w>560)
        tri=faces[cand[faces].all(1)]
        m=coord[tri]
        a=m[:,0]
        B=m[:,1:,:2]-a[:,None,:2]
        valid=abs(np.linalg.det(B))>1e-10
        tri,a,B=tri[valid],a[valid],B[valid]
        ab=np.einsum('nki,kij->nkj',coord[ids,None,:2]-a[None,:,:2],np.linalg.inv(B))
        bary=np.concatenate([1-ab.sum(2,keepdims=True),ab],2)
        valid=bary.min(2)>-1e-5
        print(lod,side,valid.any(1).sum(),len(ids))
        if not valid.any():continue
        k=np.where(valid,(bary*coord[tri,2]).sum(2),-99).argmax(1)
        bc=bary[np.arange(len(k)),k]
        ref=unit((normals[tri[k]]*bc[:,:,None]).sum(1))
        r=row[ids]
        endness=np.clip((abs(coord[ids,0])-.03)/.018,0,1)
        weight=np.maximum(np.array([1,.79,.39,.09,0])[r],endness*.85)*valid.any(1)
        def bend(n):return unit(n*(1-weight[:,None])+ref*weight[:,None])
        new=bend(normals[ids])
        delta[ids]=bend(normals[ids]+delta[ids])-new
        normals[ids]=new
        shade=np.array([1.04,.82,.75,.89,1.])[r]
        color[ids,:3]=np.clip(np.rint(color[ids,:3]*shade[:,None]),0,255)
    output=bytearray(data)
    for idx,arr in [(attrs['NORMAL'],normals),(prim['targets'][0]['NORMAL'],delta),(attrs['COLOR_0'],color)]:
        acc=gltf['accessors'][idx]
        start=end+8+gltf['bufferViews'][acc['bufferView']].get('byteOffset',0)
        if 'min' in acc:acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        output[start:start+arr.nbytes]=arr.tobytes()
    import struct
    j=json.dumps(gltf,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(output)-end,len(j),0x4e4f534a)+j+output[end:])
