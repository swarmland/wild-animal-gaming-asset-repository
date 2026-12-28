import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/tiger/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 from mathutils.bvhtree import BVHTree
 from pathlib import Path
 j=arr(p['attributes']['JOINTS_0'],4); w=arr(p['attributes']['WEIGHTS_0'],4)
 xyz,ii,ids=np.unique(v,axis=0,return_index=True,return_inverse=True)
 ids=ids.reshape(-1)
 ff=ids[f]
 adj=[set() for _ in xyz]
 for a,b,c in ff:
  adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
 used=set();todo=[ids[0]]
 while todo:
  a=todo.pop()
  if a in used:continue
  used.add(a);todo.extend(adj[a]-used)
 selected=np.array(sorted(used))
 mask=np.isin(ff[:,0],selected)
 table=np.zeros(len(xyz),int);table[selected]=np.arange(len(selected))
 faces=table[ff[mask]]
 points=xyz[selected]
 i=ii[selected];weights=w[i];joints=j[i]
 transforms=np.fromfile('/private/tmp/'+Path(path).stem+'.pose','<f4').reshape(120,-1,4,3)
 assert transforms.shape[1]==len(g['skins'][0]['joints'])
 delta=np.stack([arr(t['POSITION'],3) for t in p['targets'][-2:]])
 assert np.max(abs(delta[:,v[:,1]<.61]))==0
 assert np.max(abs(delta-delta[:,ii[ids]]))<1.e-6
 print('peak y',delta[:,:,1].max(axis=1))
 curves=np.fromfile('/private/tmp/'+Path(path).stem+'.scap','<f4').reshape(120,2)
 assert np.max(curves[60:])==0 and np.min(np.max(curves[:60],axis=0))>.99
 names=[g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
 tail=np.flatnonzero(np.array([name.startswith('tail') for name in names])[j[ii,0]])
 tf=np.searchsorted(tail,ff[np.isin(ff[:,0],tail)])
 contacts=[]; crossings=[]; depth=[]
 for phase,pose in enumerate(transforms):
  def skin(index,verts):
   mats=(pose[j[index]]*w[index][:,:,None,None]).sum(1)
   return np.einsum('ij,ijk->ik',verts,mats[:,:3,:])+mats[:,3,:]
  T=skin(ii[tail],xyz[tail])
  P=skin(i,points+np.einsum('i,ijk->jk',curves[phase],delta[:,i]))
  tree=BVHTree.FromPolygons(T.tolist(),tf.tolist(),all_triangles=True)
  body=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True)
  hits=tree.overlap(body)
  contacts.append(len(hits))
  if hits:depth.append(xyz[tail[tf[[a for a,b in hits]]],0].min())
  crossings.append(sum(a<b and not set(tf[a]).intersection(tf[b]) for a,b in tree.overlap(tree)))
 print(path,min(contacts),max(contacts),min(depth,default=0),max(crossings),'detached',contacts.count(0))
 assert min(contacts)>0 and max(crossings)==0
