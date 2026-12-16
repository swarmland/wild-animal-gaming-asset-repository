"""Compare the wild dog soles to e4631ab. Run from the repository root."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_hock import prior_verified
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


def footprint(v,faces):
    # Convex footprints on the XZ plane. Negative separation indicates overlap.
    caps=faces[(v[faces,1]<.0028).all(1)]
    xyz,ids=np.unique(v,axis=0,return_inverse=True)
    ids=ids.ravel()
    polygons=[]
    for front in (True,False):
        for side in (1,-1):
            foot=caps[((v[caps[:,0],0]>0)==front)&(v[caps[:,0],2]*side>0)]
            groups=[]
            for tri in ids[foot]:
                group=set(tri)
                for other in groups.copy():
                    if other&group:
                        group.update(other)
                        groups.remove(other)
                groups.append(group)
            assert len(groups)==5
            shapes=[]
            for group in groups:
                points=xyz[list(group)][:,[0,2]]
                delta=points-points.mean(0)
                # Skip the center vertex on sloped caps.
                points=points[np.linalg.norm(delta,axis=1)>.004]
                delta=points-points.mean(0)
                shapes.append(points[np.argsort(np.arctan2(delta[:,1],delta[:,0]))])
            shapes.sort(key=lambda t:t[:,0].mean())
            for i,first in enumerate(shapes):
                for second in shapes[i+1:]:
                    seg=np.vstack([np.roll(t,1,axis=0)-t for t in (first,second)])
                    axes=seg[:,::-1]*[-1.,1.]/np.linalg.norm(seg,axis=1)[:,None]
                    a,b=first@axes.T,second@axes.T
                    polygons.append(max((a.min(0)-b.max(0)).max(),(b.min(0)-a.max(0)).max()))
    return np.array(polygons)*1000

for lod in range(3):
    path=Path('assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    old,p,a,f,old_image=model(subprocess.check_output(['git','show','e4631abfd833c236e7f474949592b357fbf3804f:'+str(path)]))
    new,q,b,g,new_image=model(prior_verified(path,path.read_bytes()))
    assert len(g)==[49912,19934,4998][lod]
    assert old['animations']==new['animations']
    for clip in old['animations']:
        for sampler in clip['samplers']:
            for key in ('input','output'):
                i=sampler[key]
                assert np.array_equal(a(i),b(i))
    v=b('POSITION')
    # The later cheek tufts are compared separately in check_cheek.py.
    u,w=(a('TEXCOORD_0')*2048).T
    cheek=(u>900)&(u<1210)&(w>709)&(w<890)&(a('POSITION')[:,0]>.55)
    assert cheek.sum()==4*[310,96,12][lod]
    # The eyelid revision is covered in check_blink_path.py.
    eyelid=((u>24)&(u<196)&(w>=138)&(w<168))|((u<16)&(w>139)&(w<160))
    # check_muzzle.py verifies the subsequent bridge and whisker displacement.
    x,y,z=a('POSITION').T
    muzzle=(x>.785)&(y>.60)&(y<.86)
    muzzle|=(u>=231.9)&(u<=240.1)&(w>=45.9)&(w<=92.1)&(x>.72)
    stable=(y>.001)&~cheek&~eyelid&~muzzle
    start=a('POSITION')
    changed=stable & (v[:len(stable)]!=start).any(1)
    assert changed.sum()==(64 if lod==2 else 0)
    if lod==2:
        # Only the two forward corners on each of the two upper toe rings move.
        u,w=(a('TEXCOORD_0')*2048).T
        assert ((u[changed]>1010)&(u[changed]<1110)&(w[changed]>330)&(w[changed]<440)).all()
        assert np.array_equal(start[changed,1:],v[:len(stable)][changed,1:])
        diff=v[:len(stable)][changed,0]-start[changed,0]
        assert diff.min()>0 and diff.max()<.01
        angles=[]
        for side in [-1,1]:
            for front in [False,True]:
                idx=np.flatnonzero((start[:,1]<.001)&((start[:,0]>0)==front)&(start[:,2]*side>0))
                rings=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
                for toe in rings[1:5]:
                    for level in range(3):
                        ix=toe+5*level
                        if level:assert changed[ix].tolist()==[False,True,False,False,True]
                        pair=[]
                        for points in [start,v]:
                            arc=points[ix][:,[0,2]]
                            dirs=arc[[1,4]]-arc[0]
                            dirs/=np.linalg.norm(dirs,axis=1)[:,None]
                            pair.append(np.degrees(np.arccos(dirs[0]@dirs[1])))
                        angles.append(pair)
        values=np.array(angles)
        assert (values[:,1]>values[:,0]).all()
        print('48 toe angles before and after',np.median(values,axis=0))
    assert np.array_equal(start[stable&~changed],v[:len(stable)][stable&~changed])
    assert (v[len(stable):,1]<.02).all()
    st=b('TEXCOORD_0')[g]
    assert np.all((st>=0)&(st<=1))
    assert np.all(abs(np.linalg.det(st[:,1:]-st[:,:1]))>1e-14)
    _,ids=np.unique(v,axis=0,return_inverse=True)
    face=ids.ravel()[g]
    edges=np.sort(np.stack([face,np.roll(face,1,1)],2).reshape(-1,2))
    assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2)
    prior=footprint(a('POSITION'),f)
    after=footprint(v,g)
    print(path.stem,'overlapping pairs before and after',sum(prior<0),sum(after<0),'minimum separation mm',round(after.min(),4))
    assert after.min()>0
    for i in range(3):
        y,x=np.where((old_image(i)!=new_image(i)).any(2))
        assert len(x)>0 and (x<446).all() and y.min()>=519 and y.max()<951
