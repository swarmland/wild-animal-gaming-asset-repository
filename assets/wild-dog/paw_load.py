"""Animate weight transfer across diagonal pairs without shifting planted pads."""
from check_hock import Leg, Path, json, subprocess, np
import struct
import sys


def original(path):
    return subprocess.check_output(['git','show','0547ad6:assets/wild-dog/'+path.name],
                                   cwd=path.resolve().parent)


def deform(data):
    m=Leg(data)
    end=20+int.from_bytes(data[12:16],'little')
    g=json.loads(data[20:end])
    mesh=g['meshes'][0]
    p=mesh['primitives'][0]
    joint=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    views=g['bufferViews']
    access=g['accessors']
    content=[data[end+8+b.get('byteOffset',0):end+8+b.get('byteOffset',0)+b['byteLength']] for b in views]
    def add(array):
        view=len(views)
        content.append(array.tobytes())
        views.append(dict(buffer=0,target=34962))
        access.append(dict(bufferView=view,componentType=5126,count=len(array),type='VEC3',
                           min=array.min(0).tolist(),max=array.max(0).tolist()))
        return len(access)-1
    for k,pair in enumerate([('fore-1foot','hind1foot'),('fore1foot','hind-1foot')]):
        ids=np.flatnonzero(np.isin(m.j[:,0],[joint.index(j) for j in pair])&
                           (m.v[:,1]>.006)&(m.v[:,1]<.068))
        x,y,z=m.v[ids].astype(float).T
        # Smoothly return to zero at both the pad and the wrist. The
        # displacements and their first derivatives vanish at both ends.
        t=(y-.006)*np.pi/.062
        arch=np.sin(t)**2
        derivative=np.sin(2*t)*np.pi/.062
        # The widest part of each toe is below the knuckle.
        side=np.where(y<.024,.018,-.044)
        q=1+(y-.024)/side
        width=q*q*(3-2*q)
        dw=6*q*(1-q)/side
        depth=np.where(x>0,.0039,.0032)
        expansion=np.where(x>0,.078,.067)
        lateral=expansion*(z-np.sign(z)*.0944)
        dp=np.zeros_like(m.v)
        dp[ids,1]=-depth*arch
        dp[ids,2]=lateral*width
        # Transform normals with the inverse transpose of the same warp.
        n=m.n[ids].astype(float)
        n[:,2]/=1+expansion*width
        n[:,1]=(n[:,1]-lateral*dw*n[:,2])/(1-depth*derivative)
        dn=np.zeros_like(m.n)
        dn[ids]=n/np.linalg.norm(n,axis=1,keepdims=True)-m.n[ids]
        p['targets'].append(dict(POSITION=add(dp),NORMAL=add(dn)))
        mesh['extras']['targetNames'].append('LoadDiagonal'+str(k+1))
        mesh['weights'].append(0.)
    for clip in g['animations']:
        channel,=[c for c in clip['channels'] if c['target']['path']=='weights']
        s=clip['samplers'][channel['sampler']]
        assert s['interpolation']=='LINEAR'
        a=access[s['output']]
        i=a['bufferView']
        times=np.frombuffer(content[access[s['input']]['bufferView']],'<f4')
        w=np.frombuffer(content[i],'<f4').reshape(len(times),-1)
        assert w.shape[1]==len(m.morph)
        if clip['name']=='Trot':
            phase=(times.astype(float)[:,None]/times[-1]+[0.,.5])%1.
            load=np.sin(np.pi*np.minimum(phase/.44,1.))**2
            load[phase>=.44]=0
            load[-1]=load[0]
        else:
            assert clip['name']=='Listen'
            load=np.full((len(times),2),.44)
        weights=np.column_stack((w,load)).astype('<f4')
        content[i]=weights.tobytes()
        a.update(count=weights.size,min=[float(weights.min())],max=[float(weights.max())])
    body=bytearray()
    for view,block in zip(views,content):
        view.update(byteOffset=len(body),byteLength=len(block))
        body.extend(block)
        body.extend(bytes(-len(body)%4))
    g['buffers'][0]['byteLength']=len(body)
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    size=28+len(header)+len(body)
    return struct.pack('<4sIII4s',b'glTF',2,size,len(header),b'JSON')+header+struct.pack('<I4s',len(body),b'BIN\0')+body


def before_load(path,data):
    old=original(path)
    from groom_throat import before_groom
    assert deform(old)==before_groom(path,data)
    return old


if __name__=='__main__':
    for path in sorted(Path(__file__).parent.glob('wild-dog-lod?.glb')):
        old=original(path)
        from groom_throat import groom
        new=groom(bytearray(deform(old)),int(path.stem[-1]))
        from brush_rake import rake
        new=rake(new,int(path.stem[-1]))
        if sys.argv[1:]==['--write']:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert new==path.read_bytes()
        print(path.name,'verified diagonal loads',len(new))
