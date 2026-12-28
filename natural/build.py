from pathlib import Path
import json,struct,math,os,subprocess
import numpy as np
from math import sin,cos,pi

here=Path(__file__).parent
def smooth(rows,steps):
    v=np.array(rows,dtype=float)
    if steps==1:return v
    result=[]
    for i in range(len(v)-1):
        a,b,c,d=v[max(i-1,0)],v[i],v[i+1],v[min(len(v)-1,i+2)]
        for t in np.arange(steps)/steps:
            result.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))))
    return [*result,v[-1]]

class Model:
    def __init__(self,name,lod):
        self.name=name
        self.lod=lod
        self.n=[32,22,14][lod]
        self.steps=[3,2,1][lod]
        self.tufts=[];self.fur=[];self.panels=[];self.p=[];self.uv=[];self.faces=[];self.j=[];self.w=[]
        self.file=name+'-lod'+str(lod)+'.glb'
        raw=(here.parent/'field/assets'/name/self.file).read_bytes()
        end=20+int.from_bytes(raw[12:16],'little')
        self.g=json.loads(raw[20:end])
        self.buf=bytearray(raw[end+8:])
        self.bones=[self.g['nodes'][i]['name'] for i in self.g['skins'][0]['joints']]
    def vertex(self,p,uv,bones):
        self.p.append(p)
        self.uv.append((uv[0]/1536,uv[1]/1024))
        if isinstance(bones,str):bones={bones:1}
        self.j.append([self.bones.index(k) for k in bones]+[0]*(4-len(bones)))
        self.w.append(list(bones.values())+[0]*(4-len(bones)))
    def loft(self,rows,section,reverse=False,n=None,steps=None):
        n=n or self.n
        first=len(self.p)
        for k,row in enumerate(smooth(rows,steps or self.steps)):
            for j in range(n):
                a=2*pi*j/n
                self.vertex(*section(row,cos(a),sin(a)))
                if k:
                    i=first+(k-1)*n+j;u=first+(k-1)*n+(j+1)%n
                    self.faces.extend([(i,u,i+n),(u,u+n,i+n)])
        last=len(self.p)-n
        for j in range(1,n-1):
            self.faces.extend([(first,first+j+1,first+j),(last,last+j,last+j+1)])
        if reverse:
            count=(k*n+n-2)*2
            self.faces[-count:]=[(a,c,b) for a,b,c in self.faces[-count:]]
    def line(self,points,width,bone,uv):
        def cross(r,c,s):
            x,y,z,radius=r
            return (x+radius*c,y+radius*s,z),(uv[0]+c,uv[1]+s),bone
        self.loft([(*p,width*(1-.92*i/(len(points)-1))) for i,p in enumerate(points)],cross,points[-1][2]<points[0][2],n=5,steps=1)
    def articulate_tail(self):
        """Add a delayed bend along the existing tail, retaining the root's animation."""
        g=self.g
        skin=g['skins'][0]
        source=skin['inverseBindMatrices']
        old=g['accessors'][source]
        start=g['bufferViews'][old['bufferView']]['byteOffset']
        bind=np.frombuffer(self.buf,dtype='<f4',offset=start,count=old['count']*16).reshape(-1,4,4).copy()
        root=self.bones.index('tail')
        parent=skin['joints'][root]
        origin=-bind[root,3,:3]
        anchors={
            'elephant':[(-2.138,1.68),(-2.159,1.35),(-2.126,1.06),(-2.13,.84),(-2.133,.67)],
            'tiger':[(-.853,.827),(-1.011,.658),(-1.207,.544),(-1.411,.483),(-1.557,.483)],
            'wild-dog':[(-.633,.65),(-.75,.616),(-.89,.606),(-1.014,.588)]
        }[self.name]
        def stream(values,kind):
            data=np.asarray(values,dtype='<f4').tobytes()
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(data)))
            self.buf.extend(data)
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(values),type=kind))
            return len(g['accessors'])-1
        if self.name=='wild-dog':
            # Allow ipsilateral paws to pass during the aerial phase while
            # keeping the same stride, foot speed and diagonal timing.
            shifts=np.array([.018 if n.startswith('fore') else -.018 if n.startswith('hind') else 0. for n in self.bones])
            bind[:,3,0]-=shifts
            for i,(bones,weights) in enumerate(zip(self.j,self.w)):
                dx=np.dot(shifts[bones],weights)
                if dx:self.p[i]=np.asarray(self.p[i])+[dx,0,0]
            def shifted(index,shift):
                a=g['accessors'][index]
                v=g['bufferViews'][a['bufferView']]
                start=v.get('byteOffset',0)+a.get('byteOffset',0)
                data=np.frombuffer(self.buf,dtype='<f4',offset=start,count=3*a['count']).reshape(-1,3).copy()
                data[:,0]+=shift
                return stream(data,'VEC3')
            for name in ('fore1','fore-1','hind1','hind-1'):
                i=self.bones.index(name)
                node=skin['joints'][i]
                g['nodes'][node]['translation'][0]+=float(shifts[i])
                for clip in g['animations']:
                    target=next(c for c in clip['channels'] if c['target']==dict(node=node,path='translation'))
                    s=clip['samplers'][target['sampler']]
                    target['sampler']=len(clip['samplers'])
                    clip['samplers'].append(dict(s,output=shifted(s['output'],shifts[i])))
        chain=[root]
        matrices=list(bind)
        elephant=self.name=='elephant'
        distances=[-origin[2 if elephant else 0]]
        for i,(x,y) in enumerate(anchors,1):
            node=len(g['nodes'])
            pos=np.array([x,0.,y])
            g['nodes'][parent].setdefault('children',[]).append(node)
            g['nodes'].append(dict(name=f'tail_{i:02}',translation=(pos-origin).tolist()))
            chain.append(len(skin['joints']))
            skin['joints'].append(node)
            mat=bind[root].copy()
            mat[3,:3]=-pos
            matrices.append(mat)
            distances.append(-y if elephant else -x)
            origin=pos
            parent=node
            for clip in g['animations']:
                samplers=clip['samplers']
                timing=max((s['input'] for s in samplers),key=lambda k:g['accessors'][k]['count'])
                count=g['accessors'][timing]['count']
                t=np.linspace(0,2*pi,count)
                moving=clip['name'] in ['Walk','Stalk','Trot']
                phase=t-.71*i
                pitch=.11*np.sin(phase*2) if moving else .14*np.sin(phase)
                sweep=.10*np.cos(phase)
                if self.name=='tiger' and not moving:
                    pitch+=.28*np.exp(-3*(1-np.cos(t-3.4-.21*i)))*(i/5)**2
                if elephant:
                    pitch*=.44
                    sweep*=.86
                    if not moving:
                        # A short outward flick rolls down the shaft into the brush.
                        flick=t-3.4-.21*i
                        sweep+=(.22*np.exp(-7*(1-np.cos(flick)))-.12*np.exp(-9*(1-np.cos(flick-.65))))*(i/5)**2
                # Local Y bends in the sagittal plane, local X swings a hanging tail.
                axis=pitch*.5
                other=sweep*.5
                a=np.sin(other)*np.cos(axis)
                b=np.cos(other)*np.sin(axis)
                c=np.sin(other)*np.sin(axis)
                w=np.cos(other)*np.cos(axis)
                q=np.column_stack((a,b,c,w) if elephant else (-c,b,a,w))
                q[-1]=q[0]
                clip['channels'].append(dict(sampler=len(samplers),target=dict(node=node,path='rotation')))
                samplers.append(dict(input=timing,output=stream(q,'VEC4'),interpolation='LINEAR'))
        if elephant:
            # Bring the lower trunk pivots onto the centerline of the new shaft.
            # Rebase both translation tracks and bind matrices in Z-up space.
            prev=0.
            for k,x in enumerate([2.342,2.342,2.311,2.301,2.296,2.300],6):
                b=self.bones.index('trunk'+str(k))
                node=skin['joints'][b]
                shift=x+float(bind[b,3,0])
                matrices[b][3,0]=-x
                g['nodes'][node]['translation'][0]+=shift-prev
                for clip in g['animations']:
                    track=next(c for c in clip['channels'] if c['target']==dict(node=node,path='translation'))
                    sam=clip['samplers'][track['sampler']]
                    acc=g['accessors'][sam['output']]
                    offset=g['bufferViews'][acc['bufferView']].get('byteOffset',0)+acc.get('byteOffset',0)
                    data=np.frombuffer(self.buf,'<f4',3*acc['count'],offset).reshape(-1,3).copy()
                    data[:,0]+=shift-prev
                    track['sampler']=len(clip['samplers'])
                    clip['samplers'].append(dict(sam,output=stream(data,'VEC3')))
                prev=shift
            # Ear joints are Z-up in bind space. Give each flexible margin
            # its own delayed sweep and keep the inner fold off the shoulder.
            for side in (-1,1):
                root=self.bones.index('ear'+str(side))
                parent=skin['joints'][root]
                node=len(g['nodes'])
                pivot=np.array([1.04,.925*side,2.59])
                g['nodes'][parent].setdefault('children',[]).append(node)
                g['nodes'].append(dict(name='pinna'+str(side),translation=(pivot+bind[root,3,:3]).tolist()))
                edge=len(skin['joints'])
                skin['joints'].append(node)
                mat=bind[root].copy()
                mat[3,:3]=-pivot
                matrices.append(mat)
                for i,joints in enumerate(self.j):
                    if joints[1]!=root:continue
                    x,y,z=self.p[i]
                    t=min(1.,max(0.,(np.hypot(x-1.56,abs(z)-.48)-.36)/.96))
                    amount=self.w[i][1]*t*t*(3-2*t)
                    joints[2]=edge
                    self.w[i][1]-=amount
                    self.w[i][2]=amount
                for clip in g['animations']:
                    channels=clip['channels']
                    track=next(c for c in channels if c['target']==dict(node=parent,path='rotation'))
                    samplers=clip['samplers']
                    timing=samplers[track['sampler']]['input']
                    t=np.linspace(0,2*pi,g['accessors'][timing]['count'])-.085*side
                    fan=clip['name']=='EarFan'
                    base=(-.18+.235*np.sin(t)+.023*np.sin(2*t+.5) if fan else -.051+.077*np.sin(t))
                    tip=(.155*np.sin(t-1.03)+.033*np.sin(2*t-2.) if fan else .052*np.sin(t-1.1))
                    for channel,angle in [(track,base),({'target':dict(node=node,path='rotation')},tip)]:
                        q=np.zeros((len(t),4))
                        q[:,2]=side*np.sin(angle*.5)
                        q[:,3]=np.cos(angle*.5)
                        q[-1]=q[0]
                        if channel is track:
                            # Keep other channels intact if the source reused this sampler.
                            if sum(c['sampler']==track['sampler'] for c in channels)==1:
                                samplers[track['sampler']]['output']=stream(q,'VEC4')
                                continue
                        else:
                            channels.append(channel)
                        channel['sampler']=len(samplers)
                        samplers.append(dict(input=timing,output=stream(q,'VEC4'),interpolation='LINEAR'))
        skin['inverseBindMatrices']=stream(matrices,'MAT4')
        if elephant:
            distances=[(a+b)*.5 for a,b in zip(distances,distances[1:])]+[-.565]
        else:
            # Center each influence between its pivot and the next pivot.
            # A ring at a joint shares both adjacent segments' rotations.
            distances=[(a+b)*.5 for a,b in zip(distances,distances[1:])]+[1.625 if self.name=="tiger" else 1.084]
        for i,indices in enumerate(self.j):
            if indices[0]!=chain[0]:continue
            depth=-self.p[i][1 if elephant else 0]
            f=np.interp(depth,distances,range(len(chain)))
            lower=min(int(f),len(chain)-2)
            weight=f-lower
            self.j[i]=[chain[lower],chain[lower+1],0,0]
            self.w[i]=[1-weight,weight,0,0]

    def eyelids(self):
        """Fit a pair of folded lids to the actual triangulated eye sockets."""
        elephant=self.name=='elephant'
        dog=self.name=='wild-dog'
        lo,hi=self.eye_surface
        faces=np.asarray([f for f in self.faces if min(f)>=lo and max(f)<hi])
        geometry=np.asarray(self.p)[faces]
        self.closed={}
        self.optical={}
        self.gaze={}
        for side in [-1,1]:
            if elephant:
                out=np.array([.50,0,.8660254*side])
                origin=np.array([1.882,2.556,.557*side])
                width,height=.058,.039
                tex=(847,289)
            else:
                out=np.array([1.,0.,0.])
                origin=np.array([.73,.837,.0778*side] if dog else [1.,1.111,.084*side])
                width,height=(.026,.0165) if dog else (.030,.017)
                tex=(402,771) if dog else (307,658)
            across=np.cross(out,[0,1,0])
            local=(geometry-origin)@np.stack([across,[0,1,0],out],axis=1)
            local=local[(abs(local[:,:,0]).min(1)<width*2)&(abs(local[:,:,1]).min(1)<height*3)]
            a,b,c=local.transpose(1,0,2)
            b=b-a;c=c-a
            det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
            det[abs(det)<1e-14]=np.nan
            def depth(u,v):
                du=u-a[:,0];dv=v-a[:,1]
                t=(du*c[:,1]-dv*c[:,0])/det
                s=(dv*b[:,0]-du*b[:,1])/det
                valid=(t>=-1e-5)&(s>=-1e-5)&(t+s<=1.00001)
                return (a[:,2]+t*b[:,2]+s*c[:,2])[valid].max()
            if elephant:
                # Fit a single cornea to the cheek plane at this detail level.
                apex=depth(0,0)+.011
                radius=.039
                def cornea(row,c,s):
                    r,back=row
                    u=radius*c*r
                    v=.024*r*s+side*u*.11-.002
                    z=apex-.11*side*u-.09*v-.010*r*r-.005*r**8-.029*back
                    point=origin+across*u+out*z+[0,v,0]
                    return point,(122+u*1710+side*2,74-v*1540),'head'
                rings=[.035,.18,.33,.48,.61,.74,.85,.94,1.,.92,.05]
                first=len(self.p)
                self.loft([(r,float(i>=9)) for i,r in enumerate(rings)],cornea,n=24,steps=1)
                for i in range(first,first+9*24):
                    rel=self.p[i]-origin
                    n=out+across*(.11*side+np.dot(rel,across)/.049)+[0,rel[1]/.035,0]
                    self.optical[i]=n/np.linalg.norm(n)
            else:
                # A closed corneal shell with a convex front and a buried back.
                radius=.019 if dog else .021
                height_eye=.0116 if dog else .0127
                apex=depth(0,0)+.014
                rings=[[.035,.26,.49,.67,.81,.93,1.,.92,.05],
                       [.05,.38,.68,.9,1.,.91,.05],
                       [.06,.69,1.,.93,.06]][self.lod]
                def lens(row,c,s):
                    r,back=row
                    u=radius*c*r
                    v=height_eye*s*r+side*u*.135-.0016
                    x=apex-.78*side*u-.31*v-.006*r*r-.004*r**8-.023*back
                    return origin+[x,v,u],(110+82*(u/radius-.125*side),73-64*(v-.0005)/radius),'head'
                first=len(self.p)
                self.loft([(r,float(i>=len(rings)-2)) for i,r in enumerate(rings)],lens,n=[28,18,10 if dog else 16][self.lod],steps=1)
                for i in range(first,len(self.p)):
                    if i-first < (len(rings)-2)*[28,18,10 if dog else 16][self.lod]:
                        _,v,u=self.p[i]-origin
                        n=np.array([1.,.07+v/.012,.70*side+u/.014])
                        self.optical[i]=n/np.linalg.norm(n)
                        # Slide the iris across the convex surface, pinning the rim.
                        self.gaze[i]={}
                        r2=(u/radius)**2+((v-side*u*.135+.0016)/height_eye)**2
                        envelope=np.clip((1.-r2)/.75,0.,1.)
                        for sign in [-1,1]:
                            dz=sign*.0025*envelope
                            dy=side*dz*.135
                            q=r2+(2*u+dz)*dz/radius**2
                            dx=-.78*side*dz-.31*dy-.006*(q-r2)-.004*(q**4-r2**4)
                            normal=n+[0,dy/.012,dz/.014]
                            self.gaze[i][sign]=([dx,dy,dz],normal/np.linalg.norm(normal)-self.optical[i])
            # Closed thin shells with a narrow margin tucked into the brow.
            steps=[22,14,12 if self.name=="tiger" else 10][self.lod]
            for top in [True,False]:
                first=len(self.p)
                rings=[(0.,0.),(.27,0.),(.57,0.),(.83,0.),(1.,0.),(.99,1.),(.65,1.),(.3,1.),(.01,1.)]
                for j in range(steps+1):
                    t=(j/steps*2-1)*.998
                    u=t*width
                    # Keep the corner just beyond the opening on coarser rings.
                    if elephant and self.lod and abs(j-steps//2)==(4 if self.lod==1 else 3):
                        u=math.copysign(.0365,t)
                    if not elephant:
                        # Place a margin vertex at the corner on every detail mesh.
                        # The next vertex continues into the surrounding skin.
                        column=abs(j-steps//2)
                        end=[8 if dog else 7,5,4][self.lod]
                        if column==end:
                            u=math.copysign(.935*radius,t)
                        elif column==end-1 and self.lod==2:
                            u=math.copysign(.715*radius,t)
                    h=height*math.sqrt(1-t*t)
                    line=.004*side*t-.07*h if elephant else side*t*(.004 if dog else .005)-.11*h
                    for i,(f,back) in enumerate(rings):
                        def pose(closed):
                            edge=((.48 if elephant else .66) if top else (-.36 if elephant else -.54)) if not closed else (-.09 if top else -.06)
                            if elephant:
                                if closed:edge=.103 if top else .218
                                # Narrow the opening at each canthus while the outer
                                # lid follows the full width of the socket.
                                taper=max(.001,1-(u/.0354)**2)**.83
                                y=line+h*(1-f)*(1.48 if top else -1.33)+f*height*taper*edge
                            else:
                                # The margins meet at the canthi before disappearing
                                # into the socket. Follow the same tilt as the lens.
                                u2=(u/radius)**2
                                taper=max(.001,1.-u2/.93**2)**.79
                                mid=.135*side*u-.0016
                                opening=height*edge*taper
                                y=mid+h*(1-f)*(1.48 if top else -1.33)+f*opening
                            z=depth(u,y)
                            if elephant:
                                r=u/radius
                                arch=apex-.11*side*u-.09*y-.010*r*r-.005*r**8
                                # Seat the rim on the cheek beyond the lens rather than
                                # dropping the edge through the skull at the corners.
                                corner=math.exp(-((abs(r)-.92)/.235)**2)
                                z=max(z+.001,arch+.003-.042*(1-f)**2)
                                z+=.0029*corner*f*f
                                z+=.0014*math.sin(10*f)*(1-t*t)-.026*back-.005*t**4-.009*(1-f)**4
                                if closed:
                                    # Keep the lower lid over the convex surface
                                    # between the rim and the crease as it rises.
                                    arch_lift=.0019*f*f if top else .001*f*f+.0016*sin(pi*f)**2
                                    z+=arch_lift*(1-t*t)
                            else:
                                # Eyelids travel over the cornea, which remains stationary.
                                # Approximate the spherical section at this height,
                                # retaining clearance through linear blink blends.
                                r2=u2+((y-mid)/height_eye)**2
                                arch=apex-.78*side*u-.31*y-.006*r2-.004*r2**4
                                loft=.0024+.0014*(1-f)+(.0012 if closed else 0.)
                                # Keep the outer ends of the margins above the cheek
                                # until they meet, including during a blink.
                                lip=math.exp(-((abs(u/radius)-.94)/.17)**2)
                                z=max(z-.00065,arch+loft)+(.00125 if side*u>0 else .00055)*lip*f*f
                                z-=.014*back+.0035*t**6+.002*(1-f)**3
                                # Blend the outer crease into the actual cheek plane.
                                outer=max(0.,1.-f/.59)**2
                                z=(1.-outer)*z+outer*(depth(u,y)-.0016-.014*back)
                            return origin+across*u+np.array([0,y,0])+out*z
                        self.closed[len(self.p)]=pose(True)
                        if elephant:
                            uv=(122+t*103,140+f*36+back*.5)
                        else:
                            uv=(110+84*t,139+f*27+back*.4)
                        self.vertex(pose(False),uv,'head')
                n=len(rings)
                for j in range(steps):
                    for i in range(n):
                        x=first+j*n+i;y=first+j*n+(i+1)%n
                        self.faces.extend([(x,y,x+n),(y,y+n,x+n)])
                last=first+steps*n
                for i in range(1,n-1):
                    self.faces.extend([(first,first+i+1,first+i),(last,last+i,last+i+1)])
                if top:
                    count=(steps*n+n-2)*2
                    self.faces[-count:]=[(x,z,y) for x,y,z in self.faces[-count:]]

                if self.lod<2:
                    # Eyelid hairs grow in staggered rows behind the free edge.
                    # Anchor to actual lid triangles in both blink poses.
                    rng=np.random.default_rng(487+side+19*int(top))
                    count=([66,24] if top else [38,14])[self.lod]
                    if not elephant:
                        count=([106,42] if top else [82,32])[self.lod]
                    sign=1 if top else -1
                    up=np.array([0.,1.,0.])
                    for k in range(count):
                        t=.66*(2*(k+rng.random())/count-1)
                        col=(t+1)*steps/2
                        j=int(col)
                        x=col-j
                        row=rng.uniform(2.15,3.70)
                        if not elephant:
                            row=rng.uniform(1.62,3.28)
                        base_idx=first+j*n+int(row)
                        y=row-int(row)
                        if x+y<=1:
                            idx=[base_idx,base_idx+n,base_idx+1]
                            bc=np.array([1.-x-y,x,y])
                        else:
                            idx=[base_idx+n+1,base_idx+1,base_idx+n]
                            bc=np.array([x+y-1,1.-x,1.-y])
                        opened=bc@np.asarray([self.p[i] for i in idx])
                        shut=bc@np.asarray([self.closed[i] for i in idx])
                        length=rng.uniform(.010,.023)*(.99-.72*t*t)*(.68 if not top else 1.)
                        hair_radius=rng.uniform(.00031,.00056)*(1+.51*self.lod)
                        drift=t*.86+rng.uniform(-.19,.19)
                        arch=rng.uniform(.04,.31)
                        if not elephant:
                            length=rng.uniform(.0022,.0052)*(1. if top else .79)
                            hair_radius=rng.uniform(.000085,.000164)*(1+.58*self.lod)
                            drift=.56*t+side*rng.uniform(.28,.96)
                            arch=rng.uniform(.36,1.15)
                        root=len(self.p)
                        for ring,f in enumerate([0.,.51,1.]):
                            for corner in range(1 if ring==2 else 3):
                                angle=-corner*2*pi/3
                                cross=hair_radius*[1.,.62,0.][ring]*(across*cos(angle)+up*sin(angle))
                                def bristle(center,blink):
                                    curl=sign*(arch+.32*f-.39*blink)
                                    ray=out+across*drift+up*curl
                                    # Keep the first segment straddling the attachment
                                    # triangle even when the lid rotates under it.
                                    if not elephant and ring<2:
                                        return center+(-.00026 if ring==0 else .00052)*out+cross
                                    inset=.0013 if elephant else .00018
                                    return center-inset*out+f*length*ray/np.linalg.norm(ray)+cross
                                self.closed[len(self.p)]=bristle(shut,1.)
                                uv=(12+cos(angle)*(1-f),102.+f*19+sin(angle)*(1-f))
                                if not elephant:
                                    uv=(9+cos(angle)*(1-f),142.+f*16+sin(angle)*(1-f))
                                self.vertex(bristle(opened,0.),uv,'head')
                        self.faces.append((root,root+2,root+1))
                        for j in range(3):
                            base_idx=root+j;next_idx=root+(j+1)%3
                            self.faces.extend([(base_idx,next_idx,base_idx+3),(next_idx,next_idx+3,base_idx+3),(base_idx+3,next_idx+3,root+6)])

    def settle_feet(self):
        """Fit each sole to the ground and add swing-only ankle flexion."""
        feet=['fore-1foot','fore1foot','hind-1foot','hind1foot']
        duty,down,up={'elephant':(.68,8.,4.),'tiger':(.72,25.,9.),'wild-dog':(.44,32.,12.)}[self.name]
        phases=[0.,.5,.5,0.] if self.name=='wild-dog' else [0.,.5,.25,.75]
        for foot in feet:
            joint=self.bones.index(foot)
            ids=[i for i,j in enumerate(self.j) if j[0]==joint and self.w[i][0]>.999]
            baseline=min(self.p[i][1] for i in ids)
            for i in ids:
                x,y,z=self.p[i]
                fade=min(1.,max(0.,(baseline*11-y)/(baseline*8)))
                self.p[i]=(x,y-(baseline-.00085)*fade,z)
        g=self.g
        def read(index,dims):
            item=g['accessors'][index]
            view=g['bufferViews'][item['bufferView']]
            offset=view.get('byteOffset',0)+item.get('byteOffset',0)
            return np.frombuffer(self.buf,dtype='<f4',offset=offset,count=item['count']*dims).reshape(-1,dims).astype(float)
        for clip in g['animations']:
            if clip['name'] not in ('Walk','Stalk','Trot'):continue
            for channel in clip['channels']:
                target=channel['target']
                foot=g['nodes'][target['node']]['name']
                if foot not in feet or target['path']!='rotation':continue
                sampler=clip['samplers'][channel['sampler']]
                time=read(sampler['input'],1).ravel()
                q=read(sampler['output'],4)
                phase=(time/time[-1]+phases[feet.index(foot)])%1.
                swing=np.clip((phase-duty)/(1-duty),0.,1.)
                def arc(lo,hi):
                    return np.sin(pi*np.clip((swing-lo)/(hi-lo),0.,1.))**2
                pitch=np.radians(down*arc(.05,.67)-up*arc(.58,.98))
                if foot.startswith('hind'):pitch*=.78
                # Foot-local Y is the left-right hinge after conversion from Z-up.
                sn,cs=np.sin(pitch*.5),np.cos(pitch*.5)
                x,y,z,w=q.T
                result=np.column_stack((x*cs-z*sn,y*cs+w*sn,z*cs+x*sn,w*cs-y*sn))
                result/=np.linalg.norm(result,axis=1)[:,None]
                result[-1]=result[0]
                data=result.astype('<f4').tobytes()
                g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(data)))
                self.buf.extend(data)
                g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(time),type='VEC4'))
                channel['sampler']=len(clip['samplers'])
                clip['samplers'].append(dict(sampler,output=len(g['accessors'])-1))

    def head_motion(self,clip,attribute):
        """Author species-specific attention and derive periodic inertial follow-through."""
        g=self.g
        dog=self.name=='wild-dog'
        def channel(name,path):
            node=g['skins'][0]['joints'][self.bones.index(name)]
            return next(c for c in clip['channels'] if c['target']==dict(node=node,path=path))
        def track(c,key='output'):
            a=g['accessors'][clip['samplers'][c['sampler']][key]]
            view=g['bufferViews'][a['bufferView']]
            off=view.get('byteOffset',0)+a.get('byteOffset',0)
            size={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
            return np.frombuffer(self.buf,dtype='<f4',count=a['count']*size,offset=off).astype(float).reshape(-1,size)
        rotation=channel('head','rotation')
        time=track(rotation,'input').ravel()
        dt=time[-1]/(len(time)-1)
        assert np.allclose(np.diff(time),dt,atol=1e-6)
        yaw=2*np.arctan2(track(rotation)[:,2],track(rotation)[:,3])
        pitch=np.zeros_like(yaw)
        if clip['name'] in ['Listen','LookAround']:
            def ramp(start,end):
                t=np.clip((time-start)/(end-start),0,1)
                return t**3*(10-15*t+6*t*t)
            if dog:
                yaw=.285*(ramp(.08,.59)-ramp(1.29,1.96))-.137*(ramp(1.42,1.94)-ramp(2.42,3.16))
                roll=.152*(ramp(.31,.94)-ramp(1.39,1.95))-.044*(ramp(1.64,2.15)-ramp(2.46,3.1))
                pitch=-.064*(ramp(.12,.63)-ramp(1.3,1.91))+.032*(ramp(1.60,2.17)-ramp(2.48,3.18))
            else:
                yaw=.192*(ramp(.02,.91)-ramp(1.18,2.35))-.238*(ramp(1.25,2.29)-ramp(2.51,3.19))
                roll=-.035*(ramp(.19,.93)-ramp(1.26,2.11))+.026*(ramp(1.77,2.41)-ramp(2.54,3.15))
                pitch=-.038*(ramp(.12,1.03)-ramp(1.36,2.1))+.043*(ramp(1.49,2.35)-ramp(2.43,3.19))
            # Local rig is Z up, with forward along X.
            x,y,z=map(lambda a:np.sin(a/2),(roll,pitch,yaw))
            X,Y,Z=map(lambda a:np.cos(a/2),(roll,pitch,yaw))
            quat=np.column_stack([x*Y*Z-X*y*z,X*y*Z+x*Y*z,X*Y*z-x*y*Z,X*Y*Z+x*y*z])
            sampler=clip['samplers'][rotation['sampler']]
            rotation['sampler']=len(clip['samplers'])
            clip['samplers'].append(dict(sampler,output=attribute(quat,'VEC4')))
        if dog:
            # One ear locates the sound first. Hold through the head tilt,
            # then redirect before the second glance. Local frame is Z-up.
            for sign in (1,-1):
                ear=channel('ear'+str(sign),'rotation')
                if clip['name']=='Listen':
                    delay=.0 if sign==1 else .085
                    focus=ramp(.012+delay,.285+delay)-ramp(.39,.85)
                    turn=ramp(1.19-delay,1.54-delay)-ramp(1.65,2.08)
                    alert=ramp(.045+delay,.42+delay)-ramp(2.35+delay,3.13)
                    flick=ramp(2.12,2.23)-ramp(2.23,2.44) if sign==-1 else 0.
                    swivel=.27*focus-.255*turn+sign*(.09*alert+.265*flick)
                    cant=sign*(.082*alert-.143*flick)+.055*turn
                    lean=.048*alert-.075*flick+.028*focus
                else:
                    phase=2*pi*time/time[-1]
                    beat=np.sin(2*phase-.59+sign*.14)
                    swivel=.064*np.sin(phase-.32)+sign*.026*beat
                    cant=sign*(.032*beat-.013*np.sin(phase))
                    lean=.033*np.cos(2*phase-.34)
                x,y,z=map(lambda a:np.sin(a*.5),(cant,lean,swivel))
                X,Y,Z=map(lambda a:np.cos(a*.5),(cant,lean,swivel))
                q=np.column_stack([x*Y*Z-X*y*z,X*y*Z+x*Y*z,X*Y*z-x*y*Z,X*Y*Z+x*y*z])
                q[-1]=q[0]
                sampler=clip['samplers'][ear['sampler']]
                ear['sampler']=len(clip['samplers'])
                clip['samplers'].append(dict(sampler,input=clip['samplers'][rotation['sampler']]['input'],output=attribute(q,'VEC4')))
        root=track(channel('head','translation'))+track(channel('body','translation'))
        lever=.24 if dog else .31
        # Sample muzzle position in the plane normal to the forward axis.
        path=np.column_stack([-root[:,1]-lever*np.sin(yaw),root[:,2]-lever*np.sin(pitch)])[:-1]
        velocity=(np.roll(path,-1,axis=0)-np.roll(path,1,axis=0))/(2*dt)
        acc=(np.roll(path,-1,axis=0)+np.roll(path,1,axis=0)-2*path)/dt**2
        drive=-acc-3.2*velocity
        rate=2*pi*(5.6 if dog else 4.3)
        offset=np.zeros(2)
        speed=np.zeros(2)
        states=[]
        # Warm up over whole loops before retaining a single cycle.
        for force in np.tile(drive,(4,1)):
            speed+=dt*(force-rate**2*offset-1.22*rate*speed)
            offset+=dt*speed
            states.append(offset.copy())
        flex=np.tanh(np.array(states[-len(path):])/(.004 if dog else .006))
        return time,np.vstack([flex,flex[0]])

    def hair_shapes(self,p,extra):
        bend=np.zeros((2,len(p),3))
        for start,_ in self.tufts+self.fur:
            tip=start+3
            vec=p[tip]-p[start:start+3].mean(0)
            length=np.linalg.norm(vec)
            axis=vec/length
            for k,d in enumerate([[0,0,1.],[0,1.,0]]):
                bend[k,tip]=length*.145*(d-axis*np.dot(d,axis))
        for start,end in self.filaments:
            rings=p[start:end].reshape(-1,4,3).mean(1)
            steps=np.diff(rings,axis=0)
            for k in range(2):
                # Bend tangentially along each fibre, leaving the inserted base fixed.
                t=np.linspace(0.,1.,len(steps))[:,None]
                # Project the inertial force across the shaft so both sides
                # trail the same head movement without stretching lengthwise.
                force=np.array([0.,0.,1.] if k==0 else [0.,1.,0.])
                length=np.linalg.norm(steps,axis=1)[:,None]
                tangent=steps/length
                lateral=force-(tangent@force)[:,None]*tangent
                delta=np.cumsum(lateral*length*t*.145,axis=0)
                bend[k,start+4:end]=delta.repeat(4,axis=0)
        if extra:bend[:,-len(extra):]=bend[:,extra]
        return bend

    def tail_coat(self,first,last):
        """Grow tapered locks from the skinned shaft with the local coat colour."""
        rng=np.random.default_rng(8461)
        tris=np.array([f for f in self.faces if min(f)>=first and max(f)<last])
        points=np.asarray(self.p)[tris]
        uv=np.asarray(self.uv)[tris]*[1536,1024]
        a,b,c=points.transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        area=np.linalg.norm(normals,axis=1)
        normals/=area[:,None]
        dist=-points[:,:,0].mean(axis=1)
        prob=area*(dist>.585)*(dist<1.078)*(1.+2.3*np.clip((dist-.72)/.32,0,1))
        for i in rng.choice(len(tris),[1550,590][self.lod],p=prob/prob.sum()):
            bc=.12+.64*rng.dirichlet([1.,1.,1.])
            anchor=bc@points[i]
            patch=bc@uv[i]
            n=normals[i]
            rake=np.array([-1.,rng.uniform(-.45,-.11),rng.uniform(-.12,.12)])
            along=rake-n*(rake@n)
            along/=np.linalg.norm(along)
            across=np.cross(n,along)
            fullness=np.clip((-anchor[0]-.59)/.37,0,1)
            length=rng.uniform(.019,.048)*(.52+.57*fullness)
            thickness=rng.uniform(.0008,.0021)*(1.+.55*self.lod)
            lift=rng.uniform(.28,.57)
            root=len(self.p)
            weights={}
            for corner,part in zip(tris[i],bc):
                for bone,w in zip(self.j[corner],self.w[corner]):
                    if w:weights[bone]=weights.get(bone,0.)+part*w
            keys=list(weights)
            for k in range(4):
                x,y=cos(2*pi*k/3),sin(2*pi*k/3)
                pos=anchor-.0024*n+thickness*(across*x-along*y)
                tex=patch+[x,y]
                if k==3:
                    pos=anchor+length*(along+n*lift)
                    tex=patch+[-3.8,rng.uniform(-1.,1.)]
                self.vertex(pos,tex,'tail')
                self.j[-1]=keys+[0]*(4-len(keys))
                self.w[-1]=list(weights.values())+[0.]*(4-len(keys))
                self.optical[root+k]=n
            for tri in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
                self.faces.append(tuple(root+k for k in tri))

    def save(self):
        self.settle_feet()
        self.eyelids()
        self.articulate_tail()
        if self.name in ('tiger','wild-dog'):
            # Orient each cross-section normal to the tail centerline after
            # assigning a common pair of joint weights to the whole ring.
            first,last=self.tail_range
            rings=np.array(self.p[first:last]).reshape(-1,self.n//2,3)
            centers=rings.mean(axis=1)
            tangent=np.gradient(centers,axis=0)
            tangent/=np.linalg.norm(tangent,axis=1)[:,None]
            radius=rings[:,:,1]-centers[:,None,1]
            rings[:,:,0]=centers[:,None,0]+radius*tangent[:,None,1]
            rings[:,:,1]=centers[:,None,1]-radius*tangent[:,None,0]
            self.p[first:last]=list(rings.reshape(-1,3))
            if self.name=='wild-dog' and self.lod<2:
                self.tail_coat(first,last)
        g=self.g
        def view(data,target=None):
            d=dict(buffer=0,byteOffset=len(self.buf),byteLength=len(data))
            if target:d['target']=target
            g['bufferViews'].append(d)
            self.buf.extend(data)
            self.buf.extend(b'\0'*(-len(self.buf)%4))
            return len(g['bufferViews'])-1
        def attribute(data,typ,component=5126):
            arr=np.asarray(data,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[component])
            vi=view(arr.tobytes(),34963 if typ=='SCALAR' else 34962)
            entry=dict(bufferView=vi,componentType=component,count=len(arr),type=typ)
            if typ=='VEC3':
                entry.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
            g['accessors'].append(entry)
            return len(g['accessors'])-1
        p=np.array(self.p)
        f=np.array(self.faces)
        a,b,c=p[f].transpose(1,0,2)
        fn=np.cross(b-a,c-a)
        lengths=np.linalg.norm(fn,axis=1)
        assert min(lengths)>1e-15
        nn=np.zeros_like(p)
        for i in range(3):np.add.at(nn,f[:,i],fn/lengths[:,None])
        for i,j in getattr(self,'seams',[]):
            nn[i]=nn[j]=nn[i]+nn[j]
        nn/=np.linalg.norm(nn,axis=1)[:,None]
        # Continue the lighting gradient over the newly rounded underside.
        for i,b,outer,t in getattr(self,"breast_shading",[]):
            ref=nn[b]*(1-t)+nn[outer]*t
            normal=.89*ref+.11*nn[i]
            nn[i]=normal/np.linalg.norm(normal)
        for idx,normal in self.optical.items():nn[idx]=normal
        for first,normal in self.tufts:nn[first:first+4]=normal
        for first,side in self.fur:
            nn[first:first+4]=[0,0,side]
        for start,end,front in self.panels:
            copies={}
            for fi,tri in enumerate(f):
                if min(tri)<start or max(tri)>=end:continue
                if hasattr(front,'include'):
                    if not front.include(tri-start):continue
                elif not front(p[tri].mean(axis=0),False):continue
                for corner,idx in enumerate(tri):
                    if idx not in copies:
                        copies[idx]=len(self.uv)
                        u,v=front(p[idx],True)
                        self.uv.append((u/1536,v/1024))
                        self.j.append(self.j[idx])
                        self.w.append(self.w[idx])
                    f[fi,corner]=copies[idx]
            if copies:
                p=np.concatenate([p,p[list(copies)]])
                nn=np.concatenate([nn,nn[list(copies)]])
        if hasattr(self,'rump_end'):
            # Keep the outer flank projection at the cut. Both sides use
            # the same undeformed positions, skinning and normals.
            copies={}
            for tri in f:
                if max(tri)>=self.rump_end or max(p[tri,0])>-1.90999:continue
                for corner,i in enumerate(tri):
                    st=((1275+135*p[i,2])/1536,(334+184*(1.90-p[i,1]))/1024)
                    if p[i,0]<-1.91001:
                        self.uv[i]=st
                    else:
                        if i not in copies:
                            copies[i]=len(self.uv)
                            self.uv.append(st)
                            self.j.append(self.j[i]);self.w.append(self.w[i])
                        tri[corner]=copies[i]
            lo,hi,width=self.tail_strip
            for tri in f:
                if min(tri)<lo or max(tri)>=hi:continue
                if (min(tri)-lo)//width==(max(tri)-lo)//width:continue
                if np.ptp((tri-lo)%width)<=width//2:continue
                for corner,i in enumerate(tri):
                    if (i-lo)%width:continue
                    if i not in copies:
                        copies[i]=len(self.uv)
                        self.uv.append((self.uv[i][0],576/1024))
                        self.j.append(self.j[i]);self.w.append(self.w[i])
                    tri[corner]=copies[i]
            p=np.concatenate([p,p[list(copies)]])
            nn=np.concatenate([nn,nn[list(copies)]])
        for lo,hi,width in getattr(self,'ivory',[]):
            # Duplicate the inside meridian after averaging surface normals.
            copies={}
            for tri in f:
                if min(tri)<lo or max(tri)>=hi:continue
                if (min(tri)-lo)//width==(max(tri)-lo)//width:continue
                if np.ptp([self.uv[i][1]*1024 for i in tri])<50:continue
                for corner,i in enumerate(tri):
                    if self.uv[i][1]*1024>14.01:continue
                    if i not in copies:
                        copies[i]=len(self.uv)
                        self.uv.append((self.uv[i][0],114/1024))
                        self.j.append(self.j[i]);self.w.append(self.w[i])
                    tri[corner]=copies[i]
            p=np.concatenate([p,p[list(copies)]])
            nn=np.concatenate([nn,nn[list(copies)]])
        for (lo,hi),left,right in ([(self.bridge_range,252,514),(self.shaft_range,1378,1522)] if hasattr(self,'bridge_range') else []):
            # Cut the underside after calculating shared normals.
            copies={}
            for tri in f:
                if min(tri)<lo or max(tri)>=hi:continue
                u=[self.uv[i][0]*1536 for i in tri]
                if max(u)-min(u)<.5*(right-left):continue
                for k,i in enumerate(tri):
                    if abs(u[k]-right)>.001:continue
                    if i not in copies:
                        copies[i]=len(self.uv)
                        self.uv.append((left/1536,self.uv[i][1]))
                        self.j.append(self.j[i]);self.w.append(self.w[i])
                    tri[k]=copies[i]
            p=np.concatenate([p,p[list(copies)]])
            nn=np.concatenate([nn,nn[list(copies)]])
        if hasattr(self,'wrap_range'):
            # Split only the closing meridian, preserving shared lighting normals.
            for (lo,hi),left,right in [(self.wrap_range,27,1509),(self.coat_range,1543,2041)]+getattr(self,'ear_strips',[]):
                copies={}
                for tri in f:
                    if min(tri)<lo or max(tri)>=hi:continue
                    u=[self.uv[i][0]*1536 for i in tri]
                    if max(u)-min(u)<(right-left)*.5:continue
                    for k,i in enumerate(tri):
                        if abs(u[k]-right)>.001:continue
                        if i not in copies:
                            copies[i]=len(self.uv)
                            self.uv.append(((u[k]-right+left)/1536,self.uv[i][1]))
                            self.j.append(self.j[i]);self.w.append(self.w[i])
                        tri[k]=copies[i]
                if copies:
                    p=np.concatenate([p,p[list(copies)]])
                    nn=np.concatenate([nn,nn[list(copies)]])
            self.uv=[(u*.75,v*.5) for u,v in self.uv]
        for start,stop,n,front in getattr(self,'ankles',[]):
            # Share the normals while cutting at the heel and the upper ring.
            copies={}
            for tri in f:
                if min(tri)<start or max(tri)>=stop or max(tri)<start+n:continue
                column=(tri-start)%n
                rear=np.any(column>n//2)
                for k,i in enumerate(tri):
                    col=int(column[k])
                    if col>n//2 or (col==n//2 and rear):col-=n
                    # Smoothing the reduced hind leg lifts its top ring.
                    # Keep that border on the matching row in the atlas.
                    y=(.5 if front else .367) if i>=stop-n else p[i,1]
                    uv=((850+248*col/n)/1536,((238 if front else 490)-y*(398 if front else 548))/1024)
                    if i>=stop-n or i<start+n or abs(col)==n//2:
                        key=(i,col)
                        if key not in copies:
                            copies[key]=len(self.uv)
                            self.uv.append(uv)
                            self.j.append(self.j[i]);self.w.append(self.w[i])
                        tri[k]=copies[key]
                    else:self.uv[i]=uv
            ids=[i for i,col in copies]
            p=np.concatenate([p,p[ids]])
            nn=np.concatenate([nn,nn[ids]])
        # Give end caps and edge-on projections a local tangent plane.
        uv=np.asarray(self.uv)
        tri_uv=uv[f]
        du=tri_uv[:,1]-tri_uv[:,0]
        dv=tri_uv[:,2]-tri_uv[:,0]
        edge_on=np.flatnonzero(abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])<1e-11)
        extra=[]
        for fi in edge_on:
            face=f[fi].copy()
            pts=p[face]
            axis=pts[1]-pts[0]
            axis/=np.linalg.norm(axis)
            ortho=np.cross(fn[fi]/lengths[fi],axis)
            local=pts@np.stack([axis,ortho],axis=1)
            local-=local.mean(axis=0)
            patch=uv[face].mean(axis=0)+local*(.003/max(np.ptp(local,axis=0)))
            if hasattr(self,'wrap_range') and all(self.wrap_range[0]<=q<self.wrap_range[0]+[104,64,32][self.lod] for q in face):
                is_dog=self.name=='wild-dog'
                center=np.array([462.,951.]) if is_dog else np.array([1040.,850.])
                cap=np.column_stack((-pts[:,2],pts[:,0]-(.786 if is_dog else 1.018)))
                patch=(center+cap*(410 if is_dog else 472))/2048
            if self.name=='tiger' and np.all(np.abs(pts[:,1]-1.25264)<1.e-5) and np.all(np.abs(pts[:,2])<.027):
                # Planar crown cap sharing the surrounding fur field.
                patch=(np.array([1384.,736.])+np.column_stack((pts[:,2],.862-pts[:,0]))*2100.)/2048
            if self.name=='tiger' and np.all(np.abs(pts[:,0]+.8056)<1.e-5):
                # One shared planar chart for the whole rump end ring.
                patch=(np.array([1410.,910.])+np.column_stack((pts[:,2],.8321-pts[:,1]))*1040.)/2048
            for corner,source in enumerate(face):
                f[fi,corner]=len(self.uv)
                self.uv.append(tuple(patch[corner]))
                self.j.append(self.j[source])
                self.w.append(self.w[source])
                extra.append(source)
        if extra:
            p=np.concatenate([p,p[extra]])
            nn=np.concatenate([nn,nn[extra]])
        assert np.isfinite(nn).all() and len(p)<65535
        if self.name=='tiger':
            from shoulder_uv import remap
            self.uv=remap(p.astype('<f4'),f,np.array(self.uv,dtype='<f4'))
            from foreleg import wrap
            p,nn=wrap(self,p,nn,f,extra)
        if self.name=='wild-dog':
            from shoulder_uv import remap
            self.uv=remap(p.astype('<f4'),f,np.array(self.uv,dtype='<f4'),dog=True)
        attrs=dict(POSITION=attribute(p,'VEC3'),NORMAL=attribute(nn,'VEC3'),TEXCOORD_0=attribute(self.uv,'VEC2'),JOINTS_0=attribute(self.j,'VEC4',5121),WEIGHTS_0=attribute(self.w,'VEC4'))
        g['meshes'][0]['primitives']=[dict(attributes=attrs,indices=attribute(f.ravel(),'SCALAR',5123),material=0)]
        g['images']=[dict(bufferView=view((here/'sources'/(self.name+'.png')).read_bytes()),mimeType='image/png')]
        for surface in ['roughness','normal']:
            bitmap=Path('/private/tmp',self.name+'-'+surface+'.png').read_bytes()
            g['images'].append(dict(bufferView=view(bitmap),mimeType='image/png'))
        g['textures']=[dict(source=i,sampler=0) for i in range(3)]
        g['materials']=[dict(name='Hide' if self.name=='elephant' else 'Pelage',normalTexture=dict(index=2,scale=.42),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1),metallicFactor=0,roughnessFactor=1.))]
        if self.name=='elephant':
            for i,kind in enumerate(['color','roughness','normal']):
                g['images'][i]['bufferView']=view(Path('/private/tmp/elephant-eye-'+kind+'.png').read_bytes())
        if hasattr(self,'wrap_range'):
            for i,kind in enumerate(['color','roughness','normal']):
                bitmap=Path('/private/tmp',self.name+'-atlas-'+kind+'.png')
                g['images'][i]['bufferView']=view(bitmap.read_bytes())
        delta=np.zeros_like(p)
        for idx,end in self.closed.items():delta[idx]=end-p[idx]
        if extra:delta[-len(extra):]=delta[extra]
        # Preserve seam normals and recompute shading only on moving lid vertices.
        moved=np.any(delta!=0,axis=1)
        tris=f[np.any(moved[f],axis=1)]
        a,b,c=(p+delta)[tris].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        normals/=np.linalg.norm(normals,axis=1)[:,None]
        new=np.zeros_like(nn)
        for i in range(3):np.add.at(new,tris[:,i],normals)
        new[moved]/=np.linalg.norm(new[moved],axis=1)[:,None]
        new[~moved]=nn[~moved]
        assert np.isfinite(new).all()
        target={'POSITION':attribute(delta,'VEC3'),'NORMAL':attribute(new-nn,'VEC3')}
        mesh=g['meshes'][0]
        mesh['weights']=[0.]
        mesh['extras']={'targetNames':['Blink']}
        mesh['primitives'][0]['targets']=[target]
        targets=mesh['primitives'][0]['targets']
        if self.name!='elephant' and self.lod<2:
            for name,shape in zip(('Turn','Bob'),self.hair_shapes(p,extra)):
                for sign,label in [(1,'Positive'),(-1,'Negative')]:
                    mesh['weights'].append(0.)
                    mesh['extras']['targetNames'].append(name+label)
                    targets.append(dict(POSITION=attribute(shape*sign,'VEC3'),NORMAL=attribute(np.zeros_like(shape),'VEC3')))
        if self.gaze:
            for sign,label in [(-1,'GazeNegativeZ'),(1,'GazePositiveZ')]:
                shape=np.zeros_like(p)
                normals=np.zeros_like(p)
                for i in self.gaze:
                    shape[i],normals[i]=self.gaze[i][sign]
                if extra:
                    shape[-len(extra):]=shape[extra]
                    normals[-len(extra):]=normals[extra]
                mesh['weights'].append(0.)
                mesh['extras']['targetNames'].append(label)
                targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(normals,'VEC3')))
        if self.name=='wild-dog':
            # Pull both nasal wings out and lift the dorsal rim, with a
            # fixed philtrum and no movement at the whisker pads.
            start,end=self.wrap_range
            x,y,z=p[start:end].T
            v=788+(.784-y)/.00108
            outer=np.abs(z)/.00108
            mask=np.clip((x-.862)/.041,0.,1.)
            mask*=np.clip((46-outer)/12,0.,1.)*np.clip((39-np.abs(v-831))/14,0.,1.)
            mask=mask*mask*(3-2*mask)
            wing=np.exp(-((outer-28)/13)**2-((v-832)/17)**2)*mask
            roof=np.exp(-((outer-20)/17)**2-((v-821)/10)**2)*mask
            shape=np.zeros_like(p)
            shape[start:end]=np.column_stack((.0017*wing+.0009*roof,
                .0027*roof+.0006*wing, .0038*wing*np.tanh(z/.01)))
            moved=np.any(shape!=0,axis=1)
            tris=f[np.any(moved[f],axis=1)]
            a,b,c=(p+shape)[tris].transpose(1,0,2)
            face=np.cross(b-a,c-a)
            face/=np.linalg.norm(face,axis=1)[:,None]
            bent=np.zeros_like(p)
            for j in range(3):np.add.at(bent,tris[:,j],face)
            bent[moved]/=np.linalg.norm(bent[moved],axis=1)[:,None]
            bent[~moved]=nn[~moved]
            mesh['weights'].append(0.)
            mesh['extras']['targetNames'].append('Sniff')
            targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(bent-nn,'VEC3')))
            # Broaden the lower ribs behind the shoulder, keeping the spine,
            # legs and pelvis fixed. Equal positions share a displacement.
            def ribs(points):
                x,y,z=points.T
                def ramp(t):
                    a=np.clip(t,0.,1.)
                    return a*a*(3.-2.*a)
                cage=ramp((x+.28)/.31)*ramp((.34-x)/.22)
                cage*=ramp((y-.305)/.135)*ramp((.784-y)/.184)
                return np.column_stack((.0016*cage,
                    -.0055*cage*ramp((.631-y)/.21),.066*z*cage))
            shape=ribs(p)
            jac=np.eye(3)+np.stack([(ribs(p+d)-ribs(p-d))/.0002
                                   for d in np.eye(3)*.0001],axis=2)
            bent=np.linalg.solve(jac.transpose(0,2,1),nn[:,:,None])[:,:,0]
            bent/=np.linalg.norm(bent,axis=1)[:,None]
            mesh['weights'].append(0.)
            mesh['extras']['targetNames'].append('Inhale')
            targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(bent-nn,'VEC3')))
        if self.name=='tiger':
            import paw_load
            for label,shape,normals in paw_load.targets(p,nn):
                mesh['weights'].append(0.)
                mesh['extras']['targetNames'].append(label)
                targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(normals,'VEC3')))
            # Carry the loaded shoulder up and back under the skin. A smooth
            # spatial field keeps both sides of each texture seam together.
            for side,label in [(1,'Near'),(-1,'Far')]:
                def displacement(points):
                    x,y,z=points.T
                    outer=.5+.5*np.tanh((side*z-.014)/.061)
                    dx=x-(.38-.36*(y-.97))
                    blade=np.exp(-(dx/.158)**2-((y-1.047)/.197)**2)*outer
                    blade*=np.clip((y-.61)/.15,0,1)*np.clip((.693-x)/.10,0,1)
                    return blade[:,None]*[-.041,.061,side*.031]
                shape=displacement(p)
                # Transport rest normals with the inverse transpose Jacobian.
                jac=np.eye(3)+np.stack([(displacement(p+e)-displacement(p-e))/.0002
                                       for e in np.eye(3)*.0001],axis=2)
                bent=np.linalg.solve(jac.transpose(0,2,1),nn[:,:,None])[:,:,0]
                bent/=np.linalg.norm(bent,axis=1)[:,None]
                mesh['weights'].append(0.)
                mesh['extras']['targetNames'].append('Scapula'+label)
                targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(bent-nn,'VEC3')))
        if self.name=='elephant':
            def ease(t):
                t=np.clip(t,0,1)
                return t*t*(3-2*t)
            # Independent lateral and medial loading. Keep the entire contact
            # sample band rigid, including the nails at the edge of the pad.
            for label,cx,side in [('ForeNear',.97,1),('ForeFar',.97,-1),
                                  ('HindNear',-1.21,1),('HindFar',-1.21,-1)]:
                for sign,region in [(1,'Outer'),(-1,'Inner')]:
                    def bulge(points):
                        x,y,z=points.T
                        dx=x-cx
                        dz=z-side*.50
                        radius=np.hypot(dx,dz)
                        band=ease((y-.145)/.122)*(1-ease((y-.30)/.32))
                        band*=1-ease((radius-.37)/.11)
                        load=band*(.72+.28*np.tanh(dz*side*sign/.115))
                        # Round out the lower ankle and draw the upper crease down.
                        spread=load*(.109-.063*ease((y-.29)/.15))
                        return np.column_stack([dx*spread,-.022*load*ease((y-.19)/.18),dz*spread])
                    shape=bulge(p)
                    jac=np.eye(3)+np.stack([(bulge(p+e)-bulge(p-e))/.0002
                                           for e in np.eye(3)*.0001],axis=2)
                    bent=np.linalg.solve(jac.transpose(0,2,1),nn[:,:,None])[:,:,0]
                    bent/=np.linalg.norm(bent,axis=1)[:,None]
                    mesh['weights'].append(0.)
                    mesh['extras']['targetNames'].append(label+region)
                    targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(bent-nn,'VEC3')))
            # Opposed projections draw together as the tip investigates.
            # Use the same smooth field on both sides of every UV split.
            def probe(points):
                x,y,z=points.T
                dx=x-2.41
                amount=ease((.345-y)/.131)*ease((x-2.17)/.095)
                amount*=1.-.46*ease(np.abs(z)/.082)
                return np.column_stack((-.355*dx*amount,
                    -.009*amount*(1.-.48*np.tanh(dx/.04)),
                    .104*z*amount))
            shape=probe(p)
            # Preserve the center of each shaft ring during the pinch.
            # Interior surfaces follow the same offset as the terminal rim.
            first,last=self.shaft_range
            width=self.shaft_width
            offsets=shape[first:last].reshape(-1,width,3).mean(1)
            shape[first:last]-=offsets.repeat(width,axis=0)
            shape[self.inner_start:self.inner_end]-=offsets[0]
            # Match UV seam copies by rest position, then share their normals.
            _,ids=np.unique(p,axis=0,return_inverse=True)
            ids=ids.flatten()
            correction=np.zeros_like(p)
            correction[ids[first:last]]=shape[first:last]
            correction[ids[self.inner_start:self.inner_end]]=shape[self.inner_start:self.inner_end]
            shape=correction[ids]
            moved=np.any(shape!=0,axis=1)
            tris=f[np.any(moved[f],axis=1)]
            a,b,c=(p+shape)[tris].transpose(1,0,2)
            face=np.cross(b-a,c-a)
            face/=np.linalg.norm(face,axis=1)[:,None]
            sums=np.zeros_like(p)
            for j in range(3):np.add.at(sums,ids[tris[:,j]],face)
            bent=nn.copy()
            bent[moved]=sums[ids[moved]]
            bent[moved]/=np.linalg.norm(bent[moved],axis=1)[:,None]
            assert np.isfinite(bent).all()
            mesh['weights'].append(0.)
            mesh['extras']['targetNames'].append('Probe')
            targets.append(dict(POSITION=attribute(shape,'VEC3'),NORMAL=attribute(bent-nn,'VEC3')))
        node=next(i for i,n in enumerate(g['nodes']) if n.get('mesh')==0)
        for clip in g['animations']:
            active=clip['name'] in ['EarFan','LookAround','Listen']
            duration=g['accessors'][clip['samplers'][0]['input']]['max'][0]
            times=[0.,duration]
            weights=[0.,0.]
            if active:
                peak={'elephant':2.16,'tiger':2.38,'wild-dog':2.58}[self.name]
                span={'elephant':1.35,'tiger':1.,'wild-dog':.78}[self.name]
                times=[0.]+[peak+span*k for k in [-.125,-.08,-.025,.025,.09,.17,.24]]+[duration]
                weights=[0.,0.,.28,.98,1.,.59,.14,0.,0.]
            if self.name!='elephant':
                clock,flex=self.head_motion(clip,attribute)
                if self.lod<2:
                    union=np.unique(np.array([*clock,*times],dtype='<f4'))
                    curves=[np.interp(union,times,weights)]
                    for column in flex.T:
                        signed=np.interp(union,clock,column)
                        curves.extend([np.maximum(signed,0),np.maximum(-signed,0)])
                    times=union
                    weights=np.stack(curves,axis=1).ravel()
                grid=np.unique(np.asarray([*times,*clock],dtype='<f4'))
                cols=[np.interp(grid,times,col) for col in np.asarray(weights).reshape(len(times),-1).T]
                def shift(start,end):
                    x=np.clip((grid-start)/(end-start),0.,1.)
                    return x*x*(3.-2.*x)
                dog=self.name=='wild-dog'
                gaze=np.zeros_like(grid)
                if active:
                    gaze=shift(.02,.13)-shift(.18,.61 if dog else .87)
                    gaze-=shift(1.16 if dog else 1.10,1.29 if dog else 1.24)-shift(1.42,1.99 if dog else 2.31)
                    gaze+=.53*(shift(2.57,2.72)-shift(2.8,3.19))
                times=grid
                weights=np.stack(cols+[np.maximum(gaze,0),np.maximum(-gaze,0)],axis=1).ravel()
            if self.name=='wild-dog':
                # Two short inhalations once the ears have turned.
                u=grid.astype(float)/duration
                if active:
                    sniff=sum(amp*np.exp(-.5*((u-center)/width)**2)
                              for center,width,amp in [(.22,.028,.98),(.304,.024,.83),(.67,.047,.61)])
                else:
                    sniff=.21-.16*np.cos(4*pi*u)
                sniff[-1]=sniff[0]
                # Two quick nasal pulses share one inspiration, followed
                # by a longer release. A smaller second breath follows.
                if active:
                    def phase_shift(a,b):
                        return shift(a*duration,b*duration)
                    inhale=.06+.49*phase_shift(.173,.244)+.43*phase_shift(.265,.34)
                    inhale-=.92*phase_shift(.34,.608)
                    inhale+=.68*(phase_shift(.584,.718)-phase_shift(.718,.977))
                else:
                    inhale=.205-.15*np.cos(4*pi*(u-.048))
                inhale[-1]=inhale[0]
                weights=np.column_stack((weights.reshape(len(grid),-1),sniff,inhale)).ravel()
            if self.name=='tiger':
                old=np.asarray(weights).reshape(len(times),-1)
                grid=np.unique(np.asarray([*times,*np.linspace(0.,duration,109)],dtype='<f4'))
                cols=[np.interp(grid,times,col) for col in old.T]
                cols.extend(paw_load.curves(grid.astype(float)/duration,active))
                for offset in [0.,.5]:
                    phase=grid.astype(float)/duration+offset
                    roll=(.5+.5*np.cos(2*pi*(phase-.35)))**1.65
                    roll[-1]=roll[0]
                    cols.append(np.zeros_like(grid) if active else roll)
                times=grid
                weights=np.stack(cols,axis=1).ravel()
            if self.name=='elephant':
                grid=np.unique(np.asarray([*times,*np.linspace(0.,duration,201)],dtype='<f4'))
                cols=[np.interp(grid,times,weights)]
                for phase in [0.,.5,.25,.75]:
                    if active:
                        cols.extend([np.full_like(grid,.36),np.full_like(grid,.36)])
                        continue
                    u=(grid.astype(float)/duration+phase)%1.
                    def ramp(lo,hi):
                        a=np.clip((u-lo)/(hi-lo),0.,1.)
                        return a*a*(3-2*a)
                    total=ramp(0.,.12)*(1-ramp(.52,.68))
                    inside=.12+.76*ramp(.09,.59)
                    for wave in (total*(1-inside),total*inside):
                        wave[-1]=wave[0]
                        cols.append(wave)
                u=grid.astype(float)/duration
                if active:
                    # A slow squeeze, release and lighter follow-up.
                    response=.06+.94*np.exp(-4.4*(1.-np.cos(2*pi*(u-.38))))
                    response+=.39*np.exp(-8.*(1.-np.cos(2*pi*(u-.74))))
                    response=np.minimum(response,1.)
                else:
                    response=.11+.074*np.cos(4*pi*(u-.16))
                response[-1]=response[0]
                cols.append(response)
                times=grid
                weights=np.stack(cols,axis=1).ravel()
            sampler=[]
            for data in [times,weights]:
                idx=attribute(data,'SCALAR')
                acc=g['accessors'][idx]
                acc.update(min=[float(min(data))],max=[float(max(data))])
                del g['bufferViews'][acc['bufferView']]['target']
                sampler.append(idx)
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=node,path='weights')))
            clip['samplers'].append(dict(input=sampler[0],output=sampler[1],interpolation='LINEAR'))
        # Repack referenced streams, omitting retired geometry and animation tracks.
        refs=[(t,k) for t in targets for k in t]+[(attrs,k) for k in attrs]+[(g['meshes'][0]['primitives'][0],'indices'),(g['skins'][0],'inverseBindMatrices')]
        for anim in g['animations']:
            old=anim['samplers'];new=[]
            for channel in anim['channels']:
                item=old[channel['sampler']]
                channel['sampler']=len(new);new.append(item)
                refs.extend([(item,'input'),(item,'output')])
            anim['samplers']=new
        indices=sorted(set(d[k] for d,k in refs))
        remap={a:i for i,a in enumerate(indices)}
        g['accessors']=[g['accessors'][i] for i in indices]
        pairs=[(obj,key,remap[obj[key]]) for obj,key in refs]
        for obj,key,val in pairs:obj[key]=val
        oldviews=g['bufferViews'];oldbuf=self.buf
        self.buf=bytearray();g['bufferViews']=[]
        for item in g['accessors']+g['images']:
            old=oldviews[item['bufferView']]
            start=old.get('byteOffset',0)
            item['bufferView']=view(oldbuf[start:start+old['byteLength']],old.get('target'))
        g['buffers'][0]['byteLength']=len(self.buf)
        j=json.dumps(g,separators=(',',':')).encode()
        j+=b' '*(-len(j)%4)
        out=here/'assets'/self.name
        out.mkdir(exist_ok=True)
        (out/self.file).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(self.buf),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(self.buf),b'BIN\0')+self.buf)
        print(self.file,len(f))

