"""Compare the rear hide with 3a50a3d from the repository root."""
from pathlib import Path
import subprocess,json
import numpy as np

def model(data):
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    parts=[]
    for buf in doc['bufferViews']:
        start=end+8+buf.pop('byteOffset',0)
        parts.append(data[start:start+buf.pop('byteLength')])
    del doc['buffers'][0]['byteLength']
    images=[]
    for item in doc['images']:
        i=item['bufferView']
        rgb=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],input=parts[i])
        images.append(np.frombuffer(rgb,'u1').reshape(1024,-1,3).astype(float))
        parts[i]=None
    return doc,parts,images

def sample(im,p):
    xy=p*[im.shape[1]/1536.,1]-.5
    i,j=np.floor(xy).astype(int).T
    a,b=(xy-np.floor(xy)).T[:,:,None]
    return ((1-a)*im[j,i]+a*im[j,i+1])*(1-b)+((1-a)*im[j+1,i]+a*im[j+1,i+1])*b

for lod in range(3):
    path=Path('assets/elephant')/f'elephant-lod{lod}.glb'
    base='3a50a3d35df894341a584c35625e07d0aeeba2ec'
    old,previous,before=model(subprocess.check_output(['git','show',base+':'+str(path)]))
    from crown_uv import before_crown
    doc,parts,after=model(before_crown(path,path.read_bytes()))
    # Later lid shading and Walk changes are covered by check_curl.py.
    painted,buffers,colors=model(subprocess.check_output(['git','show','545ec76:'+str(path)]))
    assert old==painted and previous==buffers
    assert all(np.array_equal(a,b) for a,b in zip(colors,after))
    p=doc['meshes'][0]['primitives'][0]
    def read(idx,dtype,n):
        return np.frombuffer(parts[doc['accessors'][idx]['bufferView']],dtype).reshape(-1,n)
    v=read(p['attributes']['POSITION'],'<f4',3)
    pix=read(p['attributes']['TEXCOORD_0'],'<f4',2)*[1536,1024]
    faces=read(p['indices'],'<u2',3)
    u,w=pix.T
    region=(u>1204)&(u<1346)&(w>206)&(w<463)
    ids=np.unique(v,axis=0,return_inverse=True)[1].flatten()
    a,b=np.flatnonzero(region),np.flatnonzero(~region)
    _,i,j=np.intersect1d(ids[a],ids[b],return_indices=True)
    ring=a[i]
    order=np.arctan2(w[ring]-334,u[ring]-1275).argsort()
    rim=pix[ring[order]]
    flank=pix[b[j[order]]]
    assert len(rim)==[36,24,16][lod]
    def around(points):
        return np.concatenate([points*(1-t)+np.roll(points,1,axis=0)*t for t in np.arange(32)/32])
    def error(img):
        return np.abs(sample(img,around(rim))-sample(img,around(flank))).mean(1)
    print(path.name)
    for prior,current in zip(before,after):
        y,x=np.where((prior!=current).any(2))
        x=(x+.5)*1536/current.shape[1]
        assert np.all(((x>=84)&(x<152)&(y>=272)&(y<532))|((x>=1208)&(x<1342)&(y>=216)&(y<452)))
        print(len(x),'changed texels, mean and peak edge difference',[(round(float(e.mean()),3),round(float(e.max()),3)) for e in (error(prior),error(current))])
        a,b=error(prior),error(current)
        assert b.mean()<a.mean() and b.max()<a.max()
    def direction(img):
        gray=img[240:428,1224:1326]@[.2126,.7152,.0722]
        y,x=np.mgrid[240:428,1224:1326]
        r=((x+.5-1275)/60.75)**2+((y+.5-334)/108.56)**2
        dy,dx=np.gradient(gray)
        return np.mean(abs(dy[r<.75]))/np.mean(abs(dx[r<.75]))
    print("vertical to horizontal gradient ratio",direction(before[0]),direction(after[0]))
    assert abs(direction(after[0])-1)<abs(direction(before[0])-1)
