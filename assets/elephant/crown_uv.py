"""Shift only the interior UVs of the forehead and proximal trunk charts."""
import json
import numpy as np
import subprocess


def read(data):
    end = 20+int.from_bytes(data[12:16],'little')
    doc = json.loads(data[20:end])
    p = doc['meshes'][0]['primitives'][0]
    def array(index, width):
        acc = doc['accessors'][index]
        buf = doc['bufferViews'][acc['bufferView']]
        pos = end+8+buf.get('byteOffset',0)+acc.get('byteOffset',0)
        dtype = {5126:'<f4', 5123:'<u2', 5125:'<u4'}[acc['componentType']]
        return np.frombuffer(data,dtype,acc['count']*width,pos).reshape(-1,width)
    return (array(p['attributes']['POSITION'],3),
            array(p['attributes']['TEXCOORD_0'],2),
            array(p['indices'],1).reshape(-1,3))


def fade(a,b,x):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def shift(data):
    out = bytearray(data)
    v,uv,_ = read(out)
    x,y,z = v.astype(float).T
    u,w = (uv*[1536,1024]).T
    # Feather to zero at the orbital markings, crown boundary and trunk join.
    skull = (u>760)&(u<1112)&(w>=607)&(w<756)&(y>2.62)
    amount = skull*fade(1.38,1.72,x)*fade(2.02,1.88,x)*fade(.48,.26,abs(z))*fade(2.62,2.86,y)
    du = amount*(12.*np.sin(7.*z+.5)*np.cos(7.*x-12.)+3.*np.sin(15.*z+7.*x))
    dw = amount*fade(608.,656.,w)*8.*np.sin(9.*x+5.*z)
    # Break up the long straight grooves above the first trunk rings.
    bridge = (u>254)&(u<510)&(w>671)&(w<842)&(x>2.02)
    gain = bridge*fade(670.,715.,w)*fade(842.,766.,w)*fade(91.,41.,abs(u-383.))
    du += gain*4.*np.cos(.054*w+.032*u)
    dw += gain*(5.*np.sin((u-383.)*.049+.022*w)+2.*np.cos(.09*u-.021*w))
    uv[:] += np.stack([du/1536,dw/1024],axis=1)
    return bytes(out)


def prior(path):
    return subprocess.check_output(['git','show','6232220:assets/elephant/'+path.name],cwd=path.resolve().parent)


def replace_color(data, new=None):
    import struct
    end = 20+int.from_bytes(data[12:16],'little')
    doc = json.loads(data[20:end])
    binary = data[end+8:]
    b = doc['bufferViews'][doc['images'][0]['bufferView']]
    start = b['byteOffset']
    size = b['byteLength']
    if new is None:
        return binary[start:start+size]
    old_end = start+size+(-size)%4
    patch = new + bytes((-len(new))%4)
    binary = binary[:start]+patch+binary[old_end:]
    b['byteLength'] = len(new)
    for view in doc['bufferViews']:
        if view.get('byteOffset',0) >= old_end:
            view['byteOffset'] += start+len(patch)-old_end
    doc['buffers'][0]['byteLength'] = len(binary)
    meta = json.dumps(doc,separators=(',',':')).encode()
    meta += b' '*(-len(meta)%4)
    return struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(binary),len(meta),b'JSON')+meta+struct.pack('<I4s',len(binary),b'BIN\0')+binary


def before_crown(path, data):
    import hashlib
    old = prior(path)
    patch = replace_color(data)
    assert hashlib.sha256(patch).hexdigest() == ['13b444c91e1162e86e02e41c00c7a07996da0f1a1e2cf7cefeeb89a9e3116aaa', '0ac2c4b50eb69a80c45c6d4d8971d9c49ae2edd152b8d0ec9ae94816de31ca8a', '311d7b298446973d7e83d0042e763eea2b3a4f079db73e03cd81cb340b284d35'][int(path.stem[-1])]
    from walk_curl import curl
    from seat_tusks import seat
    from tail_swing import swing
    from shape_lobes import sculpt
    assert sculpt(swing(seat(curl(replace_color(shift(old),patch)))))==data
    return old