def blend(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}

def dog_fringe(m,first):
    """Sample the actual loft triangles so each tapered lock enters the cheek."""
    if m.lod==2:return
    rng=np.random.default_rng(19264)
    tris=np.array([f for f in m.faces if min(f)>=first])
    corners=np.asarray(m.p)[tris]
    patch=np.asarray(m.uv)[tris]*[1536,1024]
    u,v=patch.mean(axis=1).T
    azimuth=abs(u-768)*pi/741
    row=900-(v-1056)*266/960
    a,b,c=corners.transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    area=np.linalg.norm(cross,axis=1)
    normals=cross/area[:,None]
    good=np.ptp(patch[:,:,0],axis=1)<120
    for chin,count in [(False,[916,236]),(True,[348,88])]:
        if chin:
            mask=good&(row>872)&(row<897)&(azimuth<2.18)&(normals[:,1]<-.24)
        else:
            mask=good&(row>766)&(row<876)&(azimuth>1.32)&(azimuth<2.51)
        probability=area*mask
        for i in rng.choice(len(tris),count[m.lod],p=probability/probability.sum()):
            bc=.13+.61*rng.dirichlet([1,1,1])
            anchor=bc@corners[i]
            uv=bc@patch[i]
            normal=normals[i]
            side=np.sign(anchor[2])
            rake=np.array([-1.,rng.uniform(-.68,-.23),side*rng.uniform(-.07,.26)])
            tangent=rake-normal*np.dot(normal,rake)
            tangent/=np.linalg.norm(tangent)
            across=np.cross(normal,tangent)
            flow=tangent+normal*rng.uniform(.32,.67)
            length=rng.uniform(.003,.007) if chin else rng.uniform(.011,.025)
            width=rng.uniform(.00039,.00105)*(1.+.58*m.lod)
            base=anchor-.00145*normal
            start=len(m.p)
            m.tufts.append((start,normal))
            for j in range(3):
                x,y=cos(j*2*pi/3),sin(j*2*pi/3)
                m.vertex(base+width*(tangent*x+across*y),uv+[x,y],'head')
            m.vertex(anchor+flow*length,uv+[side*3,-2.5],'head')
            for tri in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
                m.faces.append(tuple(start+j for j in tri))


