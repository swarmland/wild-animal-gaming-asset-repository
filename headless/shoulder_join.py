import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/tiger')/f'tiger-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','tiger-review','show','f82d21b:assets/tiger/'+path.name])
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    views=doc['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    key=doc['images'][0]['bufferView']
    def read(name,n):
        at=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes'][name]]
        return np.frombuffer(chunks[at['bufferView']],'<f4').reshape(-1,n)
    pix=read('TEXCOORD_0',2)*2048
    v=read('POSITION',3)
    u,w=pix.T
    x,y,z=v.T
    prim=doc['meshes'][0]['primitives'][0]
    faces=np.frombuffer(chunks[doc['accessors'][prim['indices']]['bufferView']],'<u2').reshape(-1,3)
    ids=np.unique(v,axis=0,return_inverse=True)[1].ravel()
    raw=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=chunks[key])
    image=np.frombuffer(raw,'u1').reshape(2048,2048,3).astype(float)
    def sample(img,p):
        i,j=np.floor(p-.5).astype(int).T
        a,b=(p-.5-np.floor(p-.5)).T[:,:,None]
        return (1-b)*((1-a)*img[j,i]+a*img[j,i+1])+b*((1-a)*img[j+1,i]+a*img[j+1,i+1])
    pairs={}
    seams=[]
    for i,j in zip(faces.ravel(),np.roll(faces,-1,1).ravel()):
        if (ids[j],ids[i]) in pairs:
            b,a=pairs.pop((ids[j],ids[i]))
            if (i!=a or j!=b) and .12<(x[i]+x[j])/2<.69 and .42<(y[i]+y[j])/2<.94:
                seams.append([i,j,a,b])
        else:pairs[ids[i],ids[j]]=i,j
    seams=np.array(seams)
    alpha=np.linspace(0,1,33)[:,None,None]
    def line(a,b):return pix[a]*(1-alpha)+pix[b]*alpha
    i,j,a,b=seams.T
    left,right=line(i,j),line(a,b)
    def errors(img):
        return abs(sample(img,left.reshape(-1,2))-sample(img,right.reshape(-1,2))).reshape(33,-1,3).mean(2)
    region=(u>=1171)&(u<=1514)&(w>=527)&(w<=671)
    patch=region[faces].all(1)
    weld={}
    for m,n in zip(faces[~patch].ravel(),np.roll(faces[~patch],-1,1).ravel()):
        weld[ids[n],ids[m]]=pix[[n,m]]
    out=image.copy()
    for side in (-1,1):
        tr=faces[patch&(z[faces].mean(1)*side>0)]
        low=1164 if side<0 else 1345
        y0=520
        Y,X=np.mgrid[y0:y0+159,low:low+177]+.5
        xy=np.stack([X,Y],axis=2)
        d=np.full(X.shape,np.inf)
        near=np.zeros_like(xy)
        constraints=[]
        for m,n in zip(tr.ravel(),np.roll(tr,-1,1).ravel()):
            if (ids[m],ids[n]) not in weld:continue
            src=weld[ids[m],ids[n]]
            delta=pix[n]-pix[m]
            frac=np.clip(((xy-pix[m])*delta).sum(2)/(delta@delta),0,1)
            dist=np.linalg.norm(xy-pix[m]-delta*frac[...,None],axis=2)
            use=dist<d
            near[use]=src[0]+(src[1]-src[0])*frac[use,None]
            d[use]=dist[use]
            t=np.linspace(0,1,65)[:,None]
            constraints.append(np.c_[pix[m]+delta*t,src[0]+(src[1]-src[0])*t])
        inside=np.zeros(X.shape,bool)
        for triangle in pix[tr]:
            hit=((xy>=triangle.min(0))&(xy<=triangle.max(0))).all(2)
            bc=(xy[hit]-triangle[0])@np.linalg.inv(triangle[1:]-triangle[0])
            inside[hit]|=(bc.min(1)>=0)&(bc.sum(1)<=1)
        rim=sample(image,near.reshape(-1,2)).reshape(*d.shape,3)
        # Smooth only the low-frequency pigment. Anchor the exterior and the rim.
        field=rim.copy()
        for step in [10,7,4,3,2,1]*7:
            pad=np.pad(field,((step,step),(step,step),(0,0)),mode='edge')
            avg=(pad[:-2*step,step:-step]+pad[2*step:,step:-step]+pad[step:-step,:-2*step]+pad[step:-step,2*step:])*.25
            blend=np.where(inside,np.clip(d/step,0,1),0.)[...,None]
            field=avg*blend+rim*(1-blend)
        rng=np.random.default_rng(751+side)
        def grain(dx,dy):
            h=(X-low+.17*(Y-520))/dx
            r=(Y-520)/dy
            data=rng.normal(size=(int(r.max())+2,int(h.max())+2))
            a,b=h.astype(int),r.astype(int)
            tx,ty=h-a,r-b
            return (1-ty)*((1-tx)*data[b,a]+tx*data[b,a+1])+ty*((1-tx)*data[b+1,a]+tx*data[b+1,a+1])
        hair=grain(1,6)*.064+grain(4,10)*.053+grain(1,1)*.036
        softness=np.where(inside,np.clip((d-.4)/5,0,1),0)
        body=image[y0:y0+159,low:low+177]
        cream=np.clip((Y-540)/53,0,1)[...,None]
        tone=np.array([176.,109.,54.])+(np.array([218.,204.,184.])-np.array([176.,109.,54.]))*cream
        front=np.clip((X-low-82)/58,0,1)
        tone=tone*(1-front[...,None])+np.array([179.,111.,57.])*front[...,None]
        weight=np.clip((d-3)/26,0,.66)[...,None]
        tint=field*(1-weight)+tone*weight
        tint=tint*(1-.42*front[...,None]*softness[...,None])+tone*.42*front[...,None]*softness[...,None]
        tint*=1+hair[...,None]*softness[...,None]
        out[y0:y0+159,low:low+177]=tint
        st=np.vstack(constraints)
        xy=st[:,:2]
        target=sample(image,st[:,2:])
        ix,iy=np.floor(xy-.5).astype(int).T
        junction=np.unique(tr)
        junction=junction[np.isin(ids[junction],ids[~region])]
        cx,cy=np.floor(pix[junction]-.5).astype(int).T
        goal=sample(image,pix[junction])
        for iteration in range(42):
            delta=target-sample(out,xy)
            total=np.zeros((159,177))
            shift=np.zeros((159,177,3))
            for dx in (0,1):
                for dy in (0,1):
                    wgt=(1-abs(ix+dx+.5-xy[:,0]))*(1-abs(iy+dy+.5-xy[:,1]))
                    loc=(iy+dy-y0,ix+dx-low)
                    np.add.at(total,loc,wgt)
                    np.add.at(shift,loc,delta*wgt[:,None])
            part=out[y0:y0+159,low:low+177]
            part[:]=np.clip(part+shift/np.maximum(.05,total[...,None]),0,255)
            # Keep the vertex matches while fitting the rest of each edge.
            for _ in range(2):
                correction=goal-sample(out,pix[junction])
                for dx in (0,1):
                    for dy in (0,1):
                        out[cy+dy,cx+dx]=np.clip(out[cy+dy,cx+dx]+correction,0,255)
    image=np.rint(np.clip(out,0,255)).astype('u1')
    print(lod, errors(image.astype(float)).mean(),errors(image.astype(float)).max())

    chunks[key]=subprocess.check_output(['ffmpeg','-v','error','-f','rawvideo','-s','2048x2048','-pix_fmt','rgb24','-i','pipe:0','-frames:v','1','-c:v','png','-f','image2pipe','pipe:1'],input=image.tobytes())

    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    doc['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

