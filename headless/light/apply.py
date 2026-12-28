"""Apply the sampled visibility as a tint. Reruns replace our color stream."""
import json,struct
import numpy as np
from pathlib import Path
for path in sorted(Path('natural/assets').glob('*/*.glb')):
    data=path.read_bytes()
    end=20+int.from_bytes(data[12:16],'little')
    g=json.loads(data[20:end])
    buf=data[end+8:]
    attrs=g['meshes'][0]['primitives'][0]['attributes']
    if 'COLOR_0' in attrs:
        assert attrs['COLOR_0']==len(g['accessors'])-1
        acc=g['accessors'].pop()
        assert acc['name']=='Pose visibility' and acc['bufferView']==len(g['bufferViews'])-1
        buf=buf[:g['bufferViews'].pop()['byteOffset']]
    def read(name,k):
        a=g['accessors'][attrs[name]]
        b=g['bufferViews'][a['bufferView']]
        return np.frombuffer(buf,'<f4',a['count']*k,b['byteOffset']).reshape(-1,k)
    v=read('POSITION',3)
    uv=read('TEXCOORD_0',2)
    ao=np.load('/private/tmp/'+path.stem+'-ao.npy')
    assert len(v)==len(ao)
    height={'elephant':3.2,'tiger':1.1,'wild-dog':.85}[path.parent.name]
    # Gradual darkening at the sole. The ground projection handles moving shadows.
    sole=.31*np.exp(-np.maximum(v[:,1],0)/(.033*height))
    iris=(uv[:,0]<.145)&(uv[:,1]<( .13 if path.parent.name=='elephant' else .065))
    tint=np.minimum(.58,ao*.83)+sole
    if path.parent.name in ('tiger','wild-dog'):
        # Transfer illumination from the outer neck to the roots buried
        # below the coat. Fade occlusion as the hair clears the surface.
        count=[550,150 if path.parent.name=="wild-dog" else 140,0][int(path.stem[-1])]
        if count:
            head=np.flatnonzero(np.all(np.isclose(uv*2048,[768,1056],atol=.002),axis=1))[0]
            start=head-4*count
            locks=np.arange(start,head).reshape(-1,4)
            root=v[locks[:,:3]].mean(1)
            ds=((v[None,:start]-root[:,None])**2).sum(2)
            near=np.argpartition(ds,4,axis=1)[:,:4]
            inv=1/(.000024+np.take_along_axis(ds,near,1))
            shade=(tint[near]*inv).sum(1)/inv.sum(1)
            tint[locks]=shade[:,None]*[.92,.92,.92,.57]
    if path.parent.name=="tiger":
        # Overlapping digits occlude each other beneath the fur. Soften
        # the baked dark band across the exposed tops of the knuckles.
        toe=np.maximum(v[:,0]-.4346,np.where(v[:,0]<-.25,v[:,0]+.5459,0.))
        knuckle=np.clip((toe-.054)/.044,0.,1.)*np.clip((.083-v[:,1])/.029,0.,1.)
        knuckle*=np.clip((v[:,1]-.007)/.034,0.,1.)
        tint-=.77*knuckle*np.minimum(.58,ao*.83)
    if path.parent.name=='wild-dog':
        # The buried ends of the tapered tail locks never see the sky.
        # Use the exposed shaft for their illumination instead.
        names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
        acc=g['accessors'][attrs['JOINTS_0']]
        view=g['bufferViews'][acc['bufferView']]
        bone=np.frombuffer(buf,{5121:'u1',5123:'<u2'}[acc['componentType']],acc['count']*4,view['byteOffset']).reshape(-1,4)
        ids=np.flatnonzero(np.array([x.startswith('tail') for x in names])[bone[:,0]])
        lod=int(path.stem[-1])
        core=[304,143,49][lod]
        shaft=ids[:core]
        locks=ids[core:core+4*[1550,590,0][lod]].reshape(-1,4)
        if len(locks):
            root=v[locks[:,:3]].mean(1)
            ds=((v[shaft][None]-root[:,None])**2).sum(2)
            near=np.argpartition(ds,3,axis=1)[:,:3]
            inv=1/(.000012+np.take_along_axis(ds,near,1))
            shade=(tint[shaft[near]]*inv).sum(1)/inv.sum(1)
            tint[locks]=shade[:,None]*[1.,1.,1.,.48]
    if path.parent.name=='elephant':
        # The front of a nail catches the sky. The recessed border collects
        # dirt where the keratin meets the skin. Use the authored ring order.
        nail=np.flatnonzero((uv[:,0]*1536>1065)&(uv[:,0]*1536<1276)&(uv[:,1]*1024<99))
        lod=int(path.stem[-1])
        shade=[[.025,.035,.058,.14,.24,.26,.28],[.025,.05,.14,.24,.28],[.035,.081,.23,.28]][lod]
        rings=nail.reshape(14,len(shade),[22,16,10][lod])
        tint[rings]+=np.array(shade)[None,:,None]
    tint[iris]*=.12
    color=np.ones((len(v),4))
    color[:,:3]-=np.minimum(.68,tint)[:,None]*[1.,.966,.905]
    if path.parent.name=='wild-dog':
        # The pale outer coat was losing all texture in direct light. Preserve
        # the dark band and give each guard hair one consistent pigment value.
        tip=np.clip((-v[ids,0]-.815)/.077,0.,1.)
        tip=tip*tip*(3.-2.*tip)
        # A smaller white patch lies toward the base, separated by a black ring.
        band=np.exp(-((v[ids,0]+.718)/.066)**4)
        band*=np.clip((v[ids,0]+.809)/.033,0.,1.)
        tip=np.maximum(tip,band)
        slope=np.clip(read('NORMAL',3)[ids,1]+.22,0.,1.)
        # Keep pale flanks bright under diffuse light.
        if lod==2:
            # Only seven rings. Cover both sides of the pale patch between
            # adjacent rings instead of undersampling its narrow highlight.
            tip=np.maximum(tip,.77*np.clip((-v[ids,0]-.55)/.075,0.,1.))
            slope=np.sqrt(slope)
        pigment=1.-tip*(.023+.254*slope**1.7)
        if len(locks):
            idx=np.searchsorted(ids,locks)
            noise=np.random.default_rng(5312).uniform(-.046,.046,len(locks))
            pigment[idx]=(pigment[idx].mean(1)+noise*tip[idx].mean(1))[:,None]
        color[ids,:3]*=np.minimum(1.,pigment[:,None])
    assert np.all((color>=0.) & (color<=1.))
    rgba=np.rint(color*255).astype('u1').tobytes()
    attrs['COLOR_0']=len(g['accessors'])
    g['accessors'].append(dict(name='Pose visibility',type='VEC4',normalized=True,count=len(v),componentType=5121,bufferView=len(g['bufferViews'])))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(rgba),target=34962))
    buf+=rgba
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
