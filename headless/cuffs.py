import numpy as np,sys,subprocess,json,struct
from pathlib import Path
for lod in range(3):
    path=Path('natural/assets/tiger')/f'tiger-lod{lod}.glb'
    data=subprocess.check_output(['git','-C','tiger-review','show','b6a5ae3:assets/tiger/'+path.name])
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    views=doc['bufferViews']
    chunks=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    key=doc['images'][0]['bufferView']
    rgb=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],input=chunks[key])
    image=np.frombuffer(rgb,'u1').reshape(2048,2048,3).copy()
    def smooth(a,b,t):
        q=np.clip((t-a)/(b-a),0,1)
        return q*q*(3-2*q)
    for side in range(2):
        strip=image[132+195*side:258+195*side,786:887]
        row,col=np.mgrid[132:258,786:887]
        rng=np.random.default_rng(281+side)
        def noise(dx,dy):
            a=(col-786+.17*(row-132))/dx
            b=(row-132)/dy
            r=rng.normal(size=(int(b.max())+2,int(a.max())+2))
            i,j=a.astype(int),b.astype(int)
            m,n=a-i,b-j
            return (1-n)*((1-m)*r[j,i]+m*r[j,i+1])+n*((1-m)*r[j+1,i]+m*r[j+1,i+1])
        hair=noise(1,4)
        tufts=noise(4,8)
        grain=noise(1,1)
        d=867.-col+1.6*hair+.9*tufts
        h=row-.99*hair-.76*tufts-.56*grain
        def mark(mid,width,start,end):
            shape=smooth(start,start+9,d)*(1-smooth(end-21,end,d))
            return (1-smooth(-.8,2.1,abs(h-mid)-shape*width))*shape**.58
        upper=167+3*side+.64*d-.0052*d*d+1.38*np.sin(d*.13+side)
        lower=194+4*side+.24*d+.0034*d*d-1.4*np.sin(d*.16+side)
        ink=mark(upper,5.4-.059*d,-12,63-9*side)
        ink=np.maximum(ink,mark(lower,3.75-.055*d,-12,39+10*side))
        if side:
            ink=np.maximum(ink,.74*mark(upper-1.0-.62*(d-14),2.9-.033*d,9,43))
        else:
            ink=np.maximum(ink,.8*mark(lower+.56*(d-12),2.1,9,29))
        color=strip.astype(float)
        fade=smooth(786,808,col)*(1-smooth(874,886,col))*smooth(134,151,row)*(1-smooth(235,257,row))
        pale=smooth(201,252,h+.13*d)*(.27+.32*smooth(852,795,col))
        base=color+(np.array([224,204,173])-color)*pale[:,:,None]
        pigment=np.array([40,32,29])+(.085*(color[:,:,0]-172)+5*hair+4*grain)[:,:,None]
        coat=base+(np.minimum(base,pigment)-base)*(ink*(.94-.25*smooth(4,51,d)))[:,:,None]
        strip[:]=np.rint(np.clip(color+(coat-color)*fade[:,:,None],0,255))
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

