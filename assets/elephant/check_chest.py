"""Compare the front and rear leg charts with their respective baselines using 120 Hz Godot samples."""
from pathlib import Path
import hashlib, json, subprocess, sys
import numpy as np


hind = '--hind' in sys.argv
baseline = '93cdd2924751fcf1cb081036ca01f951df43f6ba' if hind else 'e508d5643a491b0b7b6837402a50ff00aee67e6e'

def rear(x,y):
    return ((x>=10)&(x<230)&(y>=905)&(y<1015)) | ((x>=1303)&(x<1523)&(y>=484)&(y<594))

def rump(x,y):
    # check_rump.py compares both of these rectangles against 3a50a3d.
    return ((x>=84)&(x<152)&(y>=272)&(y<532)) | ((x>=1208)&(x<1342)&(y>=216)&(y<452))

for lod in range(3):
    path = Path(__file__).parent / f'elephant-lod{lod}.glb'
    from check_flank import prior_verified
    current = path.read_bytes()
    data = prior_verified(path,current)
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
    image=np.frombuffer(raw,'u1').reshape(1024,1536,3).astype(float)
    pix=uv*[1536,1024]
    region=(pix[:,0]>1130)&(pix[:,0]<1360)&(pix[:,1]>846)
    back=rear(*pix.T)
    if hind:
        region=back
    sleeve=region[faces].all(1)
    assert sleeve.sum()==([604,280,96] if hind else [786,360,120])[lod]
    changed=sleeve | back[faces].all(1)
    assert np.array_equal(sleeve,region[faces].any(1))
    raw=subprocess.check_output(['git','show',baseline+':assets/elephant/'+path.name])
    stop=20+int.from_bytes(raw[12:16],'little')
    old=json.loads(raw[20:stop])
    def previous(i):
        b=old['bufferViews'][i]
        begin=stop+8+b.get('byteOffset',0)
        return raw[begin:begin+b['byteLength']]
    before=np.frombuffer(previous(old['accessors'][prim['indices']]['bufferView']),'<u2').reshape(-1,3)
    assert np.array_equal(before[~changed],faces[~changed])
    # Verify historical geometry at the last hide revision. The later changes
    # to lid shading and Walk are checked separately by check_curl.py.
    painted=subprocess.check_output(['git','show','545ec76:assets/elephant/'+path.name])
    painted_end=20+int.from_bytes(painted[12:16],'little')
    pigment=json.loads(painted[20:painted_end])
    for i,acc in enumerate(pigment['accessors']):
        if i in (prim['indices'],attrs['TEXCOORD_0']):continue
        oldacc=old['accessors'][i]
        buf=pigment['bufferViews'][acc['bufferView']]
        offset=painted_end+8+buf.get('byteOffset',0)
        original=previous(oldacc['bufferView'])
        latest=painted[offset:offset+buf['byteLength']]
        if acc['count']==len(v):
            a=np.frombuffer(original,'u1').reshape(oldacc['count'],-1)
            b=np.frombuffer(latest,'u1').reshape(len(v),-1)
            assert np.array_equal(a[before],b[faces])
        else:assert original==latest
    olduv=np.frombuffer(previous(old['accessors'][attrs['TEXCOORD_0']]['bufferView']),'<f4').reshape(-1,2)*[1536,1024]
    assert np.array_equal(olduv[before[~changed]],pix[faces[~changed]])
    for side in (-1,1):
        patch=pix[faces[sleeve & (v[faces,2].mean(1)*side>0)]]
        assert np.all(np.linalg.det(patch[:,1:]-patch[:,:1])>0)
    assert np.array_equal(old['animations'],pigment['animations'])
    assert gltf['animations']==pigment['animations']
    rgb=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=previous(old['images'][0]['bufferView']))
    y,x=np.where((np.frombuffer(rgb,'u1').reshape(image.shape)!=image).any(2))
    assert np.all(rump(x,y) | rear(x,y) | ((not hind) & (((x>=1136)&(x<1228)|(x>=1265)&(x<1357))&(y>=844)&(y<1016))))
    for item in gltf['images'][1:]:
        index=item['bufferView']
        buf=gltf['bufferViews'][index]
        first=end+8+buf.get('byteOffset',0)
        def decode(blob):
            image_bytes=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=blob)
            return np.frombuffer(image_bytes,'u1').reshape(1024,1024,3)
        y,x=np.where((decode(previous(index))!=decode(data[first:first+buf['byteLength']])).any(2))
        x=(x+.5)*1.5
        assert np.all(rump(x,y) | rear(x,y) | ((not hind) & (((x>=1135)&(x<1229)|(x>=1264)&(x<1358))&(y>=844)&(y<1016))))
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
    assert len(errors)==([104,68,40] if hind else [118,76,44])[lod] and max(errors)<1.
    # Compare both actual UVs across welded edges, including points between vertices.
    boundary={}
    weld=ids.ravel()
    for a,b in zip(faces[sleeve].ravel(),np.roll(faces[sleeve],1,1).ravel()):
        key=(weld[a],weld[b])
        if key[::-1] in boundary:del boundary[key[::-1]]
        else:boundary[key]=(a,b)
    samples=[]
    for a,b in zip(faces[~sleeve].ravel(),np.roll(faces[~sleeve],1,1).ravel()):
        key=(weld[b],weld[a])
        if key not in boundary:continue
        i,j=boundary.pop(key)
        for t in np.arange(1,8)/8:
            samples.append(abs(color(pix[i]*(1-t)+pix[j]*t)-color(pix[b]*(1-t)+pix[a]*t)).mean())
    assert not boundary and len(samples)==7*len(errors)
    assert np.mean(samples)<3.1 and max(samples)<(26 if hind else 23)
    print(len(samples),'edge interiors, mean, P95 and peak',np.round([np.mean(samples),np.percentile(samples,95),max(samples)],2))
    base=olduv[before[sleeve]]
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
    assert rest.max()<1.8
    vertices,tri=np.unique(faces[sleeve],return_inverse=True)
    tri=tri.reshape(-1,3)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.chestposes')
    with filename.open('rb') as file:
        assert file.readline().strip().decode()==hashlib.sha256(current).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(576,len(targets)+12*len(names))
    assert np.isfinite(samples).all()
    for st in (base,pix[faces[sleeve]]):
        ratios=[]
        for sample in samples:
            pose=sample[len(targets):].reshape(-1,4,3)
            points=v[vertices]+np.einsum('i,ijk->jk',sample[:len(targets)],targets)
            affine=(pose[skin]*weights[:,:,None,None]).sum(1)
            points=np.einsum('ij,ijk->ik',points,affine[:,:3])+affine[:,3]
            ratios.append(stretch(points[tri].astype(float)))
        p95=np.array([np.percentile(ratios[:192],95),np.percentile(ratios[192:],95)])
        print('Walk and EarFan P95 stretch',p95.round(3))
        if st is base:prior=p95
        else:assert np.all(p95<prior) and np.all(p95<3.)
