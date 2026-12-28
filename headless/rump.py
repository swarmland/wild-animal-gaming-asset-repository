import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/elephant')/f'elephant-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','elephant-review','show','3a50a3d:assets/elephant/'+path.name])
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    views=doc['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    key=doc['images'][0]['bufferView']
    def read(name,n):
        at=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes'][name]]
        return np.frombuffer(chunks[at['bufferView']],'<f4').reshape(-1,n)
    pix=read('TEXCOORD_0',2)*[1536,1024]
    v=read('POSITION',3)
    u,w=pix.T
    x,y,z=v.T
    p=doc['meshes'][0]['primitives'][0]
    faces=np.frombuffer(chunks[doc['accessors'][p['indices']]['bufferView']],'<u2').reshape(-1,3)
    region=(u>1204)&(u<1346)&(w>206)&(w<463)
    pick=region[faces].all(1)
    grid,idx=np.unique(faces[pick],return_inverse=True)
    f=idx.reshape(-1,3)
    q=pix[grid]
    def decode(i):
        raw=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=chunks[doc['images'][i]['bufferView']])
        return np.frombuffer(raw,'u1').reshape(1024,-1,3).astype(float)
    def sample(im,x,y):
        x=x*im.shape[1]/1536.-.5
        y=y-.5
        i,j=x.astype(int),y.astype(int)
        a,b=(x-i)[...,None],(y-j)[...,None]
        return ((1-a)*im[j,i]+a*im[j,i+1])*(1-b)+((1-a)*im[j+1,i]+a*im[j+1,i+1])*b
    def smooth(a,b,t):
        d=np.clip((t-a)/(b-a),0,1)
        return d*d*(3-2*d)
    def mix(a,b,t):
        return a+(b-a)*t[...,None]
    def field(X,Y,front):
        rng=np.random.default_rng(1289+int(front))
        def noise(n):
            im=rng.normal(size=(1024,1536,1))
            return sample(im,X/n+3,Y/n+3)[...,0]
        flow=noise(12)
        fibre=noise(3)
        grit=noise(1)
        if front:
            u=312+1.85*(X-103)+4*flow+.7*fibre
            t=356+1.18*(Y-402)+4*flow+1.2*fibre
        else:
            u=343+1.92*(X-1275)+5.5*flow+1.14*fibre
            t=365+1.17*(Y-334)-.0063*(X-1275)**2+4.3*flow+1.1*fibre
        skin=sample(base,u,t)
        if front:
            # The lowermost folds compress in the narrow strip beside the rear leg.
            detail=sample(base,281+1.71*(X-102)+.6*(Y-449)+3.1*flow,305+1.62*(Y-433)+1.33*fibre)
            light=skin*.31+detail*.5+np.array([133,108,90])*.19
            skin=mix(skin,light,smooth(394,473,Y))
        return skin*(1+.078*grit+.057*fibre+.024*flow)[...,None]
    ids=np.unique(v,axis=0,return_inverse=True)[1].flatten()
    a,b=np.flatnonzero(region),np.flatnonzero(~region)
    _,i,j=np.intersect1d(ids[a],ids[b],return_indices=True)
    ring=a[i]
    order=np.arctan2(w[ring]-334,u[ring]-1275).argsort()
    rim=pix[ring[order]]
    flank=pix[b[j[order]]]
    base=decode(0)
    color=base.copy()
    Y,X=np.mgrid[272:532,84:152]+.5
    blend=smooth(85,94,X)*smooth(151,128,X)*smooth(274,314,Y)*smooth(531,512,Y)
    old=base[272:532,84:152]
    color[272:532,84:152]=mix(old,field(X,Y,True),blend*.92)
    Y,X=np.mgrid[216:452,1208:1342]+.5
    d=np.full_like(X,1e4)
    s=np.zeros_like(X)
    t=np.zeros_like(Y)
    for i,point in enumerate(rim):
        r=rim[i-1]-point
        f=np.clip(((X-point[0])*r[0]+(Y-point[1])*r[1])/(r@r),0.,1.)
        dist=np.hypot(X-point[0]-f*r[0],Y-point[1]-f*r[1])
        use=dist<d
        d[use]=dist[use]
        s[use],t[use]=flank[i,:,None]+(flank[i-1]-flank[i])[:,None]*f[use]
    inside=((X-1275)/60.75)**2+((Y-334)/108.56)**2<1.
    d[~inside]=0.
    old=base[216:452,1208:1342]
    fresh=mix(field(X,Y,False),old,.14+.29*smooth(44,4,abs(X-1275)))
    def continuation(sheet):
        # Follow the side's vertical coordinate and turn into a new fold across the rim.
        root=sample(sheet,s,t)
        across=sample(sheet,100+(X-1275)*.115+d*1.12,402.5+(Y-334)*.981+.18*d)
        return mix(root,across,smooth(0,2.6,d))
    color[216:452,1208:1342]=mix(continuation(color),fresh,smooth(.4,14.,d))
    for layer in range(3):
        img=decode(layer)
        if not layer:
            img=color
        else:
            lum=color@np.array([.2126,.7152,.0722])/255
            gy,gx=np.gradient(lum)
            normal=np.stack([-1.9*gx,2.45*gy,np.ones_like(gx)],2)
            normal=127.5*(1+normal/np.linalg.norm(normal,axis=2,keepdims=True))
            rough=np.stack([np.ones_like(gx),.81+.13*gx,np.zeros_like(gx)],2)*255
            sheet=rough if layer==1 else normal
            yy,xx=np.mgrid[272:532,57:101]+.5
            side=img[272:532,57:101]
            side[:]=mix(side,sample(sheet,xx*1.5,yy),blend[:,(xx[0]*1.5).astype(int)-84]*.86)
            yy,xx=np.mgrid[216:452,806:894]+.5
            co=(xx[0]*1.5).astype(int)-1208
            img[216:452,806:894]=mix(continuation(img)[:,co],sample(sheet,xx*1.5,yy),smooth(.3,10.,d[:,co]))
        scale=img.shape[1]/1536.
        for repeat in range(6):
            diff=sample(img,*flank.T)-sample(img,*rim.T)
            for dx in [0,1]:
                for dy in [0,1]:
                    img[(rim[:,1]-.5).astype(int)+dy,(rim[:,0]*scale-.5).astype(int)+dx]+=diff
            img[:]=np.clip(img,0,255)
        chunks[doc['images'][layer]['bufferView']]=subprocess.check_output(['ffmpeg','-v','error','-f','rawvideo','-s',f'{img.shape[1]}x1024','-pix_fmt','rgb24','-i','pipe:0','-frames:v','1','-c:v','png','-f','image2pipe','pipe:1'],input=np.rint(img).astype('u1').tobytes())

    buf=bytearray()
    for b,part in zip(views,chunks):
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    doc['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