def cat(m):
    dog=m.name=='wild-dog'
    scale=.40 if dog else .53
    # Longitudinal stations: axial position, dorsal and ventral heights, breadth, texture landmarks.
    if dog:
        body=[(-1.48,1.69,1.52,.066,550,129,192),(-1.28,1.92,1.23,.28,580,113,207),(-1,2.01,1.22,.325,626,101,207),(-.68,1.98,1.31,.242,678,104,224),(-.32,1.94,1.15,.251,749,113,250),(.06,1.93,1.02,.31,817,117,256),(.46,1.96,1.005,.337,872,111,257),(.82,2,1.07,.32,945,106,254),(1.08,2,1.31,.28,989,100,211),(1.34,2.08,1.49,.246,1031,88,189),(1.62,2.18,1.68,.2,1080,76,153),(1.77,2.03,1.81,.072,1101,94,145)]
    else:
        body=[(-1.52,1.72,1.42,.096,451,91,170),(-1.36,1.99,1.14,.32,491,65,214),(-1.08,2.10,1.06,.426,552,49,244),(-.77,2.12,1.15,.37,620,49,238),(-.45,2.09,1.17,.335,711,57,249),(-.1,2.055,1.06,.384,795,63,273),(.28,2.03,.97,.418,897,71,289),(.61,2.025,.96,.434,988,70,285),(.88,2.11,1.0,.435,1070,46,258),(1.13,2.18,1.18,.38,1121,33,207),(1.37,2.25,1.44,.34,1198,25,161),(1.64,2.24,1.56,.26,1260,26,162),(1.82,2.03,1.79,.12,1310,52,142)]
    def torso(r,c,s):
        x,hi,lo,w,u,v0,v1=r
        y=(hi+lo+s*(hi-lo))/2
        z=w*c*(1+.11*s)
        theta=math.atan2(c,-s) if abs(c)>1e-6 or s<0 else pi
        return (x*scale,y*scale,z*scale),(1792+theta*249/pi,32+(x+1.52)*590),blend('body','head',(x-.81)/.68)
    start=len(m.p)
    m.filaments=[]
    m.seams=[]
    torso_ports(m,body,torso,dog)
    m.coat_range=(start,len(m.p))
    if m.lod==0:
        # Arc coordinates keep the undercoat and dorsal stripe edges continuous.
        rows=np.asarray(smooth(body,32))
        grid=np.arange(2048)/590.-32./590.-1.52
        np.column_stack([np.interp(grid,rows[:,0],rows[:,i]) for i in (4,5,6)]).astype('<f4').tofile('/private/tmp/'+m.name+'-coat.bin')
    # Closed tapered tufts follow the ventral neck. Keep root and tip on the
    # same skin weights. Secondary bending is applied only to free ends.
    rng=np.random.default_rng(465)
    neck=np.array(smooth(body,16))
    for k in range(([550,150,0] if dog else [550,140,0])[m.lod]):
        x=rng.uniform(.85,1.56)
        row=np.array([np.interp(x,neck[:,0],column) for column in neck.T])
        a=rng.uniform(-1.12,1.12)
        lateral,up=sin(a),-cos(a)
        root,uv,weights=torso(row,lateral,up)
        normal=np.array([.78,up,lateral])
        normal/=np.linalg.norm(normal)
        root=np.array(root)-normal*.002
        length=rng.uniform(.008,.027) if dog else rng.uniform(.022,.065)
        direction=np.array([rng.uniform(-.54,-.27),-1.,lateral*.36+rng.uniform(-.09,.09)])
        tangent=np.array([0.,lateral,-up])
        spread=np.cross(direction,tangent)
        width=rng.uniform(.00065,.00165)*(1+.65*m.lod)*(.7 if dog else 1.)
        idx=len(m.p)
        m.tufts.append((idx,normal))
        for j in range(3):
            phase=j*2*pi/3
            m.vertex(root+width*(cos(phase)*tangent+sin(phase)*spread),(uv[0]+cos(phase),uv[1]+sin(phase)),weights)
        m.vertex(root+length*direction,(uv[0]+lateral*2,uv[1]-length*340),weights)
        for tri in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
            m.faces.append(tuple(idx+j for j in tri))
    # Vertical stations: side photo y, occiput, snout, face half-width, frontal y.
    if dog:
        head=[(900,1184,1206,8,928),(895,1110,1240,44,916),(887,1042,1256,65,904),(869,974,1280,88,882),
              (844,950,1305,107,855),(817,943,1313,119,828),(796,938,1281,130,805),
              (766,942,1200,139,773),(739,949,1168,141,747),(715,951,1150,136,721),
              (680,961,1119,131,687),(649,977,1085,97,657),(634,1009,1054,38,640)]
        x0,y0,factor=1070,788,.00108
    else:
        head=[(938,1266,1274,5,965),(925,1110,1330,83,946),(900,1010,1352,131,919),
              (869,972,1370,171,881),(833,956,1380,191,850),(803,947,1394,202,816),
              (777,945,1369,211,788),(739,949,1310,214,744),(705,955,1280,213,710),
              (683,969,1266,209,688),(650,980,1245,196,652),(610,992,1207,165,606),
              (577,1018,1168,128,565),(555,1054,1139,72,538),(550,1086,1111,24,530)]
        x0,y0,factor=1125,748,.00108
    def face(r,c,s):
        v,back,tip,w,vf=r
        z=w*s
        center=(back+tip)/2
        x=center+(tip-back)*c*.5
        if c>0:
            eye=math.exp(-((v-(739 if dog else 682))/27)**2)
            nose=math.exp(-((v-(825 if dog else 806))/56)**2)
            orbit=math.exp(-((v-(739 if dog else 682))/47)**2)
            x+=c*orbit*((8 if dog else 12)-(32 if dog else 42)/(1+math.exp(-(abs(z)-75)/15)))
            x-=c*eye*5*math.exp(-((abs(z)-74)/27)**2)
            x-=nose*(59 if dog else 43)*c*(1-math.exp(-(z/68)**2))
            x+=c*14*math.exp(-((abs(z)-58)/35)**2-((v-(853 if dog else 839))/30)**2)
            if dog:
                # Separate the long narrow maxilla from the fuller cheek behind it.
                jaw=math.exp(-((v-845)/65)**2)
                z*=1-.24*jaw*c**1.2
                z*=1-.20*math.exp(-((v-814)/48)**2-((c-.62)/.29)**2)
                crease=867-23*(1-c)-8*(1-c)**2
                lip=math.exp(-((v-crease)/5.2)**2)
                z*=1-.14*lip*c
                x-=c*(8*jaw+6*lip)
                # Nose leather, paired nostril pits and central groove.
                x+=13*c*math.exp(-((v-822)/21)**2-(z/38)**4)
                x+=c**3*(18*math.exp(-((v-798)/16)**2)+13*math.exp(-((v-849)/22)**2))
                # Carry a tapered crease laterally from each nasal recess.
                side=abs(z)
                wing=max(0.,min(1.,(side-22.)/17.))
                wing=wing*wing*(3-2*wing)
                height=v-834+3.4*wing
                x-=12*c*math.exp(-(height/7.4)**2-((side-21)/8.4)**2)
                x-=4.6*c*math.exp(-(height/4.2)**2-((side-32)/7.1)**2)
                x+=2.3*c*math.exp(-((height+8)/5.7)**2-((side-28)/9.8)**2)
                x-=3*c*math.exp(-((v-850)/17)**2-(z/5)**2)
                x+=9*c*math.exp(-((v-854)/14)**2-((abs(z)-36)/19)**2)
            else:
                # Match the curved nasal wing and philtrum to the head chart.
                az=abs(math.atan2(s,c))*741/pi
                rim=816.-.40*(az-42.)
                pit=math.exp(-((az-42.)/18.)**2-((v-rim)/7.2)**2)
                arch=math.exp(-((az-40.)/24.)**2-((v-rim+10.)/7.8)**2)
                centerline=math.exp(-(az/5.8)**2-((v-838.)/16.)**2)
                if m.lod==2:
                    # Reduce silhouette notches between sparse profile stations.
                    x+=c*(3.2*arch-11.75*pit-1.8*centerline)
                    x-=c*5.2*math.exp(-((v-833)/10)**2-((az-46.)/24.)**2)
                    x-=c*3.8*math.exp(-((v-803)/10)**2-(az/27.)**2)
                else:
                    x+=c*(6.8*arch-13.5*pit-4.6*centerline)
                x-=c*10*math.exp(-((v-868)/10)**2)
                x+=c*18*math.exp(-((v-841)/27)**2-((abs(z)-62)/39)**2)
                x-=c*3*math.exp(-((v-899)/22)**2)
            # Cornea, brow and lower lid relief.
            d=((abs(z)-(72 if dog else 78))/20)**2+((vf-(747 if dog else 686))/13)**2
            x-=6*math.exp(-d)+3*math.exp(-((d-1.5)/.65)**2)
            x+=6*math.exp(-((abs(z)-75)/36)**2-((vf-(727 if dog else 664))/11)**2)
        if not dog:
            # Paired whisker pads taper into a narrower mandible. The rear
            # cheek hangs below the mouth line and fans over the throat.
            lower=math.exp(-((v-865)/70)**2)
            z*=1-.31*lower*max(c,0)**1.65
            z*=1-.32*math.exp(-((v-846)/70)**2-((c-.53)/.31)**2)
            cheek=math.exp(-((v-837)/84)**2-((c+.14)/.47)**2)
            z*=1+.095*cheek
            x-=15*cheek
        tex_u=x
        if x<center+20:
            tex_u=x-9*min(1,(center+20-x)/52) if dog else x-16*min(1,(center+20-x)/65)
        lift=(.009*math.exp(-((v-866)/38)**2)*(1-c)*min(1,(900-v)/40) if dog else
              -.02*cheek*min(1.,(938-v)/76)-.012*math.exp(-((v-910)/42)**2)*max(0,c)*min(1,(938-v)/33))
        return (1.68*scale+(x-x0)*factor,1.96*scale+(y0-v)*factor+lift,z*factor),(tex_u,v),'head'
    # Continuous half-cylinder unwrap. Left and right halves meet at the nose.
    top,bottom=head[-1][0],head[0][0]
    def wrap(row,c,s):
        point,uv,b=face(row,c,s)
        angle=pi if c<0 and abs(s)<1e-9 else math.atan2(s,c)
        v=row[0]
        # Reserve more rows for the steep arc over the tiger's crown.
        if not dog and v<634.:
            v=np.interp(v,[550.,555.,577.,634.],[550.,568.,591.,634.])
        return point,(768+angle*741/pi,1056+960*(bottom-v)/(bottom-top)),b
    old=len(m.p)
    if dog and m.lod==2:
        # Preserve the lower lip, nostril pits and curved chin at distance.
        # Sample the same cubic used in the high-detail loft.
        source=smooth(head,5)
        extra={7,14,18,22,24,27,28,34}
        head=[row for i,row in enumerate(source) if i%5==0 or i in extra]
    m.loft(head,wrap,True,n=[104,64,32][m.lod],steps=[5,3,1][m.lod])
    if not dog and m.lod==2:
        # Bisect only the nasal strip. Its original rows miss the nostrils.
        row=smooth(head,10)[46]
        def lower(j):return old+4*32+j%32
        def upper(j):return lower(j)+32
        def middle(j):return mid+j+2
        mid=len(m.p)
        band={lower(j) for j in range(-2,3)}|{upper(j) for j in range(-2,3)}
        m.faces[:]=[tri for tri in m.faces if not set(tri)<=band]
        for j in range(-2,3):
            a=2*pi*j/32
            m.vertex(*wrap(row,cos(a),sin(a)))
        for j in range(-2,2):
            for lo,hi in [(lower,middle),(middle,upper)]:
                a,b,c,d=lo(j),lo(j+1),hi(j),hi(j+1)
                m.faces.extend([(a,c,b),(b,c,d)] if j<0 else [(a,c,d),(a,d,b)])
        for j in (-2,2):
            u,w=lower(j),upper(j)
            for i,tri in enumerate(m.faces):
                if u in tri and w in tri:
                    k=next(k for k in range(3) if tri[k] not in (u,w))
                    apex,left,right=tri[k],tri[(k+1)%3],tri[(k+2)%3]
                    m.faces[i]=(apex,left,middle(j))
                    m.faces.append((apex,middle(j),right))
                    break
            else:raise ValueError("Missing nasal boundary")
    if m.lod==0:
        # Provide the material baker with both projection coordinates and weights.
        mapping=[]
        crown=[]
        for row in smooth(head,12):
            v,back,tip,w,vf=row
            for angle in np.linspace(0,pi,161):
                point,(u,_),_=face(row,cos(angle),sin(angle))
                z=point[2]/factor
                orbital=math.exp(-((vf-(747 if dog else 686))/51)**2)
                muzzle=math.exp(-((vf-(863 if dog else 844))/67)**2)
                t=min(1,max(0,(angle-(.68+.17*orbital-.35*muzzle))/.53))
                t=t*t*(3-2*t)
                if dog:
                    u-=19*math.exp(-((v-832)/23)**2)
                u-=orbital*(34 if dog else 47)*math.exp(-((angle-.89)/.38)**2)
                mapping.append((v,z,vf,u,t))
                if dog:
                    # Carry the neck projection around the buried part of the skull.
                    h=point[0]/scale
                    hi,lo,w=[np.interp(h,neck[:,0],col) for col in neck.T[1:4]]
                    up=(2*point[1]/scale-hi-lo)/(hi-lo)
                    side=abs(point[2])/scale/(w*max(.45,1+.11*up))
                    crown.append((249*math.atan2(side,-up)/pi,32+(h+1.52)*590,
                                  max(math.hypot(up,side),1+(h-1.74)*6)))
                else:crown.append((point[0],point[1]))
        if dog:
            np.asarray(crown,dtype='<f4').tofile('/private/tmp/wild-dog-collar.bin')
        if not dog:
            np.asarray(crown,dtype='<f4').tofile('/private/tmp/tiger-crown.bin')
            np.column_stack([np.interp(grid,rows[:,0],rows[:,i])*.53 for i in (1,2,3)]).astype('<f4').tofile('/private/tmp/tiger-mane.bin')
        np.array(mapping,dtype='<f4').tofile('/private/tmp/'+m.name+'-unwrap.bin')
        godot=os.environ.get('GODOT','/Applications/Godot-4.7.2.app/Contents/MacOS/Godot')
        subprocess.run([godot,'--headless','--path',str(here),'--log-file','/private/tmp/'+m.name+'-bake.log','--script','res://sources/bake.gd','--',m.name],check=True)
    # Split triangles at the rear meridian.
    m.wrap_range=m.eye_surface=(old,len(m.p))
    if dog:dog_fringe(m,old)
    stations=np.asarray(smooth(head,12))[::-1]
    for side in [-1,1]:
        if not dog and m.lod<2:
            # Tufts rooted in the cheek loft use its cylindrical coordinates.
            for k in range([350,100][m.lod]):
                a=rng.uniform(1.23,2.08)
                v=rng.uniform(710,877)
                r=[np.interp(v,stations[:,0],col) for col in stations.T]
                root,(u,h),_=wrap(r,cos(a),side*sin(a))
                normal=np.array([cos(a),-.48*(v-728)/171,side*sin(a)])
                normal/=np.linalg.norm(normal)
                tangent=np.array([sin(a),0,-side*cos(a)])
                axis=np.cross(normal,tangent)
                width=rng.uniform(.00076,.00168)*(1+.45*m.lod)
                base=np.array(root)-.003*normal
                length=rng.uniform(.022,.057)*(.73+.27*sin((v-728)/171*pi))
                flow=np.array([rng.uniform(-.46,.04),-1.,side*rng.uniform(.05,.28)])
                idx=len(m.p)
                m.tufts.append((idx,normal))
                for j in range(3):
                    phase=j*2*pi/3
                    m.vertex(base+width*(cos(phase)*tangent+sin(phase)*axis),(u+cos(phase),h+sin(phase)),'head')
                m.vertex(base+length*flow,(u+side*3,h-6),'head')
                for tri in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
                    m.faces.append(tuple(idx+j for j in tri))
        if not dog and m.lod<2:
            # The chin fringe grows down from the lower jaw, curving out
            # at the sides and shortening near the mouth.
            tuft_rng=np.random.default_rng(463+side)
            for _ in range([218,70][m.lod]):
                a=tuft_rng.uniform(.01,1.47)
                v=tuft_rng.uniform(890,935)
                row=[np.interp(v,stations[:,0],col) for col in stations.T]
                root=np.array(face(row,cos(a),side*sin(a))[0])
                normal=np.array([cos(a),-.49,side*sin(a)])
                normal/=np.linalg.norm(normal)
                tangent=np.array([sin(a),0.,-side*cos(a)])
                cross=np.cross(normal,tangent)
                length=tuft_rng.uniform(.004,.017)*(.45+.55*math.sin(a*2.1))
                flow=np.array([.21*cos(a)+tuft_rng.uniform(-.53,.26),-1.,side*.6*sin(a)])
                base=root-.003*normal
                idx=len(m.p)
                m.tufts.append((idx,normal))
                width=tuft_rng.uniform(.00046,.00091)*(1+.44*m.lod)
                u=tuft_rng.uniform(365,412)
                for k in range(3):
                    angle=k*2*pi/3
                    m.vertex(base+width*(cos(angle)*tangent+sin(angle)*cross),(u+cos(angle),923+sin(angle)),'head')
                m.vertex(root+length*flow,(u+1,931),'head')
                for tri in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
                    m.faces.append(tuple(idx+j for j in tri))
        ear='ear'+str(-side)
        if m.lod<2:
            # Place each vibrissa on the sampled muzzle. Sweep its centreline
            # away from the cheek before the free tip curls down and back.
            count=([9,4] if dog else [17,8])[m.lod]
            for j in range(count):
                rank=(j+.38*math.sin(13.7*j+side))/(count-1)
                v=(853 if dog else 859)-rank*(28 if dog else 38)
                a=(.43 if dog else .36)+.085*(j%4)+.019*side
                row=[np.interp(v,stations[:,0],col) for col in stations.T]
                root=np.array(face(row,cos(a),side*sin(a))[0])
                size=(.078 if dog else .169)*(.83+.17*math.sin(2.34*j+side))
                if dog:
                    # Longer caudal whiskers arc back, short rostral ones reach forward.
                    spread=(j%4)/3.
                    sweep=.36-.98*spread+.089*cos(1.7*j+side)
                    fall=.13+.19*(1-rank)+.046*cos(2.63*j-side)
                    rise=.71*(rank-.43)+.09*sin(2.35*j+side)
                    size=.071*(.76+.28*spread+.105*sin(2.34*j+side))
                def filament(r,c,s):
                    t=r[0]
                    radius=(.00039 if dog else .00053)*(1-.94*t)
                    q=root+size*np.array([-.019+(.06*sin(j*2.1)-.075)*t-(.59+.15*cos(j*2.7))*t*t,
                        (.41*rank-.19+.05*sin(7*j+side))*t-.22*t*t,side*(1.14*t-.057)])
                    if dog:
                        radius=.00036*(1+.16*cos(2.88*j+side))*(1-.92*t)**1.16
                        q=root+size*np.array([-.019+sweep*t-.26*t*t,
                            rise*t-fall*t*t,side*(1.19*t-.125*t*t-.057)])
                    return (q[0]+c*radius,q[1]+s*radius,q[2]),(236+4*c,49+40*t+3*s),'head'
                strand=len(m.p)
                m.loft([(t,) for t in np.linspace(0,1,[9,5][m.lod])],filament,side<0,n=4,steps=1)
                m.filaments.append((strand,len(m.p)))
        if dog:
            rows=[(928,732,1032,44),(917,689,1052,83),(927,620,1068,105),(952,551,1069,101),(979,507,1066,78),(1011,488,1053,43),(1032,480,1040,8)]
        else:
            rows=[(1030,646,1120,38),(1024,607,1131,55),(1030,553,1110,53),(1044,516,1093,33),(1062,504,1081,17),(1070,501,1075,4)]
        def pinna(r,c,s):
            left,v,right,width=r
            rise=(rows[0][1]-v)*factor
            z=(.219 if dog else .28)*scale+rise*(.40 if dog else .27)+width*s*factor
            if dog:
                h=rise/.272
                roll=max(0,math.sin(pi*h))**.65
                # A thin folded shell around a recessed concha.
                bowl=(1-s*s)*roll
                x=.616+.034*h-.052*s*roll-.051*bowl
                x+=c*(.013+.018*(1-h)**3)*min(1.,width/23)+.009*roll*math.exp(-((abs(s)-.88)/.17)**2)
                y=.8445+rise*.81
                anchor=(1-h)**4
                # Recess the inner ear rim behind the brow. Fade rotation
                # into the skull where the cartilage enters the temple.
                x-=.056*max(-s,0)**2*math.exp(-((h-.36)/.29)**2)
                x+=.023*anchor
                z-=.035*anchor
                # Keep the internal roots on their own sides of the skull.
                z+=.007*math.exp(-(z/.042)**2)
                y-=.033*anchor
                # Back of shell uses a full-width patch, not a profile sliver.
                return (x,y,side*z),(1384+136*math.atan2(s,c)/pi,(20 if side<0 else 272)+216*(1-h)),blend("head",ear,min(1.,h/.56)**2*(3-2*min(1.,h/.56)))
            # Rounded tiger pinna. Taper the thickness at the apex and
            # let the ear turn above a broad root embedded at the temple.
            h=(646.-v)/145.
            shell=max(0.,sin(pi*h))**.65
            x=.873-.016*h-.026*s*shell-.033*(1-s*s)*shell
            x+=c*(.011+.021*(1-h)**3)*min(1.,width/22.)
            y=1.126+rise*1.04
            z=.144+.055*h+width*s*factor*1.12
            weight=np.clip(h/.54,0.,1.)
            return (x,y,side*z),(1384+136*math.atan2(s,c)/pi,(20 if side<0 else 272)+216*(1-h)),blend('head',ear,weight**2*(3-2*weight))
        start=len(m.p)
        m.loft(rows,pinna,side>0,n=m.n)
        m.ear_strips=getattr(m,'ear_strips',[])
        m.ear_strips.append(((start,len(m.p)),1248,1520))
    rng=np.random.default_rng(815)
    for side in [-1,1]:
        count=[725,203,20][m.lod] if not dog else [155,48,6][m.lod]
        for k in range(count):
            v=rng.uniform(716,875) if dog else rng.uniform(635,899)
            row=np.array([np.interp(v,[r[0] for r in head[::-1]],[r[i] for r in head[::-1]]) for i in range(5)])
            a=rng.uniform(1.14,1.75)
            p,_,_=face(row,cos(a),side*sin(a))
            root=np.array(p)
            root[2]-=side*.002
            length=rng.uniform(.006,.019) if dog else rng.uniform(.008,.029)
            direction=np.array([-1,rng.uniform(-.84,-.12),side*rng.uniform(.22,.48)])
            end=root+direction*length
            width=rng.uniform(.0006,.0016)*(1+m.lod)
            u=(p[0]-1.68*scale)/factor+x0-18
            tint=(u,v)
            idx=len(m.p)
            m.fur.append((idx,side))
            for off in [(0,-width,0),(0,width,0),(0,0,side*width)]:
                m.vertex(root+off,(u+off[1]*330,tint[1]+off[2]*370),'head')
            m.vertex(end,(u+5,tint[1]+7),'head')
            for tri in [(0,1,2),(0,3,1),(1,3,2),(2,3,0)]:
                m.faces.append(tuple(idx+j for j in (tri if side>0 else tri[::-1])))
    if dog and m.lod<2:
        from ear_fur import groom
        groom(m)
    limbs(m,dog,scale,neck)
    fair(m)
    if dog and m.lod==2:round_breast(m)
    if m.lod<2:
        fit_ruff(m)

