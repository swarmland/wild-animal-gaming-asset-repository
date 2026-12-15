import json,subprocess,pathlib,numpy as np
def read(data):
 e=20+int.from_bytes(data[12:16],'little')
 g=json.loads(data[20:e])
 def view(i):
  b=g['bufferViews'][i];s=e+8+b.get('byteOffset',0)
  return data[s:s+b['byteLength']]
 def attr(k):
  a=g['accessors'][g['meshes'][0]['primitives'][0]['attributes'][k]]
  return np.frombuffer(view(a['bufferView']),'<f4').reshape(a['count'],-1)
 return g,view,attr
def decode(blob):
 data=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgb24','-'],input=blob)
 return np.frombuffer(data,np.uint8).reshape(2048,2048,3)
for f in sorted(pathlib.Path('assets/tiger').glob('tiger-lod*.glb')):
 # The subsequent shoulder unwrap intentionally changed indices and the chest.
 g,view,attr=read(subprocess.check_output(['git','show','2546782ec4c418080699e38f83f5f5914d8a7e19:'+str(f)]))
 now,cur,_=read(f.read_bytes())
 old,v,_=read(subprocess.check_output(['git','show','a3875102966213b139aa0357a2a04a210bed9c49:'+str(f)]))
 idx=g['images'][0]['bufferView']
 assert len(g['bufferViews'])==len(old['bufferViews'])
 assert [i for i in range(len(g['bufferViews'])) if view(i)!=v(i)]==[idx]
 p=attr('POSITION');uv=attr('TEXCOORD_0')*2048
 a,b=decode(v(idx)),decode(view(idx))
 assert np.array_equal(b[302:1088,1708:1876],decode(cur(now["images"][0]["bufferView"]))[302:1088,1708:1876])
 for doc in (g,old):
  for entry in doc['bufferViews']: entry.pop('byteOffset',None)
  doc['bufferViews'][idx].pop('byteLength')
  doc['buffers'][0].pop('byteLength')
 assert g==old
 y,x=np.where(np.any(a!=b,axis=2))
 assert np.all((y>=302)&(y<1544)&(abs(x-1791.5)<82)&((abs(x-1791.5)<10)|((y>576)&(y<1186))))
 _,r=np.unique(p,axis=0,return_inverse=True)
 seam=np.isin(r.ravel(),r.ravel()[uv[:,0]<1536])
 u,w=uv.T
 region=(abs(u-1792)<86)&(w>295)&(w<1546)
 rim=uv[region&seam]
 assert len(rim)>0
 for i,j in rim.astype(int):
  assert np.array_equal(a[j-3:j+3,i-3:i+3],b[j-3:j+3,i-3:i+3])
 print(f.name,len(x),'changed texels,',len(rim),'unchanged rim neighborhoods')
 for im in (a,b):
  mid=im[670:1090,1777:1807].mean(2)
  print('center median %.2f, pixels below 100 %.2f%%'%(np.median(mid),100*np.mean(mid<100)))
