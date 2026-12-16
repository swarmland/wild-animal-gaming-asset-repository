"""Compare the tiger soles to 3e4d47e. Run from the repository root."""
from pathlib import Path
import json, subprocess
import numpy as np

def model(data):
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    prim=doc['meshes'][0]['primitives'][0]
    def view(i):
        b=doc['bufferViews'][i]
        start=end+8+b.get('byteOffset',0)
        return data[start:start+b['byteLength']]
    def attr(key):
        i=prim['attributes'][key] if isinstance(key,str) else key
        a=doc['accessors'][i]
        dtype={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),dtype).reshape(a['count'],-1)
    def image(k):
        raw=view(doc['images'][k]['bufferView'])
        rgb=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],input=raw)
        return np.frombuffer(rgb,'u1').reshape(2048,2048,3)
    return doc,prim,attr,attr(prim['indices']).reshape(-1,3),image

for lod in range(3):
    path=Path('assets/tiger')/f'tiger-lod{lod}.glb'
    old,p,a,f,old_image=model(subprocess.check_output(['git','show','3e4d47e9aaa86999f202a0067d9a43bde998d140:'+str(path)]))
    from check_balance import before_grooming
    new,q,b,g,new_image=model(before_grooming(path,path.read_bytes()))
    assert len(g)==[49852,19618,4996][lod]
    assert old['animations']==new['animations']
    vertex=a('POSITION')[:,1]<.005
    base=vertex[f].all(1)
    assert np.array_equal(g[:len(f)][~base],f[~base])
    assert (b('POSITION')[g[len(f):],1]<.005).all()
    # check_blink_path.py separately verifies the upper lid and hair changes.
    u,w=(a('TEXCOORD_0')*2048).T
    lid=(u>24)&(u<196)&(w>=138)&(w<168)
    lid&=np.arange(len(vertex))<=np.flatnonzero(lid)[[828,540,468][lod]-1]
    lid|=(u<16)&(w>139)&(w<160)
    assert (a('POSITION')[lid,1]>1.).all()
    moved=(a('POSITION')!=b('POSITION')[:len(vertex)]).any(1)&~vertex&~lid
    assert moved.sum()==(144 if lod==2 else 0)
    assert (a('POSITION')[moved,1]<.056).all()
    assert np.array_equal(a('POSITION')[moved,1:],b('POSITION')[:len(vertex)][moved,1:])
    if lod==2:
        angles=[]
        for front in (True,False):
            for side in (-1,1):
                x,y,z=a('POSITION').T
                group=np.where(vertex & ((x>0)==front) & (z*side>0))[0]
                toes=np.split(group,np.where(np.diff(group)>1)[0]+1)[1:5]
                for toe in toes:
                    for h in range(4):
                        ix=toe+h*5
                        if h:assert moved[ix].tolist()==[True,True,False,False,True]
                        pair=[]
                        for points in [a('POSITION'),b('POSITION')]:
                            arc=points[ix][:,[0,2]]
                            edges=arc[[1,4]]-arc[0]
                            edges/=np.linalg.norm(edges,axis=1)[:,None]
                            pair.append(np.degrees(np.arccos(edges[0]@edges[1])))
                        angles.append(pair)
        values=np.array(angles)
        assert (values[:,1]>values[:,0]).all()
        print('64 toe tip angles, median degrees before/after',np.median(values,axis=0))
    for key in old['meshes'][0]['primitives'][0]['attributes']:
        stable=~vertex if key in ('POSITION','NORMAL','TEXCOORD_0') else np.ones_like(vertex)
        if key in ('POSITION','NORMAL','COLOR_0'):stable &= ~lid
        if key=='WEIGHTS_0':
            # check_stalk.py verifies the transfer above the forelegs.
            stable &= (a('POSITION')[:,0]<=.405)|(a('POSITION')[:,1]<=.345)
        if key=='POSITION':stable &= ~moved
        assert np.array_equal(a(key)[stable],b(key)[:len(vertex)][stable])
    for target in p['targets']:
        for key,i in target.items():
            region=~lid if old['meshes'][0]['extras']['targetNames'][p['targets'].index(target)]=='Blink' else np.ones_like(vertex)
            if not np.array_equal(a(i)[region],b(i)[:len(vertex)][region]):
                assert old['meshes'][0]['extras']['targetNames'][p['targets'].index(target)].startswith('Load')
                assert np.array_equal(a(i)[~moved],b(i)[:len(vertex)][~moved])
            added=b(i)[len(vertex):]
            if key=='POSITION':
                assert not added.any()
            else:
                # Normal deltas include roundoff from normalization in the source mesh.
                assert np.max(np.abs(added))<1e-12
                assert set(map(tuple,added))<=set(map(tuple,a(i)[vertex]))
    for clip in old['animations']:
        for sampler in clip['samplers']:
            for key in ('input','output'):
                i=sampler[key]
                if i==46:  # Stalk head translation, checked in check_stalk.py
                    assert np.allclose(b(i)-a(i),[.020,0,-.045],atol=1e-7)
                else:
                    assert np.array_equal(a(i),b(i))
    foot=b('POSITION')[:,1]<.005
    cap=foot[g].all(1)
    xyz=b('POSITION')[g[cap]]
    st=2048*b('TEXCOORD_0')[g[cap]]
    assert np.all(np.linalg.det(xyz[:,1:,[0,2]]-xyz[:,:1,[0,2]])>0)
    assert np.all(np.linalg.det(st[:,1:]-st[:,:1])>0)
    for i in range(3):
        y,x=np.where((old_image(i)!=new_image(i)).any(2))
        if i==0:
            # Only the base color has a later revision, verified by check_cuffs.py.
            # check_join.py covers the later inner shoulder patches.
            join=(x>=1164)&(x<1522)&(y>=520)&(y<679)
            x,y=x[~join],y[~join]
            cuffs=(x>=786)&(x<887)&(((y>=132)&(y<258))|((y>=327)&(y<453)))
            x,y=x[~cuffs],y[~cuffs]
        assert len(x)>0 and (x<332).all() and y.min()>=199 and y.max()<526
    rest=2048*b('TEXCOORD_0')[g[~cap]]
    assert not np.any((rest[:,:,0].min(1)<332)&(rest[:,:,1].max(1)>=199)&(rest[:,:,1].min(1)<526))
    for front in [True,False]:
        for side in [-1,1]:
            mask=((xyz[:,0,0]>0)==front)&(side*xyz[:,0,2]>0)
            norms=np.linalg.norm(np.cross(xyz[mask,1]-xyz[mask,0],xyz[mask,2]-xyz[mask,0]),axis=1)
            print(path.stem,'fore' if front else 'hind',side,'sole triangles',mask.sum(),'area cm^2',round(float(norms.sum()*5000),2))