def round_breast(m):
    """Give the ventral strip a rounded cross section without moving the leg ports."""
    rings=m.breast_rows
    m.breast_shading=[]
    strip={i for row in rings for i in row}
    rows=[]
    split={}
    for row,slope in zip(rings,[0.,.08,.56,.04]):
        a,b,c=row
        center=np.array(m.p[b])
        sides=[]
        for outer in (a,c):
            edge=np.array(m.p[outer])
            wing=[b]
            for t in (1/3,2/3):
                # Measure height relative to the local slope of the brisket.
                # Keep the tangent horizontal at the midline in that plane.
                q=center+(edge-center)*t
                q[1]+=(t*t-t)*(edge[1]-center[1]-slope*(edge[0]-center[0]))
                uv=(1-t)*np.array(m.uv[b])+t*np.array(m.uv[outer])
                skin=np.zeros(len(m.bones))
                for i,w in [(b,1-t*t),(outer,t*t)]:
                    np.add.at(skin,m.j[i],w*np.array(m.w[i]))
                m.breast_shading.append((len(m.p),b,outer,t))
                wing.append(len(m.p))
                m.vertex(q,uv*[1536,1024],{name:w for name,w in zip(m.bones,skin) if w>0})
            wing.append(outer)
            split[b,outer]=wing
            split[outer,b]=wing[::-1]
            sides.append(wing)
        rows.append(sides[0][::-1]+sides[1][1:])
    faces=[]
    for face in m.faces:
        if all(i in strip for i in face):continue
        for j in range(3):
            edge=(face[j],face[(j+1)%3])
            if edge in split:
                line=split[edge]
                faces.extend((a,b,face[(j+2)%3]) for a,b in zip(line,line[1:]))
                break
        else:faces.append(face)
    for left,right in zip(rows,rows[1:]):
        for j in range(len(left)-1):
            a,b=left[j:j+2]
            c,d=right[j:j+2]
            faces.extend([(a,c,b),(b,c,d)] if j<3 else [(a,c,d),(a,d,b)])
    assert len(faces)==len(m.faces)+32
    m.faces=faces

