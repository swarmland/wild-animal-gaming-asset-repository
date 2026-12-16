"""Measure shoulder texture stretch on poses exported by sample_throat.gd."""
from pathlib import Path
import json, sys, hashlib
import numpy as np

thigh = '--thigh' in sys.argv
ventral = '--ventral' in sys.argv or thigh
for lod in range(3):
    path = Path(__file__).parent / f'wild-dog-lod{lod}.glb'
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
    faces = read(prim['indices'], 1).reshape(-1, 3)
    x,y,_ = v.T
    uv = read(attrs['TEXCOORD_0'], 2).astype(float)*2048
    u,w = uv.T
    keep = (x>.145)&(x<.515)&(y>.275)&(y<.755)&(u<1350)&(w<480)
    if ventral:
        # Include both the leg and torso islands at the brisket.
        keep=(x>-.45)&(x<.52)&(y>.2)&(y<.75)
        if thigh:
            keep=(x>-.62)&(x<-.08)&(y>.15)&(y<.69)
    faces = faces[keep[faces].all(1)]
    if not ventral:
        assert len(faces) == [1024,438,153][lod]
    texture = uv[faces][:,1:] - uv[faces][:,:1]
    vertices = np.unique(faces)
    faces = np.searchsorted(vertices, faces)
    skin=read(attrs['JOINTS_0'],4)[vertices]
    weights=read(attrs['WEIGHTS_0'],4)[vertices]
    names=gltf['skins'][0]['joints']
    targets=np.array([read(t['POSITION'],3)[vertices] for t in prim['targets']])
    filename=Path(sys.argv[sys.argv.index('--')+1])/(path.stem+'.pose')
    with filename.open('rb') as file:
        digest=file.readline().strip().decode()
        assert digest==hashlib.sha256(data).hexdigest()
        samples=np.fromfile(file,'<f4').reshape(120,len(targets)+12*len(names))
    assert np.isfinite(samples).all()


    # Compare the mapping of the added markings against the original UVs.
    # Use the broad field only. Individual fibres are intentionally long.
    mm=v[vertices].astype(float)*1000
    x,y,z=mm.T
    def fade(a,b,t):
        w=np.clip((t-a)/(b-a),0,1)
        return w*w*(3.-2.*w)
    if ventral:
        front=fade(120,290,x)
        base=403-.32*np.minimum(x,0)-41*front
        mask=(fade(-340,-210,x)*fade(431,324,x)
              *fade(126-69*front,48-29*front,abs(z))
              *fade(base-73,base-27,y)*fade(base+149,base+64,y))
        if thigh:
            mask=(fade(-553,-463,x)*fade(-165,-272,x)
                  *fade(243,345,y)*fade(567,497,y)*fade(108,58,abs(z)))
        inside=mask[faces].mean(axis=1)>.5
        print(path.name,'thigh triangles' if thigh else 'ventral triangles',inside.sum())
        assert inside.any()
        field=np.column_stack((x+.27*z,y,z-.19*x))*[.016,.018,.022]
    else:
        mask=(fade(160,240,x)*fade(463,386,x)*fade(267,336,y)*fade(540,445,y)
              *fade(97,61,abs(z))*fade(3,38,abs(z)))
        inside=mask[faces].mean(axis=1)>.5
        assert inside.any()
        print('Inner triangles',inside.sum())
        assert (np.ptp(np.sign(z[faces[inside]]),axis=1)==0).all()
        x,y,z=x-316,y-378,abs(z)-63
        field=np.column_stack((x+.36*y,z,y-.27*x))*[.036,.033,.027]
    field_edges=field[faces][:,1:]-field[faces][:,:1]
    def stretch(points,edges=texture):
        a,b,c = points[faces].transpose(1,0,2)
        ab,ac = b-a,c-a
        d = np.linalg.norm(ab,axis=1)
        plane = np.stack([d,np.zeros_like(d),(ac*ab).sum(1)/d,
                          np.linalg.norm(np.cross(ab,ac),axis=1)/d],axis=1)
        high,low = np.linalg.svd(np.linalg.solve(plane.reshape(-1,2,2),edges),
                                 compute_uv=False).T
        return high/low

    ratios = []
    field_ratios = []
    for sample in samples:
        pose = sample[len(targets):].reshape(-1,4,3).astype(float)
        affine = (pose[skin]*weights[:,:,None,None]).sum(1)
        w = sample[:len(targets)].copy()
        base = v[vertices].astype(float) + np.einsum('i,ijk->jk',w,targets)
        points = np.einsum('ij,ijk->ik',base,affine[:,:3])+affine[:,3]
        ratios.append(stretch(points))
        field_ratios.append(stretch(points,field_edges))
    for clip,section in [('Trot',slice(0,60)),('Listen',slice(60,None))]:
        measures=[np.percentile(np.array(r)[section,inside],95) for r in (ratios,field_ratios)]
        assert measures[1] < measures[0]
        print(clip,'thigh' if thigh else 'ventral' if ventral else 'inner foreleg','p95 UV vs marking field',np.round(measures,2))
    if ventral:
        continue
    for name, values in [('Bind',stretch(v[vertices].astype(float))),
                         ('Trot',ratios[:60]),('Listen',ratios[60:])]:
        p95 = np.percentile(values,95)
        print(path.name,name,'p95',round(p95,2),'max',round(np.max(values),2))
        assert np.isfinite(values).all() and p95 < 9
