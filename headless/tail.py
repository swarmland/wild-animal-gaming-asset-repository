import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/tiger/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 from pathlib import Path
 j=arr(p['attributes']['JOINTS_0'],4); w=arr(p['attributes']['WEIGHTS_0'],4)
 names=[g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
 use=np.flatnonzero(np.array([name.startswith('tail') for name in names])[j[:,0]])
 use=np.sort(use[np.unique(v[use],axis=0,return_index=True)[1]])
 poses=np.fromfile('/private/tmp/'+Path(path).stem+'.pose','<f4').reshape(120,-1,4,3)
 print(path,len(use),v[use].min(0),v[use].max(0),np.unique(v[use,0]).size)
 X=v[use]; A=(poses[:,j[use]]*w[use][None,:,:,None,None]).sum(2)
 P=np.einsum('ij,tijk->tik',X,A[:,:,:3,:])+A[:,:,3,:]
 width=[16,11,7][int(Path(path).stem[-1])]
 C=P.reshape(len(P),-1,width,3).mean(2)
 rest=X.reshape(-1,width,3).mean(1)
 assert np.all(np.diff(rest[:,0])<0)
 for part in [C[:60],C[60:]]:
  stretch=np.linalg.norm(np.diff(part,axis=1),axis=2)/np.linalg.norm(np.diff(rest,axis=0),axis=1)
  print('length ratio',np.round(np.percentile(stretch,[0,5,95,100]),4),'tip range',part[:,-1].min(0),part[:,-1].max(0))
  assert stretch.min()>.97 and stretch.max()<1.032
