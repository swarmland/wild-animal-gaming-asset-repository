STEP=1
import numpy as np,json,glob
for path in sorted(glob.glob('natural/assets/tiger/tiger-lod0.glb')):
 d=open(path,'rb').read();end=20+int.from_bytes(d[12:16],'little');g=json.loads(d[20:end])
 def arr(i,k):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5121:"u1",5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*k,end+8+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 p=g['meshes'][0]['primitives'][0];v=arr(p['attributes']['POSITION'],3);uv=arr(p['attributes']['TEXCOORD_0'],2);f=arr(p['indices'],1).reshape(-1,3)
 if 'tiger' not in path: continue
 print([(n.get('name'),n.get('translation')) for n in g['nodes']][:7])
 for clip in g['animations']:
  for ch in clip['channels']:
   t=ch['target']; name=g['nodes'][t['node']].get('name'); k=t['path']
   if name not in ['head','body']:continue
   i=clip['samplers'][ch['sampler']]['output']
   a=arr(i,3 if k=='translation' else 4)
   print(clip['name'],name,k,i,len(a),a.min(0),a.max(0))
 print(g['accessors'][46],g['meshes'][0]['extras']['targetNames'])
 print([c for c in g['animations'][1]['samplers'] if c['output']==46])
