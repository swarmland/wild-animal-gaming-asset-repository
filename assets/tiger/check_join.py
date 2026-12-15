"""Compare the inner shoulder boundaries against f82d21b, from the repository root."""
from pathlib import Path
import json, subprocess
import numpy as np


def unpack(data):
    stop = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:stop])
    color = doc['images'][0]['bufferView']
    parts = []
    for i, view in enumerate(doc['bufferViews']):
        start = stop + 8 + view.pop('byteOffset', 0)
        part = data[start:start + view.pop('byteLength')]
        if i == color:
            raw = subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0',
                '-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=part)
            image = np.frombuffer(raw,'u1').reshape(2048,2048,3)
        else:
            parts.append(part)
    del doc['buffers'][0]['byteLength']
    return doc,parts,image


for lod in range(3):
    path = Path('assets/tiger') / f'tiger-lod{lod}.glb'
    base = 'f82d21b523137ec39a243d44483cb225a8be4463'
    old,parts,before = unpack(subprocess.check_output(['git','show',base+':'+str(path)]))
    data=path.read_bytes()
    new,latest,after = unpack(data)
    # Compare complete buffers at the texture revision, then verify that
    # today's base color still matches. Later lid and gait edits have separate checks.
    painted,buffers,rgb = unpack(subprocess.check_output(['git','show','193c07eab45c57b833ad27a33da1ff34a86a05dc:'+str(path)]))
    assert old == painted and parts == buffers
    assert np.array_equal(rgb,after)
    y,x = np.where((before != after).any(2))
    assert ((x>=1164)&(x<1522)&(y>=520)&(y<679)).all()
    stop=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:stop])
    p=doc['meshes'][0]['primitives'][0]
    def read(i,dtype,size):
        view=doc['bufferViews'][doc['accessors'][i]['bufferView']]
        return np.frombuffer(data,dtype,view['byteLength']//np.dtype(dtype).itemsize,stop+8+view.get('byteOffset',0)).reshape(-1,size)
    v=read(p['attributes']['POSITION'],'<f4',3)
    pix=read(p['attributes']['TEXCOORD_0'],'<f4',2)*2048
    faces=read(p['indices'],'<u2',3)
    u,w=pix.T
    region=(u>=1171)&(u<=1514)&(w>=527)&(w<=671)
    patch=region[faces].all(1)
    ids=np.unique(v,axis=0,return_inverse=True)[1].ravel()
    adjacent={(ids[b],ids[a]):(b,a) for a,b in zip(faces[~patch].ravel(),np.roll(faces[~patch],-1,1).ravel())}
    edges=[]
    for a,b in zip(faces[patch].ravel(),np.roll(faces[patch],-1,1).ravel()):
        if (ids[a],ids[b]) in adjacent:
            edges.append((a,b,*adjacent[ids[a],ids[b]]))
    assert len(edges)==[94,64,38][lod]
    t=(np.arange(64)+.5)[:,None,None]/64
    def coords(a,b):
        return (pix[a]*(1-t)+pix[b]*t).reshape(-1,2)
    i,j,a,b=np.array(edges).T
    left,right=coords(i,j),coords(a,b)
    def sample(img,p):
        x,y=np.floor(p-.5).astype(int).T
        m,n=(p-.5-np.floor(p-.5)).T[:,:,None]
        return (1-n)*((1-m)*img[y,x]+m*img[y,x+1])+n*((1-m)*img[y+1,x]+m*img[y+1,x+1])
    def differences(img):
        return np.abs(sample(img,left)-sample(img,right)).mean(1)
    old_errors,new_errors=map(differences,[before,after])
    for result in (old_errors,new_errors):
        print(len(result),'samples, mean / P95 / peak RGB differences',np.round([result.mean(),np.percentile(result,95),result.max()],3))
    assert new_errors.mean()<old_errors.mean() and new_errors.max()<old_errors.max()
