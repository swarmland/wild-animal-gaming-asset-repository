import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in ([int(sys.argv[1])] if len(sys.argv)>1 else range(3)):
    path=Path('natural/assets/tiger')/f'tiger-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','tiger-review','show','3e4d47e:assets/tiger/'+path.name])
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
    for front in [True,False]:
        for sign in [1,-1]:
            idx=np.flatnonzero((y<.001)&((x>0)==front)&(z*sign>0))
            rings=np.split(idx,np.where(np.diff(idx)>1)[0]+1)
            assert len(rings)==6
            for num,ring in enumerate(rings[:5]):
                big=num==0
                n=len(ring)
                cap=rings[5] if big else ring
                which=np.flatnonzero(np.isin(faces,cap).all(1))
                assert len(which)==n-2
                center=v[ring].mean(0)
                center[1]=.00085
                theta=np.arange(n)*2*np.pi/n
                unit=np.stack([np.cos(theta),np.sin(theta)],1)
                k=(0 if front else 1) if big else (2 if front else 6)+num-1
                origin=np.array([84 if front else 248,278]) if big else np.array([43+82*(num-1),403 if front else 486])
                st=origin+(70 if big else 35)*unit
                if sign==1:
                    boundary.extend(np.c_[np.full(n,k),pix[ring]])
                bent=np.stack([unit[:,0]*(.51 if big else .31),np.full(n,-1.),unit[:,1]*(.55 if big else .54)],1)
                bent/=np.linalg.norm(bent,axis=1)[:,None]
                for j,i in enumerate(ring):
                    if lod!=2:
                        position[i][1]+=(.0026 if big else .0016)
                    shading[i]=bent[j]
                if lod==2 and not big:
                    # Spread the forward arc over three points. Keep the toe
                    # width, contact heights and rear attachment unchanged.
                    for row in range(4):
                        ix=ring+n*row
                        cx=v[ix,0].mean()
                        radius=v[ix[0],0]-cx
                        for j,factor in [(0,.91),(1,.575),(4,.575)]:
                            position[ix[j]][0]=cx+factor*radius
                if big:
                    # Existing fan has private corner indices. Use them on the
                    # contact plane and add a rolled edge to the two finer meshes.
                    for i in cap:
                        j=np.flatnonzero((v[ring]==v[i]).all(1)).item()
                        if lod==2:
                            coords[i]=st[j]/2048
                            shading[i]=bent[j]
                        else:
                            position[i]=center+.72*(v[ring[j]]-center)
                            coords[i]=(origin+50.4*unit[j])/2048
                            shading[i]=[0.,-1.,0.]
                    if lod==2:continue
                    inner=[cap[np.flatnonzero((v[cap]==v[i]).all(1))[0]] for i in ring]
                    outer=[add(i,position[i],st[j],bent[j]) for j,i in enumerate(ring)]
                    for j in range(n):
                        k=(j+1)%n
                        extra.extend([(outer[j],outer[k],inner[k]),(outer[j],inner[k],inner[j])])
                else:
                    rim=[add(i,position[i],st[j],bent[j]) for j,i in enumerate(ring)]
                    if lod==2:
                        out[which]=np.array(rim)[faces[which]-ring[0]]
                    else:
                        mid=add(ring[0],center,origin,[0.,-1.,0.])
                        fan=[(rim[j],rim[(j+1)%n],mid) for j in range(n)]
                        out[which]=fan[:-2]
                        extra.extend(fan[-2:])
    newfaces=np.vstack([out,extra]).astype('<u2') if extra else out
    assert len(newfaces)<=[50000,20000,5000][lod]
    views=gltf['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    for k,img in enumerate(gltf['images']):
        Path('/private/tmp/sole-%d.png'%k).write_bytes(chunks[img['bufferView']])
    np.array(boundary,dtype='<f4').tofile('/private/tmp/sole-rim.bin')
    subprocess.run(['/Applications/Godot-4.7.2.app/Contents/MacOS/Godot','--headless','--path','natural','--script','res://sources/sole.gd'],check=True)
    for k,img in enumerate(gltf['images']):
        chunks[img['bufferView']]=Path('/private/tmp/sole-out-%d.png'%k).read_bytes()
    replacements={attrs['POSITION']:position,attrs['NORMAL']:shading,attrs['TEXCOORD_0']:coords}
    if lod==2:
        sys.path.insert(0,'natural')
        from paw_load import targets
        pt=np.array(position)
        changed=np.flatnonzero((pt[:len(v)]!=v).any(1)&(y>.005))
        # Transform the moving tissue deltas at the revised knuckle positions.
        labels=gltf['meshes'][0]['extras']['targetNames']
        for label,dp,dn in targets(pt[changed].astype(float),np.array(shading)[changed].astype(float)):
            for key,delta in [('POSITION',dp),('NORMAL',dn)]:
                k=prim['targets'][labels.index(label)][key]
                values=read(k,3)
                replacements[k]=np.vstack([values,values[copies]])
                replacements[k][changed]=delta
    for k in set(attrs.values()).union(*[set(t.values()) for t in prim['targets']]):
        a=gltf['accessors'][k]
        assert a['count']==len(v)
        val=read(k,int(a['type'][-1]))
        val=np.vstack([val,val[copies]]) if k not in replacements else np.array(replacements[k],dtype='<f4')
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

