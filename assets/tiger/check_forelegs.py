"""Verify tiger foreleg, hock and hip UV cuts, skinning, normals and color."""
from pathlib import Path
import hashlib, json, subprocess, sys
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
    hind="--hind" in sys.argv
    hip="--hip" in sys.argv
    if hip:
        region=(pix[:,0]>=727.99)&(pix[:,0]<=996.01)&(pix[:,1]>=519.99)&(pix[:,1]<=1000.01)
    elif hind:
        region=(pix[:,0]>=49.99)&(pix[:,0]<=700.01)&(pix[:,1]>=559.99)&(pix[:,1]<=860.01)
    else:
        region=(pix[:,0]>=679.99)&(pix[:,0]<=900.01)&(pix[:,1]>=119.99)&(pix[:,1]<=465.01)
    sleeve=region[faces].all(1)
    assert np.count_nonzero(sleeve)==([900,440,164] if hip else [1536,704,224] if hind else [1152,528,168])[lod]
    # Match the rear cut and the two end rings by exact rest positions.
    def bilinear(p):
        x,y=p-.5
        i,j=int(x),int(y)
        a,b=x-i,y-j
        return ((1-a)*image[j,i]+a*image[j,i+1])*(1-b)+((1-a)*image[j+1,i]+a*image[j+1,i+1])*b
    seen={}
    seams=[]
    for idx in np.argsort(region):
        key=ids.flatten()[idx]
        if region[idx] and key in seen:
            other=seen[key]
            seams.append((idx,other))
        seen[key]=idx
    a,b=np.array(seams).T
    for key,size in [('NORMAL',3),('JOINTS_0',4),('WEIGHTS_0',4)]:
        vals=read(attrs[key],size)
        assert np.array_equal(vals[a],vals[b])
    for t in prim['targets']:
        for index in t.values():
            vals=read(index,3)
            assert np.array_equal(vals[a],vals[b])
    errors=np.array([np.abs(bilinear(pix[i])-bilinear(pix[j])).mean() for i,j in seams])
    print(len(seams),'pairs, mean and worst RGB differences',errors.mean(),errors.max())
    assert len(seams)==([148,100,60] if hip else [154,106,66] if hind else [148,102,64])[lod]
    assert errors.mean()<2 and errors.max()<8

    def stretch(tri):
        a,b=(tri[:,1:]-tri[:,:1]).transpose(1,0,2)
        d=np.linalg.norm(a,axis=1)
        plane=np.stack([d,np.zeros_like(d),(a*b).sum(1)/d,
                        np.linalg.norm(np.cross(a,b),axis=1)/d],axis=1).reshape(-1,2,2)
        scales=np.linalg.svd(np.linalg.solve(plane,st[:,1:]-st[:,:1]),compute_uv=False)
        return scales[:,0]/scales[:,1]

    st=pix[faces[sleeve]]
    if hip:
        sign=np.sign(np.linalg.det(st[:,1:]-st[:,:1]))
        side=v[faces[sleeve],2].mean(1)>0
        assert all(len(np.unique(sign[mask]))==1 for mask in (side,~side))
    rest=np.percentile(stretch(v[faces[sleeve]].astype(float)),95)
    print(len(st),'hip' if hip else 'hock' if hind else 'foreleg','triangles, rest P95 stretch',round(rest,3))
    assert rest<(3.5 if hip else 2)
    vertices,tri=np.unique(faces[sleeve],return_inverse=True)
    tri=tri.reshape(-1,3)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    ratios=[]
    for sample in samples:
        pose=sample[len(targets):].reshape(-1,4,3)
        points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
        affine=(pose[skin]*weights[:,:,None,None]).sum(1)
        points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
        ratios.append(stretch(points[tri].astype(float)))
    p95=np.percentile(np.array(ratios).reshape(2,-1),95,axis=1)
    print('Stalk and LookAround P95 stretch',p95.round(3))
    assert np.all(p95<(3.5 if hip else 2.))