def fit_ruff(m):
    """Replace analytic throat anchors after smoothing the shoulder ports."""
    _,first=m.coat_range
    faces=np.asarray([tri for tri in m.faces if max(tri)<first])
    points=np.asarray(m.p)[faces]
    tex=np.asarray(m.uv)[faces]*[1536,1024]
    a,b,c=points.transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.linalg.norm(normal,axis=1)
    normal/=area[:,None]
    x,y,z=points.mean(axis=1).T
    u,v=tex.mean(axis=1).T
    dog=m.name=="wild-dog"
    keep=(x>.55)&(x<.845)&(y<.93)&(abs(u-1792)<100)&(normal[:,1]<-.12)
    if dog:
        keep=(x>.412)&(x<.633)&(y<.675)&(abs(u-1792)<98)&(normal[:,1]<-.12)
    weight=area*keep
    rng=np.random.default_rng(4461)
    for k,tri in enumerate(rng.choice(len(faces),[550,150 if dog else 140][m.lod],p=weight/weight.sum())):
        start=first+4*k
        assert m.tufts[k][0]==start
        bc=.16+.52*rng.dirichlet([1.,1.,1.])
        n=normal[tri]
        root=bc@points[tri]
        uv=bc@tex[tri]
        # Sweep down and back, with shorter hairs next to the foreleg.
        down=np.array([-.47,-1.,root[2]*.84+rng.uniform(-.16,.16)])
        along=down-n*(n@down)
        along/=np.linalg.norm(along)
        across=np.cross(n,along)
        flow=along+n*rng.uniform(.41,.79)
        length=rng.uniform(.022,.052)*(.74+.26*np.clip((root[0]-.55)/.21,0,1))
        width=rng.uniform(.00071,.00172)*(1+.56*m.lod)
        if dog:
            length=rng.uniform(.013,.030)*(.78+.22*np.clip((root[0]-.415)/.158,0,1))
            width*=.68
        w=np.zeros(len(m.bones))
        for idx,part in zip(faces[tri],bc):
            np.add.at(w,m.j[idx],part*np.asarray(m.w[idx]))
        order=np.argsort(-w)[:4]
        m.tufts[k]=(start,n)
        for j in range(4):
            s,t=cos(j*2*pi/3),sin(j*2*pi/3)
            m.p[start+j]=root-(.0026 if dog else .0036)*n+width*(along*s+across*t) if j<3 else root+length*flow
            patch=uv+([s,t] if j<3 else [root[2]*8,-length*206])
            m.uv[start+j]=tuple(patch/[1536,1024])
            m.j[start+j]=order.tolist()
            m.w[start+j]=(w[order]/w[order].sum()).tolist()

