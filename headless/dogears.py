import sys
blends="blends" in sys.argv
frames=720 if blends else 480
split=360 if blends else 96
import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/*/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 if 'wild-dog' not in path:continue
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
 # Find the continuous skull component from the facial texture patch.
 seed=ids[np.argmin(np.linalg.norm(uv*2048-[768,1610],axis=1))]
 skull=set();todo=[seed]
 while todo:
  a=todo.pop()
  if a not in skull:
   skull.add(a);todo.extend(adj[a]-skull)
 near=np.array(sorted(skull))
 sf=ff[np.isin(ff[:,0],near)]
 sv=np.unique(sf);sf=np.searchsorted(sv,sf)
 assert len(sf)>60
 def posed_tree(vertices,triangles,pose):
  mat=(pose[j[ii[vertices]]]*w[ii[vertices]][:,:,None,None]).sum(1)
  pts=np.einsum('ij,ijk->ik',xyz[vertices],mat[:,:3,:])+mat[:,3,:]
  return BVHTree.FromPolygons(pts.tolist(),triangles.tolist(),all_triangles=True)
 torso=set();todo=[ids[0]]
 while todo:
  a=todo.pop()
  if a in torso:continue
  torso.add(a);todo.extend(adj[a]-torso)
 tv=np.array(sorted(torso))
 tf=np.searchsorted(tv,ff[np.isin(ff[:,0],tv)])
 assert len(tv)>300 and xyz[tv,0].min()<-.45
 previous=[]
 for side in [-1,1]:
  used=set();todo=[ids[np.argmax((w*(j==names.index('ear'+str(side)))).sum(1))]]
  while todo:
   a=todo.pop()
   if a in used:continue
   used.add(a);todo.extend(adj[a]-used)
  sel=np.array(sorted(used))
  faces=np.searchsorted(sel,ff[np.isin(ff[:,0],sel)])
  i=ii[sel];points=xyz[sel];weights=w[i];joints=j[i]
  hits=[];regions=[]
  counts=[];centers=[];contacts=[]
  collisions=[]
  for phase in range(frames):
   mats=(transforms[phase][joints]*weights[:,:,None,None]).sum(1)
   P=np.einsum('ij,ijk->ik',points,mats[:,:3,:])+mats[:,3,:]
   tree=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True)
   if side==-1: previous.append(P)
   else:
    other=BVHTree.FromPolygons(previous[phase].tolist(),opposite.tolist(),all_triangles=True)
    pairs=tree.overlap(other)
    if pairs:collisions.extend(points[faces[[a for a,b in pairs]]].mean(1))
   contacts.append(len(tree.overlap(posed_tree(sv,sf,transforms[phase]))))
   overlap=tree.overlap(posed_tree(tv,tf,transforms[phase]))
   # Neck extends into skull. Exclude the embedded root, and check
   # triangles entirely above the head for neck intrusion.
   overlap=[(a,b) for a,b in overlap if points[faces[a],1].min()>.93]
   hits.append(len(overlap))
   if overlap:regions.extend(points[faces[np.unique(np.array(overlap)[:,0])]].mean(1))
   pairs=np.array([(a,b) for a,b in tree.overlap(tree) if a<b and not set(faces[a]).intersection(faces[b])],int)
   counts.append(len(pairs))
   if len(pairs):centers.extend(points[faces[pairs[:,0]]].mean(1))
  print("torso",np.count_nonzero(hits[:split]),np.count_nonzero(hits[split:]),max(hits),np.round(np.percentile(regions,[0,50,100],axis=0),3) if regions else "clear")
  print("skull contacts",min(contacts),max(contacts))
  print(Path(path).stem,side,len(faces),sum(np.array(counts)>0),max(counts),np.round(np.percentile(centers,[0,50,100],axis=0),3) if centers else 'clear')
  if collisions:print("ear contacts",len(collisions),np.min(collisions,axis=0),np.max(collisions,axis=0))
  assert not collisions
  opposite=faces
  assert not any(hits) and not any(counts) and min(contacts)>0 and len(faces)>=180
