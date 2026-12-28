import sys
from pathlib import Path
import json,struct
for path in Path('natural/assets/tiger').glob('tiger-lod'+str(int(sys.argv[1]))+'.glb'):
    raw=path.read_bytes()
    end=20+int.from_bytes(raw[12:16],'little')
    g=json.loads(raw[20:end])
    old=raw[end+8:]
    images={a['bufferView']:Path('/private/tmp/tiger-belly-'+name+'.png').read_bytes() for a,name in zip(g['images'],('color',))}
    buf=bytearray()
    for i,b in enumerate(g['bufferViews']):
        start=b.get('byteOffset',0)
        part=images.get(i,old[start:start+b['byteLength']])
        b.update(byteOffset=len(buf),byteLength=len(part))
        buf.extend(part)
        buf.extend(bytes(-len(buf)%4))
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

