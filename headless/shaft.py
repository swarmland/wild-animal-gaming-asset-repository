import sys
blends="blends" in sys.argv
frames=720 if blends else 576
split=360 if blends else 192
import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/*/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 if 'elephant' not in path:continue
 from pathlib import Path
 j=arr(p['attributes']['JOINTS_0'],4); w=arr(p['attributes']['WEIGHTS_0'],4)
 names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 lod=int(Path(path).stem[-1])
 n=[40,28,20][lod]
 first=np.flatnonzero(j[:,0]==names.index('trunk11'))[0]
 rings=np.arange(first,first+n*(8*[9,5,2][lod]+1)).reshape(-1,n)
 transforms=np.fromfile('/private/tmp/'+Path(path).stem+'.earposes','<f4').reshape(frames,-1,4,3)
 X=v[rings].mean(1)
 print(path,X[0],X[-1])
 for subset in [transforms[:split],transforms[split:]]:
  points=[]
  for mat in subset:
   aff=(mat[j[rings]]*w[rings][:,:,:,None,None]).sum(2)
   points.append((np.einsum('nki,nkij->nkj',v[rings],aff[:,:,:3,:])+aff[:,:,3,:]).mean(1))
  ratio=np.linalg.norm(np.diff(points,axis=1),axis=2)/np.linalg.norm(np.diff(X,axis=0),axis=1)
  print(np.percentile(ratio,[0,5,95,100]),X[ratio.min(0).argmin()],X[ratio.max(0).argmax()])
  assert ratio.min()>.995 and ratio.max()<1.014
