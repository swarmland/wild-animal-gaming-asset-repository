"""Compare the inner shoulders with 2546782 using 60 poses per behavior."""
from pathlib import Path
import hashlib, json, subprocess, sys
import numpy as np


for lod in range(3):
    path = Path(__file__).parent / f'tiger-lod{lod}.glb'
    from check_balance import before_grooming
    current = path.read_bytes()
    data = before_grooming(path,current)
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
    xyz, ids = np.unique(v, axis=0, return_inverse=True)
    f = ids.flatten()[faces]
    edges = np.sort(np.stack([f, np.roll(f, 1, axis=1)], axis=2).reshape(-1, 2))
    assert np.all(np.unique(edges, axis=0, return_counts=True)[1] == 2)
    print(path.name, len(faces), 'faces, welded edges and UV areas OK')


    tex=gltf['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    view=gltf['bufferViews'][gltf['images'][gltf['textures'][tex]['source']]['bufferView']]
    offset=end+8+view['byteOffset']
    raw=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=data[offset:offset+view['byteLength']])
    image=np.frombuffer(raw,'u1').reshape(2048,2048,3).astype(float)
    pix=uv*2048
    region=(pix[:,0]>=1171)&(pix[:,0]<=1514)&(pix[:,1]>=527)&(pix[:,1]<=671)
    sleeve=region[faces].all(1)
    assert sleeve.sum()==[450,220,82][lod]
    assert np.array_equal(sleeve,region[faces].any(1))
    raw=subprocess.check_output(['git','show','2546782ec4c418080699e38f83f5f5914d8a7e19:assets/tiger/'+path.name])
    stop=20+int.from_bytes(raw[12:16],'little')
    old=json.loads(raw[20:stop])
    def previous(i):
        b=old['bufferViews'][i]
        begin=stop+8+b.get('byteOffset',0)
        return raw[begin:begin+b['byteLength']]
    before=np.frombuffer(previous(old['accessors'][prim['indices']]['bufferView']),'<u2').reshape(-1,3)
    # The later sole pass replaces the bottom caps and appends faces.
    oldpos=np.frombuffer(previous(old['accessors'][attrs['POSITION']]['bufferView']),'<f4').reshape(-1,3)
    # LOD2 additionally repositions toe crowns up to the fourth ring.
    above=(oldpos[before,1]>(.056 if lod==2 else .005)).all(1)
    assert np.all(above[np.flatnonzero(sleeve)])
    stable=np.flatnonzero(above & ~sleeve[:len(before)])
    assert np.array_equal(before[stable],faces[stable])
    for i,acc in enumerate(gltf['accessors']):
        if i in (prim['indices'],attrs['TEXCOORD_0']):continue
        oldacc=old['accessors'][i]
        buf=gltf['bufferViews'][acc['bufferView']]
        offset=end+8+buf.get('byteOffset',0)
        original=previous(oldacc['bufferView'])
        latest=data[offset:offset+buf['byteLength']]
        if acc['count']==len(v):
            a=np.frombuffer(original,'u1').reshape(oldacc['count'],-1)
            b=np.frombuffer(latest,'u1').reshape(len(v),-1)
            keep=above.copy()
            if i in (attrs['COLOR_0'],attrs['POSITION'],attrs['NORMAL'],*prim['targets'][0].values()):
                # check_blink_path verifies the earlier lid revision.
                u,w=pix.T
                lid=((u>24)&(u<196)&(w>=138)&(w<168))|((u<16)&(w>139)&(w<160))
                keep &= ~lid[before].any(1)
            if i==attrs['WEIGHTS_0']:
                # The later shoulder transfer is verified in check_stalk.py.
                keep &= ~((oldpos[before,0]>.405)&(oldpos[before,1]>.345)).any(1)
            assert np.array_equal(a[before[keep]],b[faces[:len(before)][keep]])
        elif i==46:  # Stalk head translation, verified against the channel in check_stalk.py
            diff=np.frombuffer(latest,'<f4').reshape(-1,3)-np.frombuffer(original,'<f4').reshape(-1,3)
            assert np.allclose(diff,[.020,0,-.045],atol=1e-7)
        else:assert original==latest
    olduv=np.frombuffer(previous(old['accessors'][attrs['TEXCOORD_0']]['bufferView']),'<f4').reshape(-1,2)*2048
    assert np.array_equal(olduv[before[stable]],pix[faces[stable]])
    for side in (-1,1):
        patch=pix[faces[sleeve & (v[faces,2].mean(1)*side>0)]]
        assert np.all(np.linalg.det(patch[:,1:]-patch[:,:1])*side<0)
    assert np.array_equal(old['animations'],gltf['animations'])
    rgb=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=previous(old['images'][0]['bufferView']))
    y,x=np.where((np.frombuffer(rgb,'u1').reshape(image.shape)!=image).any(2))
    # check_cuffs.py separately compares the two outer foreleg patches to b6a5ae3.
    cuffs=(x>=786)&(x<887)&(((y>=132)&(y<258))|((y>=327)&(y<453)))
    assert np.all(cuffs|((x<332)&(y>=199)&(y<526))|((x>=1164)&(x<1522)&(y>=520)&(y<679))|((abs(x-1791.5)<101)&(y>=1088)&(y<1695)))
    def color(q):
        x,y=q-.5
        i,j=int(x),int(y)
        a,b=x-i,y-j
        return ((1-a)*image[j,i]+a*image[j,i+1])*(1-b)+((1-a)*image[j+1,i]+a*image[j+1,i+1])*b
    errors=[]
    for i in np.flatnonzero(region):
        other=np.flatnonzero((ids.ravel()==ids.ravel()[i])&~region)
        if len(other):
            errors.append(min(abs(color(pix[i])-color(pix[j])).mean() for j in other))
    print(len(errors),'border vertices, mean and worst RGB differences',np.mean(errors),max(errors))
    assert len(errors)==[94,64,38][lod] and np.mean(errors)<1 and max(errors)<6
    base=olduv[before[np.flatnonzero(sleeve)]]
    def stretch(tri):
        a,b=(tri[:,1:]-tri[:,:1]).transpose(1,0,2)
        d=np.linalg.norm(a,axis=1)
        plane=np.stack([d,np.zeros_like(d),(a*b).sum(1)/d,
                        np.linalg.norm(np.cross(a,b),axis=1)/d],axis=1).reshape(-1,2,2)
        scales=np.linalg.svd(np.linalg.solve(plane,st[:,1:]-st[:,:1]),compute_uv=False)
        return scales[:,0]/scales[:,1]

    st=pix[faces[sleeve]]
    rest=stretch(v[faces[sleeve]].astype(float))
    print('rest P95/max',np.percentile(rest,95),rest.max())
    assert rest.max()<2.
    vertices,tri=np.unique(faces[sleeve],return_inverse=True)
    tri=tri.reshape(-1,3)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(current).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    for st in (base,pix[faces[sleeve]]):
        ratios=[]
        for sample in samples:
            pose=sample[len(targets):].reshape(-1,4,3)
            points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
            affine=(pose[skin]*weights[:,:,None,None]).sum(1)
            points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
            ratios.append(stretch(points[tri].astype(float)))
        p95=np.percentile(np.array(ratios).reshape(2,-1),95,axis=1)
        print('Stalk and LookAround P95 stretch',p95.round(3))
        if st is base:prior=p95
        else:assert np.all(p95<prior) and np.all(p95<[3.25,1.65])
