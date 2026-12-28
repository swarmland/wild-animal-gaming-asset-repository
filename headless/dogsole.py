import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in ([int(sys.argv[1])] if len(sys.argv)>1 else range(3)):
    path=Path('natural/assets/wild-dog')/f'wild-dog-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','wild-dog-review','show','e4631ab:assets/wild-dog/'+path.name])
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

    pix=uv*2048
    x,y,z=v.T
    u,w=pix.T

    normals=read(attrs['NORMAL'],3)
    position=list(v.copy())
    coords=list(uv.copy())
    shading=list(normals.copy())
    copies=[]
    out=faces.copy()
    extra=[]
    def add(i,p,q,r):
        copies.append(i)
        position.append(p)
        coords.append(q/2048)
        shading.append(r)
        return len(position)-1
    boundary=[]
    # Each original sole fan has three independent indices per face.
    ids=np.unique(v,axis=0,return_inverse=True)[1].ravel()
    base=(y[faces]<.001).all(1)
    tint=list(read(attrs['COLOR_0'],4))
    for front in [True,False]:
        for sign in [1,-1]:
            idx=np.flatnonzero((y<.001)&((x>0)==front)&(z*sign>0))
            rings=np.split(idx,np.where(np.diff(idx)>1)[0]+1)[:5]
            for num,ring in enumerate(rings):
                big=num==0
                n=len(ring)
                which=np.flatnonzero(base&np.isin(ids[faces],ids[ring]).all(1))
                assert len(which)==n-2
                k=(0 if front else 1) if big else (2 if front else 6)+num-1
                origin=np.array([118 if front else 339,621]) if big else np.array([63+110*(num-1),787 if front else 900])
                angle=np.arange(n)*2*np.pi/n
                unit=np.stack([np.cos(angle),np.sin(angle)],1)
                edge=ring
                if big:
                    levels=[3,2,1][lod]
                    edge=ring+levels*n
                    segment=(faces>=ring[0]).all(1)&(faces<=edge[-1]).all(1)&(faces>=ring[0]+n).any(1)
                    assert segment.sum()==levels*2*n
                    for level in range(levels):
                        for j,i in enumerate(ring+level*n):
                            coords[i]=(origin+(58+36*level/levels)*unit[j])/2048
                    for j,i in enumerate(edge):
                        dup=add(i,v[i],origin+94*unit[j],normals[i])
                        tint.append(tint[i])
                        out[segment[:,None]&(faces==i)]=dup
                if sign==1:boundary.extend(np.c_[np.full(n,k),pix[edge]])
                st=origin+(58 if big else 46)*unit
                center=v[ring].mean(0)
                center[1]=.00085
                if big:
                    center[0]=.369 if front else -.415
                    center[2]=sign*.0944
                bevel=big or lod<2
                for j,i in enumerate(ring):
                    p=position[i]
                    if big:
                        p[0]=center[0]+(.026 if front else .024)*unit[j,0]
                        p[2]=center[2]+(.027 if front else .025)*unit[j,1]
                    else:
                        p[0]+=.0015
                    if bevel:p[1]+=.00165 if big else .001
                    r=np.array([.48*unit[j,0],-1.,.53*unit[j,1]])
                    shading[i]=r/np.linalg.norm(r)
                if lod==2 and not big:
                    # Widen the fore edge in horizontal sections but leave
                    # the tip beneath the nail and the rear anchors fixed.
                    for row in range(3):
                        band=ring+row*n
                        radius=v[band[0],0]-v[band,0].mean()
                        for j in (1,4):
                            position[band[j]][0]+=.33*radius
                if not big:center[0]+=.0015
                def assign(dst,j):
                    src=ring[j%n]
                    if j==n:
                        position[dst]=center
                        coords[dst]=origin/2048
                        shading[dst]=[0.,-1.,0.]
                        tint[dst]=np.mean(np.array([tint[i] for i in ring]),axis=0).round()
                    else:
                        position[dst]=position[src]
                        coords[dst]=st[j]/2048
                        shading[dst]=shading[src]
                        tint[dst]=tint[src]
                if bevel:
                    for j in range(n):
                        if j<n-2:targets=faces[which[j]]
                        else:
                            targets=[]
                            for h in range(3):
                                targets.append(add(ring[0],center,origin,[0.,-1.,0.]))
                                tint.append(tint[ring[0]])
                            extra.append(targets)
                        for dst,offset in zip(targets,(j,(j+1)%n,n)):assign(dst,offset)
                else:
                    for dst in faces[which].flatten():
                        assign(dst,np.flatnonzero(ids[ring]==ids[dst]).item())
    newfaces=np.vstack([out,extra]).astype('<u2') if extra else out
    assert len(newfaces)<=[50000,20000,5000][lod]
    views=gltf['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    for k,img in enumerate(gltf['images']):
        Path('/private/tmp/dogsole-%d.png'%k).write_bytes(chunks[img['bufferView']])
    np.array(boundary,dtype='<f4').tofile('/private/tmp/dogsole-rim.bin')
    subprocess.run(['/Applications/Godot-4.7.2.app/Contents/MacOS/Godot','--headless','--path','natural','--script','res://sources/dogsole.gd'],check=True)
    for k,img in enumerate(gltf['images']):
        chunks[img['bufferView']]=Path('/private/tmp/dogsole-out-%d.png'%k).read_bytes()
    replacements={attrs['COLOR_0']:tint,attrs['POSITION']:position,attrs['NORMAL']:shading,attrs['TEXCOORD_0']:coords}
    for k in set(attrs.values()).union(*[set(t.values()) for t in prim['targets']]):
        a=gltf['accessors'][k]
        assert a['count']==len(v)
        val=read(k,int(a['type'][-1]))
        val=np.vstack([val,val[copies]]) if k not in replacements else np.array(replacements[k],dtype=val.dtype)
        a['count']=len(val)
        if 'min' in a:a.update(min=val.min(0).tolist(),max=val.max(0).tolist())
        chunks[a['bufferView']]=val.tobytes()
    ac=gltf['accessors'][prim['indices']]
    chunks[ac['bufferView']]=newfaces.tobytes()
    ac['count']=newfaces.size
    if 'max' in ac:ac['max']=[int(newfaces.max())]
    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    gltf['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(gltf,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