def torso_ports(m,body,torso,dog):
    # Omit four rectangular patches of the flank and belly. The boundary
    # vertices will also carry the top ring of each limb.
    m.smooth_ids=set()
    rows=smooth(body,m.steps)
    n=[36,24,16][m.lod]
    xs=np.array(rows)[:,0]
    def index(x):return int(abs(xs-x).argmin())
    skip=set()
    ports={}
    for front in (True,False):
        a,b=(index(.51),index(1.12)) if front else (index(-1.34),index(-.68))
        if m.name=='elephant':
            a,b=(index(.49),index(1.36)) if front else (index(-1.62),index(-.66))
        for side in (-1,1):
            def cell(i,j):return i,(j if side>0 else n//2-j)%n
            lo,hi=-n//4+1,round(n*.05)
            for i in range(a,b):
                for j in range(lo,hi):skip.add(cell(i,j if side>0 else j+1))
            edge=([(b,j) for j in range(lo,hi)]+[(i,hi) for i in range(b,a,-1)]+
                  [(a,j) for j in range(hi,lo,-1)]+[(i,lo) for i in range(a,b)])
            ports[front,side]=[(math.atan2(2*(j-lo)/(hi-lo)-1,2*(i-a)/(b-a)-1)%(2*pi),cell(i,j)) for i,j in edge]
    ids={}
    def vertex(i,j):
        key=i,j%n
        if key not in ids:
            t=2*pi*key[1]/n
            ids[key]=len(m.p)
            m.vertex(*torso(rows[i],cos(t),sin(t)))
        return ids[key]
    for i in range(len(rows)-1):
        for j in range(n):
            if (i,j) in skip:continue
            a,b,c,d=vertex(i,j),vertex(i,j+1),vertex(i+1,j),vertex(i+1,j+1)
            m.faces.extend([(a,c,b),(b,c,d)])
    last=len(rows)-1
    for j in range(1,n-1):
        m.faces.extend([(vertex(0,0),vertex(0,j),vertex(0,j+1)),
                        (vertex(last,0),vertex(last,j+1),vertex(last,j))])
    if m.name=="wild-dog" and m.lod==2:
        m.breast_rows=[[ids[index(x),3*n//4+delta] for delta in (-1,0,1)]
                       for x in (.06,.46,.82,1.08)]
    m.ports={k:sorted((t,ids[key]) for t,key in edge) for k,edge in ports.items()}

def attach_limb(m,rows,leg,front,side,scale,name,neck,dog):
    n=m.n
    base=len(m.p)
    limit=(1.13 if front else .74) if m.name=='elephant' else .91
    lower=rows[:next(i for i,r in enumerate(rows) if r[0]>limit)]
    m.loft(lower,leg,True)
    if m.name=='tiger':
        m.sleeves=getattr(m,'sleeves',[])
        m.sleeves.append((base+3*m.steps*n,len(m.p),side,front))
    del m.faces[-2*(n-2)+1::2]
    ring=len(m.p)-n
    rim=m.ports[front,side]
    angles=np.array([r[0] for r in rim])
    def flank(pos):
        x,y,z=np.asarray(pos)/scale
        hi,lo,w,u,v0,v1=[np.interp(x,neck[:,0],column) for column in neck.T[1:]]
        a=np.clip((y-lo)/(hi-lo),0.,1.)
        if m.name=='elephant':
            return np.array([min(u,427+x*108)+7*z/w,v1+(v0-v1)*a])
        return np.array([u+side*12*math.sqrt(a*(1-a)),v1+(v0-v1)*a])
    # Use the same projection as the body at the join, splitting only UVs.
    copies={}
    for _,idx in rim:
        copies[idx]=len(m.p)
        m.vertex(m.p[idx],flank(m.p[idx]),'body')
        m.j[-1]=m.j[idx].copy()
        m.w[-1]=m.w[idx].copy()
        m.seams.append((idx,len(m.p)-1))
    def position(i):return np.asarray(m.p[rim[i%len(rim)][1]])
    prev=[ring+(side*i)%n for i in range(n)]
    theta=np.arange(n)*2*pi/n
    def connect(first,ta,second,tb):
        i=j=0
        while i<len(first) or j<len(second):
            a=first[i%len(first)];b=second[j%len(second)]
            if j==len(second) or (i<len(first) and ta[(i+1)%len(first)]+(2*pi if i+1==len(first) else 0)<=tb[(j+1)%len(second)]+(2*pi if j+1==len(second) else 0)):
                i+=1
                tri=(a,b,first[i%len(first)])
            else:
                j+=1
                tri=(a,b,second[j%len(second)])
            m.faces.append(tri if side>0 else tri[::-1])
    m.relax_uv=getattr(m,"relax_uv",set())
    if m.name in ('tiger','wild-dog') and not front:
        m.thigh_stations=neck
        m.thigh_angles=getattr(m,'thigh_angles',{})
    origin=prev
    charts=[origin]
    steps=[7,5,3][m.lod]
    for k in range(1,steps):
        t=k/steps
        current=[]
        for j,angle in enumerate(theta):
            idx=origin[j]
            h=np.searchsorted(angles,angle,side='right')-1
            fraction=((angle-angles[h])%(2*pi))/((angles[(h+1)%len(rim)]-angles[h])%(2*pi))
            target=position(h)*(1-fraction)+position(h+1)*fraction
            p=np.asarray(m.p[idx])
            q=p*(1-t)+target*t
            # Broad quadriceps, narrower inner thigh and a rounded shoulder.
            bulk=(.057 if front else .068)*(.9 if dog else 1.)
            q+=scale*bulk*sin(t*pi)*np.array([cos(angle),0.,side*sin(angle)*(.73 if sin(angle)>0 else .08)])
            uv=np.array(m.uv[idx])*[1536,1024]
            if m.name in ('tiger','wild-dog') and not front:m.thigh_angles[len(m.p)]=(sin(angle),t)
            end=flank(target)
            strength=t*t*(3-2*t)
            uv=uv*(1-strength)+end*strength
            current.append(len(m.p))
            m.vertex(q,uv,blend(name,'body',t))
        charts.append(current)
        connect(prev,theta,current,theta)
        prev=current
    connect(prev,theta,[copies[i] for _,i in rim],angles)
    if m.name=="tiger" and not front:
        m.hips=getattr(m,"hips",[])
        m.hips.append((charts,angles,[copies[i] for _,i in rim],[i for _,i in rim]))
    m.relax_uv.update(set(range(ring-n,len(m.p)))-set(copies.values()))
    m.smooth_ids.update(range(ring-n,len(m.p)))
    m.smooth_ids.update(copies.keys())


def fair(m):
    ids=np.array(sorted(m.smooth_ids))
    vertices=np.array(m.p)
    f=np.array(m.faces)
    canonical=np.arange(len(vertices))
    for a,b in m.seams:canonical[b]=a
    f=canonical[f]
    ids=np.unique(canonical[ids])
    active=np.isin(f,ids).any(1)
    f=f[active]
    neighbors={}
    for tri in f:
        for a in tri:neighbors.setdefault(a,set()).update(tri)
    pairs=np.array([(i,j) for i in ids for j in neighbors[i] if i!=j])
    i,j=pairs.T
    total=np.bincount(i,minlength=len(vertices))[ids,None]
    weights=np.zeros((len(vertices),len(m.bones)))
    for a in np.unique(f):
        for b,w in zip(m.j[a],m.w[a]):weights[a,b]+=w
    for data,steps in [(vertices,5),(weights,12)]:
        for _ in range(steps):
            acc=np.zeros_like(data)
            np.add.at(acc,i,data[j])
            data[ids]+=.52*(acc[ids]/total-data[ids])
    for a in m.smooth_ids:
        m.p[a]=vertices[canonical[a]]
        w=weights[canonical[a]]
        order=np.argsort(-w)[:4]
        m.j[a]=order.tolist()
        m.w[a]=(w[order]/sum(w[order])).tolist()

    # Relax UVs on the bridge with the limb and coat edges pinned.
    idx=np.array(sorted(m.relax_uv))
    f=np.array(m.faces)
    sel=f[np.isin(f,idx).any(1)]
    pairs=np.vstack((sel[:,[0,1]],sel[:,[1,2]],sel[:,[2,0]]))
    i,j=pairs[np.isin(pairs[:,0],idx)].T
    uv=np.array(m.uv)
    strength=np.linalg.norm(np.array(m.p)[i]-np.array(m.p)[j],axis=1)**(-1.3)
    total=np.bincount(i,weights=strength,minlength=len(uv))[idx,None]
    for _ in range(24):
        acc=np.zeros_like(uv)
        np.add.at(acc,i,uv[j]*strength[:,None])
        uv[idx]+=.65*(acc[idx]/total-uv[idx])
    for a in idx:
        u,v=.49*uv[a]+.51*np.array(m.uv[a])
        if m.name=='tiger' and a in m.thigh_angles:
            x,y,z=vertices[a]/.53
            table=m.thigh_stations
            hi,lo,width,side_u,top,bottom=[np.interp(x,table[:,0],col) for col in table.T[1:]]
            # Let the back stripes descend onto the thigh before they
            # sweep towards the hock. Follow the flank at the upper join.
            drop=np.clip((1.63-y)/.763,0.,1.)**1.12
            band=np.clip((1.68-y)/.45,0.,1.)
            vv=(1-band)*(top+(hi-y)*(bottom-top)/(hi-lo))+band*(301-(y-.867)*219)
            uu=side_u+6*z/width-122*drop
            edge=np.interp(vv,[100,150,200,240,280,315],[447,422,405,397,386,367])
            uu=edge+.5*(uu-edge+math.hypot(uu-edge,13))
            right=np.interp(vv,[130,180,220,250,280,301],[680,625,560,530,501,482])
            uu=right-.5*(right-uu+math.hypot(right-uu,15))
            outward,t=m.thigh_angles[a]
            mix=np.clip((outward+.42)/.81,0.,1.)*min(1.,t*5,(1.-t)*3.1)
            u+=mix*(uu/1536-u)
            v+=mix*(vv/1024-v)
        if m.name=='wild-dog' and m.p[a][0]<-.2:
            if a in m.thigh_angles:
                # Project the outer coat down the actual leg, retaining the
                # original coordinates at the belly, hock and dorsal join.
                x,y,z=vertices[a]/.40
                outward,t=m.thigh_angles[a]
                levels=[.84,1.01,1.24,1.51,1.75,1.92]
                center=np.interp(y,levels,[-1.01,-.925,-.942,-1.02,-1.042,-1.03])
                uu=np.interp(y,levels,[528,555,571,596,621,625])+166*(x-center)+14*z
                vv=np.interp(y,levels,[291,263,222,170,132,111])
                mix=np.clip((outward+.56)/.81,0.,1.)*min(1.,t*5,(1.-t)*3.3)
                u+=mix*(uu/1536-u)
                v+=mix*(vv/1024-v)
            # Keep the rear thigh inside the coat silhouette on the source sheet.
            edge=np.interp(v*1024,[120,155,190,240,265,290,320,345],
                           [556,539,521,503,500,490,468,452])
            d=u*1536-edge
            u=(edge+.5*(d+math.hypot(d,12)))/1536
        if m.name=='elephant' and m.p[a][0]<-.45:
            # Follow the narrowing inside edge of the hind leg below the belly.
            edge=np.interp(v*1024,[550,582,602,622,640,664,692,734],
                           [410,330,238,201,186,167,154,147])
            d=u*1536-edge
            u=(edge+.5*(d-math.hypot(d,11)))/1536
        m.uv[a]=(u,v)

    if m.name in ('tiger','wild-dog'):
        # Ease local changes in stripe direction, keeping the rim fixed.
        hip=np.array(sorted(m.thigh_angles))
        coat=np.asarray(m.uv)
        sums=np.bincount(i,weights=strength,minlength=len(coat))[hip,None]
        for _ in range([6,3,1][m.lod]):
            acc=np.zeros_like(coat)
            np.add.at(acc,i,coat[j]*strength[:,None])
            coat[hip]+=.56*(acc[hip]/sums-coat[hip])
        for a in hip:m.uv[a]=tuple(coat[a])

def limbs(m,dog,scale,neck):
    for front in [True,False]:
        if dog and front:
            rows=[(.009,.095,.104,887,465,935),(.045,.09,.158,884,457,935),(.09,.06,.125,883,451,918),(.15,0,.072,886,439,908),(.32,-.025,.063,887,408,904),(.56,-.022,.069,885,354,908),(.79,-.04,.088,883,310,913),(.98,-.07,.124,879,278,924),(1.21,-.06,.168,878,230,953),(1.43,.0,.194,879,192,969),(1.66,.025,.175,899,158,964),(1.85,.02,.06,906,130,953)]
        elif dog:
            rows=[(.009,.075,.10,418,463,451),(.046,.075,.152,414,455,451),(.1,.02,.11,415,448,435),(.2,-.056,.063,424,427,441),(.45,-.165,.069,442,374,454),(.535,-.19,.081,449,354,469),(.64,-.134,.089,473,335,497),(.84,.02,.13,505,291,551),(1.01,.105,.184,502,268,578),(1.24,.088,.255,510,227,611),(1.51,.01,.287,542,171,617),(1.75,-.012,.191,565,137,621),(1.88,0,.049,588,114,616)]
        elif front:
            rows=[(.009,.084,.133,1086,473,1160),(.048,.082,.19,1084,462,1167),(.101,.063,.17,1087,452,1143),(.16,.01,.109,1080,431,1123),(.29,-.027,.089,1074,399,1120),(.56,-.02,.103,1063,351,1125),(.8,-.051,.13,1073,311,1129),(1.03,-.11,.173,1064,265,1133),(1.26,-.072,.211,1041,216,1136),(1.52,0,.243,1022,155,1151),(1.75,.045,.206,1037,109,1159),(1.945,.066,.065,1078,71,1110)]
        else:
            rows=[(.009,.09,.127,345,476,401),(.049,.093,.19,340,468,410),(.105,.07,.156,342,454,393),(.201,-.01,.099,344,431,373),(.389,-.117,.096,349,393,375),(.54,-.17,.109,356,362,389),(.679,-.105,.128,386,344,430),(.867,.045,.188,412,301,482),(1.028,.122,.251,430,255,531),(1.21,.104,.315,449,219,571),(1.44,.026,.338,477,164,591),(1.68,-.008,.285,487,120,591),(1.855,-.01,.219,514,78,585),(2.01,0,.065,539,63,565)]
        for side in [-1,1]:
            name=('fore' if front else 'hind')+str(-side)
            def leg(r,c,s):
                y,dx,width,l,v,h=r
                # Carry the carpal mass through to the heel. Tuck the shoulder into the ribcage.
                width*=np.interp(y,[0,.14,.31,.62,.95,1.45,1.9],
                    [1,1.10,1.13,1.08,1,1,1] if dog else
                    [1.08,1.28,1.47,1.46,1.32,1.19,1] if front else
                    [1.06,1.18,1.24,1.19,1.08,1,1])
                x=(.82 if front else -1.03)+dx+width*c
                if dog:
                    # Leave room for the knuckles in front of the pad.
                    x-=.045*max(c,0.)**2*math.exp(-((y-.054)/.066)**2)
                else:
                    # Keep the metacarpal pad behind the toe crowns.
                    x-=.066*max(c,0.)**1.5*math.exp(-((y-.061)/.079)**2)
                z=side*(.236 if dog else .29)+s*width*(.73 if y>.15 else .79)
                z-=side*np.interp(y,[.93,1.28,1.65,1.9],[0,.024,.061,.12])
                if y>.955:b=blend(name,'body',(y-1.27)/.51)
                elif y>.45:b=blend(name+'lower',name,(y-.73)/.43)
                else:b=blend(name+'foot',name+'lower',(y-.13)/.17)
                u=(l+h+c*(h-l))/2
                # Register the shoulder patches to the adjoining flank.
                if front and y>1.04:
                    hi,lo,span,tu,top,bottom=[np.interp(x,neck[:,0],column) for column in neck.T[1:]]
                    vertical=np.clip((2*y-hi-lo)/(hi-lo),-1,1)
                    strength=np.clip((y-1.04)/.32,0.,1.)
                    strength=strength**2*(3-2*strength)
                    lateral=side*np.sqrt(1-vertical**2)
                    u+=(tu+6*lateral-u)*strength
                    v+=((top+bottom-vertical*(bottom-top))*.5-v)*strength
                return (scale*x,scale*y,scale*z),(u,v),b
            attach_limb(m,rows,leg,front,side,scale,name,neck,dog)
            # Four padded digits with a shorter outer pair. Share the foot transform.
            for digit in (-1.5,-.5,.5,1.5):
                outer=abs(digit)>1
                size=(.78 if dog else 1.)*(1 if front else .97)
                base=(.82 if front else -1.03)+size*(.207 if outer else .247)
                lateral=side*((.236 if dog else .29)+digit*.073*size)
                def pad(r,c,s):
                    y,w=r
                    x=base+size*(.093*c*w-.025*y)
                    z=lateral+size*.046*s*w
                    if not dog:
                        # Wide knuckles taper back under the metacarpus. Keep the
                        # light fringe near the ground and blend into the russet coat.
                        x=base+size*(.105*c*w-.071*y*y-.011*outer)
                        z=lateral+size*.054*s*w
                        # Round the rear of the knuckle toward the carpus.
                        x-=.024*size*y**3
                        u=(1124 if front else 367)+14*c*w-5*y+digit*2.3
                        v=(478 if front else 475)-29*y-5*s*w
                        return (scale*x,scale*(.009+size*(.116-.012*outer)*y),scale*z),(u,v),name+'foot'
                    x=base+size*(.087*c*w-.047*y*y-.011)
                    z=lateral+size*(.047*s*w+.004*digit*side*c)
                    h=.009+size*(.128-.017*outer+.003*digit)*y
                    return (scale*x,scale*h,scale*z),(1057+22*c*w+7*s+digit*4,426-82*y),name+'foot'
                if dog:
                    profile=[(0.,.74),(.21,.96),(.47,1.),(.79,.81),(1.,.32)]
                    if m.lod:profile.pop(1)
                    m.loft(profile,pad,True,n=[8,7,5][m.lod],steps=1)
                    # Curved keratin shell embedded in the front of each digit.
                    def nail(r,c,s):
                        t,w=r
                        # A short, broad root recedes into the fur.
                        x=base+size*(.031+(.071+.0016*digit)*t+(.018 if front and outer else 0.)*(1.-t))
                        h=.009+size*(.056-.007*outer-.007*t-.031*t*t+.016*c*w)
                        z=lateral+size*(.012*s*w+side*digit*(.003+.005*t))
                        return (scale*x,scale*h,scale*z),(1148+49*t,372+22*c+6*s),name+'foot'
                    profiles=[[(0.,.87),(.57,.91),(1.,.17)],
                              [(0.,.85),(.48,.91),(1.,.15)],[(0.,1.),(1.,.23)]]
                    m.loft(profiles[m.lod],nail,n=[6,5,3][m.lod],steps=1)
                else:
                    m.loft([(0,.64),(.23,.96),(.54,1),(.83,.76),(1,.18)],pad,True,n=[11,8,5][m.lod],steps=1)
    if dog:
        rows=[(-1.22,1.75,.072,575,131,17),(-1.44,1.71,.082,513,143,19),(-1.68,1.58,.117,458,167,23),(-2.02,1.51,.132,397,172,27),(-2.33,1.52,.137,324,173,24),(-2.57,1.46,.108,266,185,16),(-2.71,1.39,.032,245,198,4)]
    else:
        rows=[(-1.26,1.85,.089,480,80,14),(-1.48,1.72,.097,424,119,16),(-1.67,1.49,.088,378,166,16),(-1.92,1.24,.081,329,212,18),(-2.28,1.02,.075,257,250,16),(-2.58,.911,.07,187,282,14),(-2.88,.91,.078,99,286,14),(-3.054,.936,.073,55,285,16),(-3.137,.921,.012,34,290,6)]
    def tail(r,c,s):
        x,y,w,u,v,radius=r
        return (scale*x,scale*(y+w*s),scale*w*c),(u,v-radius*s),'tail'
    start=len(m.p)
    m.loft(rows,tail,n=m.n//2)
    m.tail_range=(start,len(m.p))

if __name__=='__main__':
    for name in ['tiger','wild-dog']:
        for lod in range(3):
            model=Model(name,lod)
            cat(model)
            model.save()
