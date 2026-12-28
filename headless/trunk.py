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
 from mathutils.bvhtree import BVHTree
 from pathlib import Path
 j=arr(p['attributes']['JOINTS_0'],4); w=arr(p['attributes']['WEIGHTS_0'],4)
 names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 xyz,ii,ids=np.unique(v,axis=0,return_index=True,return_inverse=True)
 ids=ids.reshape(-1)
 ff=ids[f]
 adj=[set() for _ in xyz]
 for a,b,c in ff:
  adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
 transforms=np.fromfile('/private/tmp/'+Path(path).stem+('.earblend' if blends else '.earposes'),'<f4').reshape(frames,-1,4,3)
 # Find the continuous skull component from the base of the trunk.
 trunk=np.argmin(np.linalg.norm(xyz-[2.4,.28,0],axis=1))
 skull=set();todo=[trunk]
 while todo:
  a=todo.pop()
  if a not in skull:
   skull.add(a);todo.extend(adj[a]-skull)
 sel=np.array(sorted(skull))
 faces=np.searchsorted(sel,ff[np.isin(ff[:,0],sel)])
 tusks=set()
 for sign in (-1,1):
  todo=[np.argmin(np.linalg.norm(xyz-[2.849,1.47,sign*.506],axis=1))]
  while todo:
   a=todo.pop()
   if a not in tusks:
    tusks.add(a);todo.extend(adj[a]-tusks)
 ts=np.array(sorted(tusks))
 tf=np.searchsorted(ts,ff[np.isin(ff[:,0],ts)])
 weight=np.fromfile('/private/tmp/'+Path(path).stem+('.blendprobe' if blends else '.loopprobe'),'<f4')
 assert len(weight)==frames and .99<weight.max()<=1. and weight.min()>=0
 shape=g['meshes'][0]['extras']['targetNames'].index('Probe')
 delta=arr(p['targets'][shape]['POSITION'],3)[ii]
 def pose(verts,mat):
  aff=(mat[j[ii[verts]]]*w[ii[verts]][:,:,None,None]).sum(1)
  return np.einsum('ij,ijk->ik',xyz[verts]+weight[k]*delta[verts],aff[:,:3,:])+aff[:,3,:]
 hits=[];cross=[];coords=[];floor=[];regions=[]
 for k in range(frames):
  P=pose(sel,transforms[k]);T=pose(ts,transforms[k])
  tree=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True)
  ivory=BVHTree.FromPolygons(T.tolist(),tf.tolist(),all_triangles=True)
  overlaps=tree.overlap(ivory)
  cuts=[a for a,b in overlaps if np.min(xyz[sel[faces[a]],1])<1.72]
  hits.append(len(cuts));floor.append(P[:,1].min())
  pairs=[a for a,b in tree.overlap(tree) if a<b and not set(faces[a]).intersection(faces[b])]
  cross.append(len(pairs))
  if pairs:coords.extend(xyz[sel[faces[pairs]]].mean(1))
  if cuts:regions.extend(xyz[sel[faces[cuts]]].mean(1))
 print(path,len(faces),len(tf),min(floor),max(hits),max(cross),sum(np.array(cross)>0))
 for C in [coords,regions]:
  if C:print(np.percentile(C,[0,50,100],axis=0))
 assert not any(hits) and not any(cross) and min(floor)>0 and len(tf)>200 and len(faces)>1500
