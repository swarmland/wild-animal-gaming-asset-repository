STEP=1
import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/*/*.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 if 'tiger' not in path: continue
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
 import hashlib
 fn=Path('/private/tmp/prowlpose')/(Path(path).stem+'.pose')
 with fn.open('rb') as file:
  assert file.readline().decode().strip()==hashlib.sha256(d).hexdigest()
  poses=np.fromfile(file,'<f4').reshape(120,-1)
 delta=np.stack([arr(t['POSITION'],3) for t in p['targets']])
 curves=poses[:,:len(delta)]
 transforms=poses[:,len(delta):].reshape(120,-1,4,3)
 phase_counts=[]; coords=[]
 forward=any(x>.4 and y<.12 for x,y,z in points)
 print(Path(path).stem,len(faces),len(points),forward,points.min(0),points.max(0))
 for phase in [-1]+list(range(0,120,STEP)):
  if phase==-1:P=points
  else:
   mats=(transforms[phase][joints]*weights[:,:,None,None]).sum(1)
   deformed=points+np.einsum('i,ijk->jk',curves[phase],delta[:,i])
   P=np.einsum('ij,ijk->ik',deformed,mats[:,:3,:])+mats[:,3,:]
  bvh=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True)
  pairs=np.array([(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(faces[a]).intersection(faces[b])],int)
  phase_counts.append(len(pairs))
  if len(pairs):coords.extend(points[faces[pairs[:,0]]].mean(1))
 print('pairs',phase_counts[:15],max(phase_counts), 'rest coords',np.round(np.percentile(coords,[0,50,100],axis=0),3) if coords else '')
 assert not any(phase_counts)
