STEP=1
import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/*/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 species=path.split('/')[-2]
 stride,count={'elephant':(1.8,273),'wild-dog':(1.3,177),'tiger':(.96,289)}[species]
 phases=[0,200,200,0] if species=='wild-dog' else [0,200,100,300]
 j=arr(p['attributes']['JOINTS_0'],4); w=arr(p['attributes']['WEIGHTS_0'],4)
 names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 transforms=np.fromfile('/private/tmp/'+path.split('/')[-1][:-4]+'.pads','<f4').reshape(400,-1,4,3)
 for name,offset in zip(['fore-1foot','fore1foot','hind-1foot','hind1foot'],phases):
  mask=(j[:,0]==names.index(name))&(v[:,1]<.11)
  mat=np.roll(transforms,offset,axis=0)[:,j[mask]]
  M=(mat*w[mask][None,:,:,None,None]).sum(2)
  P=np.einsum('ij,tijk->tik',v[mask],M[:,:,:3,:])+M[:,:,3,:]
  h=P[:,:,1].min(1)*1000
  drift=P[:count,:,0]-P[0,:,0]+np.arange(count)[:,None]*stride/400
  print(path.split('/')[-1],name,mask.sum(),np.round([h.min(),h[:count].max(),h.max(),abs(drift[:,v[mask,1]<.005]).max()*1000],3))
