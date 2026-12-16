"""Check the Stalk track and sample neck deformation from Godot."""
from pathlib import Path
import json, sys, hashlib, subprocess
import numpy as np

for lod in range(3):
    path = Path(__file__).parent / f'tiger-lod{lod}.glb'
    data = path.read_bytes()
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
    previous=subprocess.check_output(['git','show','457f435c33101ad1f3caa931e7e14554eb9ae6cc:assets/tiger/'+path.name])
    head=next(i for i,n in enumerate(gltf['nodes']) if n.get('name')=='head')
    clip=next(c for c in gltf['animations'] if c['name']=='Stalk')
    channel=next(c for c in clip['channels'] if c['target']==dict(node=head,path='translation'))
    track=clip['samplers'][channel['sampler']]['output']
    assert track==46 and gltf['accessors'][track]['bufferView']==46
    assert sum(s['output']==track for c in gltf['animations'] for s in c['samplers'])==1
    off=end+8+gltf['bufferViews'][track]['byteOffset']
    keys=read(track,3)
    assert len(keys)==217 and np.allclose(keys[0],keys[-1])
    expect=bytearray(previous)
    np.frombuffer(expect,'<f4',keys.size,off).reshape(-1,3)[:]+=[.020,0,-.045]
    d=expect
    names=[gltf['nodes'][i]['name'] for i in gltf['skins'][0]['joints']]
    p=gltf['meshes'][0]['primitives'][0]
    def attr(name,kind,k):
        a=gltf['accessors'][p['attributes'][name]]
        off=end+8+gltf['bufferViews'][a['bufferView']].get('byteOffset',0)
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
    from groom_cheeks import groom
    roots = groom(expect,lod)
    from taper_lids import taper
    taper(expect,lod)
    from check_balance import prior_verified
    assert prior_verified(path,data)==expect
    assert np.allclose(weights.sum(1),1.,atol=1e-5)
    assert np.all(weights>=0)
    # Include adjacent faces using the edited foreleg weights.
    affected=loss.sum(1)>0
    joint=gltf['skins'][0]['joints'].index(head)
    w=(read(attrs['WEIGHTS_0'],4)*(read(attrs['JOINTS_0'],4)==joint)).sum(1)
    torso=faces[((w[faces].max(1)>.01)&(w[faces].min(1)<.99))|affected[faces].any(1)]
    vertices=np.unique(torso)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.paws')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(1600,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    tri=np.searchsorted(vertices,torso)
    def area(points):
        a,b,c=points[tri].astype(float).transpose(1,0,2)
        return np.cross(b-a,c-a)
    rest=area(v[vertices])
    ratios=[]
    areas=[]
    for sample in samples:
        pose=sample[len(targets):].reshape(-1,4,3)
        points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
        affine=(pose[skin]*weights[:,:,None,None]).sum(1)
        points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
        areas.append(np.linalg.norm(area(points),axis=1)/np.linalg.norm(rest,axis=1))
        ratios.append((area(points)*rest).sum(1)/(rest*rest).sum(1))
    print("area minimum",np.min(areas),v[torso[np.argmin(np.min(areas,axis=0))]].mean(0))
    for clip,values in zip(['Stalk','LookAround','transitions'],np.split(np.array(ratios),[400,800])):
        print(path.name,clip,len(tri),values.min(),values.max(),(values<0).sum())
        assert values.min()>.15 and values.max()<1.8
    assert np.min(areas)>.18
    if roots.size:
        # Every tuft is rigidly attached to the head. Evaluate its signed
        # volume in head space for all sampled blend shape combinations.
        ids = roots[:,None] + np.arange(4)
        assert np.allclose(w[ids], 1)
        shape = np.array([read(t['POSITION'],3)[ids] for t in prim['targets']])
        assert not shape[:,:,:3].any()
        a,b,c,tip = v[ids].transpose(1,0,2)
        normal = np.cross(b-a,c-a)
        volume = np.sum(normal*(tip-a),axis=1)
        assert np.all(volume>1e-12)
        change = np.einsum('ijk,jk->ij',shape[:,:,3],normal) / volume
        signed = 1 + samples[:,:len(shape)] @ change
        print('tuft signed volume ratios', signed.min(), signed.max())
        assert signed.min()>.999 and signed.max()<1.001
