"""Cylindrical coat mapping on the tiger's lower legs."""
from pathlib import Path
import os, subprocess
import numpy as np

def wrap(m,p,normals,faces,extra):
    n=m.n
    uv=list(m.uv)
    copies=[]
    samples={True:[],False:[]}
    for start,stop,side,front in m.sleeves:
        # Reserve the original boundary vertices for the paw and shoulder.
        # Each side has its own coat island, with the light field facing inward.
        sel=np.flatnonzero((faces.min(1)>=start)&(faces.max(1)<stop))
        assert len(sel)==2*(stop-start-n)
        cache={}
        rings=np.arange(start,stop).reshape(-1,n)
        angles=(side*np.arange(-n//2,n//2+1))%n
        sample=m.uv[rings[:,angles]]*2048
        samples[front].append(sample)
        for fi in sel:
            ids=faces[fi]
            offset=((ids-start)*side+n//2)%n
            if np.ptp(offset)>n//2:offset[offset==0]=n
            for j,(idx,k) in enumerate(zip(ids.copy(),offset)):
                row=(idx-start)//n
                t=row/(len(rings)-1)
                pair=((680+220*k/n)/2048,(270-150*t+(195 if side>0 else 0))/2048)
                if not front:
                    pair=((50+300*k/n+(350 if side>0 else 0))/2048,(860-300*t)/2048)
                if row in (0,len(rings)-1) or k==n:
                    if (idx,k) not in cache:
                        cache[idx,k]=len(uv)
                        uv.append(pair)
                        copies.append(idx)
                        m.j.append(m.j[idx])
                        m.w.append(m.w[idx])
                    ids[j]=cache[idx,k]
                else:
                    uv[idx]=pair
    from haunch import chart
    chart(m,faces,uv,copies,p)
    # Unroll by arc length so the rings close across the full circumference.
    first,last=m.tail_range
    width=m.n//2
    grid=np.arange(first,last).reshape(-1,width)
    centers=p[grid].mean(1)
    arc=np.r_[0.,np.linalg.norm(np.diff(centers,axis=0),axis=1).cumsum()]
    length=32+448*arc/arc[-1]
    cache={}
    for tri in faces[((faces>=first)&(faces<last)).all(1)]:
        assert (tri.max()-first)//width != (tri.min()-first)//width
    for row,indices in enumerate(grid):
        for j,idx in enumerate(indices):
            uv[idx]=np.array([500+112*j/width,length[row]])/2048
    selection=np.flatnonzero(((faces>=first)&(faces<last)).all(1))
    for fi in selection:
        tri=faces[fi]
        cols=(tri-first)%width
        if np.ptp(cols)<=width//2:continue
        for k in np.flatnonzero(cols==0):
            idx=tri[k]
            if idx not in cache:
                cache[idx]=len(uv)
                uv.append(np.array([612,length[(idx-first)//width]])/2048)
                copies.append(idx)
                m.j.append(m.j[idx])
                m.w.append(m.w[idx])
            tri[k]=cache[idx]
    # The end disks already have independent UVs from the cap pass.
    for i,idx in enumerate(extra):
        if first<=idx<last:
            row,j=divmod(idx-first,width)
            assert row in (0,len(grid)-1)
            a=2*np.pi*j/width
            uv[len(p)-len(extra)+i]=np.array([556+5*np.cos(a),length[row]+3*np.sin(a)])/2048
    m.uv=np.asarray(uv)
    extra.extend(copies)
    # Separate atlas strips permit exact color matching at the shoulder.
    np.array(samples[False],dtype='<f4').tofile('/private/tmp/tiger-hocks.bin')
    np.array(samples[True],dtype='<f4').tofile('/private/tmp/tiger-sleeves.bin')
    here=Path(__file__).resolve().parent
    godot=os.environ.get('GODOT','/Applications/Godot-4.7.2.app/Contents/MacOS/Godot')
    subprocess.run([godot,'--headless','--path',str(here),'--log-file','/private/tmp/foreleg.log','--script','res://sources/foreleg.gd','--',str(n)],check=True)
    assert 'forelegs baked' in Path('/private/tmp/foreleg.log').read_text()
    return np.vstack([p,p[copies]]),np.vstack([normals,normals[copies]])
