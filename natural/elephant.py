from build import Model,blend,here,subprocess,os,smooth,np,torso_ports,attach_limb,fair
import math
import random
def elephant(m):
    body=[(-2.04,2.01,1.65,.13,66,350,473),(-1.91,2.49,1.31,.45,100,296,509),
          (-1.62,2.87,.97,.70,161,236,543),(-1.27,3.04,.98,.819,240,205,596),
          (-.95,3.06,1.01,.876,315,204,591),(-.53,2.99,1.08,.91,382,216,578),
          (0,3.02,1.15,.914,438,214,552),(.49,3.14,1.25,.84,511,192,533),
          (.88,3.22,1.32,.772,567,177,506),(1.16,3.19,1.38,.668,622,172,466),
          (1.36,3.07,1.54,.49,669,187,431),(1.48,2.95,1.75,.38,703,204,409),(1.545,2.82,1.986,.283,741,219,392),(1.57,2.72,2.18,.185,765,242,372),(1.58,2.54,2.34,.06,780,270,346)]
    def torso(r,c,s):
        x,t,b,w,u,v0,v1=r
        return (x,(t+b+s*(t-b))/2,w*c),(min(u,427+x*108)+c*7,(v0+v1-s*(v1-v0))/2),blend('body','head',(x-.95)/.69)
    m.seams=[]
    torso_ports(m,body,torso,False)
    m.rump_end=len(m.p)
    def breast(p,uv):
        x,y,z=p
        if not uv:return x>1.18 and y<2.28
        return 407+z*167,429-(y-1.3)*169
    m.panels.append((0,len(m.p),breast))
    head=[(1.05,2.94,2.05,.41,682,169,361),(1.33,3.16,1.98,.605,742,168,385),
          (1.55,3.21,1.97,.625,800,172,404),(1.75,3.18,1.95,.596,848,185,410),
          (1.89,3.11,1.94,.565,881,196,426),(2.02,2.94,1.88,.48,903,243,427),
          (2.14,2.71,1.92,.383,914,291,430),(2.23,2.46,2.03,.253,922,358,426),
          (2.26,2.28,2.12,.10,928,389,424)]
    if m.lod==0:
        # Bake one continuous side chart, with the frontal projection
        # feathered into it at the bridge and above the orbits.
        stations=np.array(smooth(head,40))
        grid=1.05+(np.arange(520)-12)*1.21/495
        np.column_stack([grid]+[np.interp(grid,stations[:,0],col) for col in stations.T[1:]]).astype('<f4').tofile('/private/tmp/elephant-skull.bin')
    def skull(r,c,s):
        x,t,b,w,u,v0,v1=r
        return (x,(t+b+s*(t-b))/2,w*c),(716+495*(x-1.05)/1.21,798-380*math.asin(s)/math.pi),'head'
    start=len(m.p)
    n=[40,28,20][m.lod]
    m.loft(head[:6],skull,True,n=n)
    # Leave the anterior rim open for the transition to the trunk.
    del m.faces[-2*(n-2)+1::2]
    brow=len(m.p)-n
    m.eye_surface=(start,len(m.p))
    for side in [-1,1]:
        # Inner edge stays on the skull as the free margin folds outward.
        rows=[
            (1.775,1.376,1.41,.757,750,463,771),
            (1.82,1.222,1.48,.829,700,439,789),
            (1.964,.981,1.54,.957,664,409,786),
            (2.153,.72,1.575,1.104,618,372,781),
            (2.34,.47,1.583,1.23,569,337,775),
            (2.56,.349,1.576,1.315,538,285,765),
            (2.78,.364,1.554,1.34,544,233,758),
            (2.974,.493,1.522,1.266,571,187,755),
            (3.112,.632,1.485,1.15,590,169,749),
            (3.197,.769,1.439,1.032,615,158,729),
            (3.246,.937,1.367,.887,637,151,706),
            (3.268,1.081,1.267,.752,647,149,690),
            (3.274,1.146,1.186,.67,655,148,673)]
        if m.lod==0 and side==-1:
            # Bake from the same section widths as the mesh.
            profile=np.array(smooth(rows,64))
            heights=3.28-(np.arange(360)+.5-15)/220
            np.stack([np.interp(heights,profile[:,0],col) for col in profile.T[1:3]],1).astype('<f4').tofile('/private/tmp/pinna-width.bin')
            subprocess.run([godot,'--headless','--path',str(here),'--log-file','/private/tmp/ele-eye.log','--script','res://sources/elephant_eye.gd'],check=True)
        def ear(r,c,s):
            y,l,h,w,u,v,v1=r
            free=(1-c)*.5
            x=h+(l-h)*free
            fold=math.sin(free*math.pi)
            lip=math.exp(-((y-3.115)/.109)**2)
            # The upper insertion arcs into the temporal region below the crown.
            inner=.497-.188*math.exp(-((y-3.14)/.24)**2)
            # Keep sections ordered as the blade tapers. Apply the tilt in
            # physical space so the two faces cannot cross at the end caps.
            taper=min(1.,(h-l)/.68)
            taper=taper*taper*(3.-2.*taper)
            center=(w+inner)*.5
            z=center+(w-inner)*(free-.5)*min(1.,(h-l)/.64)
            z+=fold*taper*(.11+.042*math.sin(y*7.9+free*3))
            z+=s*min(1.,(h-l)/.4)*(.025+.048*(1-free))
            scallop=math.sin(18*y+.7*side)+.5*math.sin(35*y+side)
            z+=.017*taper*free**3*scallop
            x+=.051*taper*free**4*math.cos(6*y)+.025*taper*fold*math.sin(y*13-free*4)
            x+=taper*(lip*fold*.089+.02*math.sin(21*y)*free**4)
            # Fan shallow pleats from the attachment and curl the outer rim.
            span=(y-2.48)/(.45+.62*free)
            rib=math.sin(span*23+side*1.43+2.3*free+.5*math.cos(9*free))
            pleat=(.018*rib+.007*math.sin(37*span+side+free*6))*taper*free**1.8
            notch_y=2.62 if side<0 else 2.87
            notch=math.exp(-((y-notch_y)/.053)**2)*free**9
            z+=pleat-.035*notch
            x+=.76*pleat+.042*notch
            rim=max(0.,min(1.,(1.38-x)/.97))
            y+=.014*math.sin(17*x+5*y)*rim**3
            y-=.175*max(0,min(1,(y-2.72)/.54))*max(0.,min(1.,(1.05-z)/.58))
            y+=.11*max(0,min(1,(2.14-y)/.37))*math.exp(-((z-.39)/.29)**2)
            # Curl the low free margin away from the moving shoulder.
            clearance=math.exp(-((y-1.85)/.145)**2-((x-1.23)/.22)**2)
            z+=.033*clearance
            attachment=max(0,min(1,(math.hypot(x-1.54,z-.48)-.018)/.49))
            attachment=attachment*attachment*(3-2*attachment)
            # Keep a nonzero chart width down to the curled lower margin.
            vv=145+220*(3.28-r[0])+.25*s
            off=118*(1.59-h+(h-l)*free)
            return (x,y,side*z),((1366 if side<0 else 1185)-side*off,vv),blend('head','ear'+str(-side),attachment)
        m.loft(rows,ear,side>0)
        # The cheek overlaps the back of the socket. Roll the lip inward
        # over the ivory, then taper to a worn, slightly oblique end.
        tusk=[(-.10,.079),(-.017,.169),(.073,.136),(.137,.119),
              (.154,.111),(.158,.104),(.185,.104),(.27,.099),(.43,.082),
              (.59,.066),(.74,.050),(.87,.034),(.977,.015),(1.,.0045)]
        sides=m.n//2
        start=len(m.p)
        def ivory(r,c,s):
            t,w=r
            wear=1. if side<0 else 0.
            # Different curvature and tip wear on the two sides.
            f=t-.043*wear*max(0,t)**3
            u=1-f
            x=1.75*u*u+2*2.16*u*f+2.849*f*f
            y=2.101*u*u+2*1.358*u*f+1.47*f*f+.026*side*max(0,t)**3
            pitch=math.atan2(-.743*u+.112*f,.41*u+.689*f)
            cp,sp=math.cos(pitch),math.sin(pitch)
            yaw=math.atan(.195*cp)
            # Orient the ring in the normal plane of the curved tusk.
            z=side*(.292+.195*(x-1.75))+.012*max(t,0)**2
            roll=math.exp(-((t-.142)/.096)**2)
            offset=-side*c*w*math.sin(yaw)+roll*(.033*s-.011*c*side-.018+.007*side*s*c)
            offset+=.003*max(0,t)**12*(s-.49*c)
            w*=1.+.054*roll*math.sin(3*math.atan2(s,c))+.31*wear*max(0,t)**12
            pos=(x-sp*s*w+cp*offset,y+cp*s*w+sp*offset,z+c*w*math.cos(yaw))
            j=(len(m.p)-start)%sides
            phase=(j+(sides//2 if side>0 else 0))%sides
            return pos,(300+318*t,14+100*phase/sides),'head'
        m.loft(tusk,ivory,True,n=sides)
        m.ivory=getattr(m,'ivory',[])
        m.ivory.append((start,len(m.p),sides))
        for front in [True,False]:
            name=('fore' if front else 'hind')+str(-side)
            rows=[(.005,.04,.195,536,887,643),(.045,.042,.31,534,881,642),(.125,.032,.319,532,873,643),(.202,.014,.279,541,859,628),(.316,-.02,.214,559,830,608),(.50,-.034,.198,559,779,613),(.78,-.026,.225,563,715,639),(1.12,.008,.264,565,632,662),(1.352,.042,.303,557,572,663),(1.76,.022,.355,539,487,653),(2.04,0,.36,542,415,626),(2.35,.029,.192,566,389,612),(2.49,.025,.044,570,380,589)] if front else [(.006,.05,.206,77,890,180),(.04,.041,.309,71,883,180),(.135,.032,.308,73,873,175),(.215,.005,.257,77,855,162),(.367,-.057,.219,82,813,143),(.728,-.095,.206,110,729,154),(.954,-.045,.257,113,686,181),(1.25,.049,.356,113,610,230),(1.62,.079,.438,108,513,285),(1.972,.04,.45,115,430,312),(2.248,.02,.33,129,355,307),(2.56,.025,.14,181,296,268),(2.63,.028,.025,205,275,248)]
            def leg(r,c,s):
                y,dx,w,l,v,h=r
                x=(.97 if front else -1.21)+dx+w*c
                z=side*(.50-.12*max(0,y-1.6))+s*w*.95
                bone=blend(name,'body',(y-1.47)/.84) if y>.955 else blend(name+'lower',name,(y-.7)/.51) if y>.52 else blend(name+'foot',name+'lower',(y-.15)/.24)
                return (x,y,z),((l+h+c*(h-l))/2,v),bone
            m.ankles=getattr(m,'ankles',[])
            m.ankles.append((len(m.p),len(m.p)+m.n*(1+(5 if front else 4)*m.steps),m.n,front))
            attach_limb(m,rows,leg,front,side,1.,name,np.asarray(body),False)
            # Shallow nail plates follow the front curvature of each pad.
            angles=[-.92,-.31,.31,.92] if front else [-.74,0,.74]
            pad=np.array(smooth(rows[:5],m.steps))
            # Concentric contours follow the pad instead of cutting a
            # vertical cylinder through it. Roll the outside ring into skin.
            profiles=[
                [(.14,.011),(.48,.010),(.78,.008),(.94,.004),(1.,.0005),(.98,-.010),(.72,-.025)],
                [(.23,.011),(.72,.009),(.95,.004),(1.,-.003),(.71,-.025)],
                [(.34,.011),(.84,.008),(1.,-.002),(.72,-.026)]]
            for theta in angles:
                def nail(row,c,s):
                    r,relief=row
                    # A flattened contact edge, rising arch and offset crown.
                    lateral=c*abs(c)**(-.20) if c else 0.
                    rise=s*abs(s)**(-.22 if s>0 else -.43) if s else 0.
                    a=lateral*r
                    b=rise*r
                    outer=abs(theta)
                    y=.080+.049*b+.003*a*math.sin(3.*theta)-.0035*outer*(1.+b)
                    angle=theta+(.252-.026*outer)*(a*(1.-.09*b)+.045*b*theta)
                    origin=np.interp(y,pad[:,0],pad[:,1])
                    surface=np.interp(y,pad[:,0],pad[:,2])
                    # Match the inscribed polygon at the reduced detail levels.
                    sector=2*math.pi/m.n
                    radial=surface*math.cos(sector*.5)/math.cos(angle%sector-sector*.5)
                    radial+=relief+.0013*b+.0009*math.sin(3.*theta+5.*a)*r
                    x=(.97 if front else -1.21)+origin+math.cos(angle)*radial
                    z=side*(.50+.95*math.sin(angle)*radial)
                    return (x,y,z),(1170+65*a+theta*17,86-y*490),name+'foot'
                m.loft(profiles[m.lod],nail,side<0,n=[22,16,10][m.lod],steps=1)
    fair(m)
    # The terminal ring is shared by the shaft and two recessed nasal passages.
    rows=[(.275,2.403,.086,888),(.30,2.392,.091,878),(.34,2.384,.084,862),(.44,2.355,.089,836),
          (.55,2.326,.096,800),(.81,2.296,.116,733),(1.16,2.309,.134,646),(1.49,2.341,.152,565),
          (1.65,2.339,.169,529)]
    def trunk(r,c,s):
        y,x,w,v=r
        k=np.interp(y,[.68,.813,.953,1.114,1.285,1.462,1.641,1.821],[11,10,9,8,7,6,5,4])
        b=int(k)
        pleat=1+.018*math.sin(76*y+.55*s+.32*math.sin(33*y))+.008*math.cos(117*y)
        radius=w*pleat
        # Opposed dorsal and ventral projections, with an asymmetric tip.
        end=max(0.,1-(y-.275)/.075)
        lift=end*(.052*max(0,c)**6+.041*max(0,-c)**5)
        center=1296-2*math.cos((v-510)*.011)
        half=min(w*201,18+max(0,865-v)*.13)
        u=center-half*s+.48*c
        return (x+c*radius+.16*lift,y-lift,s*radius),(u,v-9*end+1.2*s*c),blend('trunk'+str(b),'trunk'+str(b+1),k-b) if b<11 else 'trunk11'
    start=len(m.p)
    steps=[9,5,2][m.lod]
    m.loft(rows,trunk,True,n=n,steps=steps)
    del m.faces[-2*(n-2):]
    lower=len(m.p)-n
    m.shaft_range=(start,len(m.p))
    m.shaft_width=n
    tip=[]
    for i in range(start,len(m.p)):
        if i<start+n:
            tip.append(len(m.p))
            a=2*math.pi*(i-start)/n
            m.vertex(m.p[i],(1233+98*math.cos(a),728+98*math.sin(a)),'trunk11')
            m.seams.append((i,tip[-1]))
        j=(i-start)%n
        a=(j if j<=n//2 else j-n)*2/n
        m.uv[i]=((1450+72*a)/1536,(600+1024*m.uv[i][1]-529)/1024)
    # Turn the skull ellipse into horizontal trunk sections along a cubic.
    # The inside of the bend is much shorter than the brow.
    def chart(j,t):
        a=math.tau*(j if j<=n//2 else j-n)/n
        offset=np.interp(abs(a),[0.,1.25,math.pi],[0.,82.,131.])
        return (383+math.copysign(offset,a),670+320*t)
    bridge_start=len(m.p)
    prev=[]
    for j in range(n):
        idx=brow+(n//4-j)%n
        x,y,z=m.p[idx]
        prev.append(len(m.p))
        m.vertex((x,y,z),chart(j,0),'head')
        m.seams.append((idx,prev[-1]))
    rings=[24,15,8][m.lod]
    for i in range(1,rings+1):
        t=i/rings
        u=1-t
        current=[]
        for j in range(n):
            if i==rings:
                idx=lower+j
                current.append(len(m.p))
                m.vertex(m.p[idx],chart(j,1),'head')
                m.j[-1]=m.j[idx].copy()
                m.w[-1]=m.w[idx].copy()
                m.seams.append((idx,current[-1]))
                continue
            a=math.tau*j/n
            c,s=math.cos(a),math.sin(a)
            p=np.asarray(m.p[brow+(n//4-j)%n])
            q=np.asarray(m.p[lower+j])
            b=p+np.array([.12+.095*c,-.115*(1+c),-.082*s])
            d=q+np.array([-.018+.081*c,.338+.191*c,.092*s])
            x,y,z=u**3*p+3*u*u*t*b+3*u*t*t*d+t**3*q
            f=t*t*(3-2*t)
            k=max(0,min(11,(2.63-y)/.18))
            bone=int(k)
            w=blend('trunk'+str(bone),'trunk'+str(bone+1),k-bone)
            weights={name:amount*f for name,amount in w.items()}
            weights['head']=1-f
            current.append(len(m.p))
            m.vertex((x,y,z),chart(j,t),weights)
        for j in range(n):
            k=(j+1)%n
            m.faces.extend([(current[j],prev[j],current[k]),(current[k],prev[j],prev[k])])
        prev=current
    m.bridge_range=(bridge_start,len(m.p))
    # Loft each half of the rim into an oval tube. Opposite orientations
    # on the shared midline keep the septum and the two sockets watertight.
    m.inner_start=len(m.p)
    # The septum curves into the opposed tips along X. Give both
    # nostrils a common tangent where they meet the midline.
    def septum(x):
        return .256-.029*((x-2.403)/.086)**2
    bridge=[]
    for i in range(1,7):
        t=i/7
        bridge.append(len(m.p))
        m.vertex((2.317+.172*t,septum(2.317+.172*t),0),(1233+98*(2*t-1),728),'trunk11')
    for side in [1,-1]:
        arc=[tip[(i if side>0 else i+n//2)%n] for i in range(n//2+1)]
        arc+=bridge if side>0 else bridge[::-1]
        angles=[]
        for idx in arc:
            x,y,z=m.p[idx]
            angles.append(math.atan2((z-side*.034)/.023,(x-2.41)/.045))
        for level,(radius,depth) in enumerate([(1.32,-.012),(1.,-.014),(.85,-.004),(.73,.019),(.38,.057)]):
            ring=[]
            for a in angles:
                c,s=math.cos(a),math.sin(a)
                x=2.41+.040*radius*c-.32*depth+.006*s*side
                y=.27+depth-.012*radius*c*c
                z=side*.034+.022*radius*s*(1-.27*c)
                # Unwrap each socket into concentric ellipses inside the tip.
                u,v=np.asarray(m.uv[arc[len(ring)]])*[1536,1024]
                theta=math.atan2((v-728-side*39)/26,(u-1233)/50)
                scale=[1.12,1.,.79,.53,.26][level]
                uv=(1233+50*scale*math.cos(theta),728+side*39+26*scale*math.sin(theta))
                ring.append(len(m.p))
                m.vertex((x,y,z),uv,'trunk11')
            if level==0:
                # Roll the terminal rim into the nasal passages. Both halves
                # share the septum but have separate curved inner surfaces.
                rim=arc
                cuts=[5,3,2][m.lod]
                for step in range(1,cuts):
                    t=step/cuts
                    row=[]
                    for left,right in zip(rim,ring):
                        a,b=np.asarray(m.p[left]),np.asarray(m.p[right])
                        point=a*(1.-t)+b*t
                        lip=np.clip((.278-a[1])/.054,0.,1.)
                        blend_rim=np.clip((abs(a[0]-2.409)-.053)/.023,0.,1.) if abs(a[2])<.0001 else 1.
                        point[1]-=(.0035+.011*lip)*4*t*(1.-t)*blend_rim
                        point[0]+=(a[0]-2.409)*.033*lip*math.sin(math.pi*t)
                        if left in bridge:
                            roll=t*t*(1.7-.7*t)
                            point[1]=septum(point[0])+roll*(b[1]-septum(b[0]))
                        tex=((1.-t)*np.asarray(m.uv[left])+t*np.asarray(m.uv[right]))*[1536,1024]
                        row.append(len(m.p))
                        m.vertex(point,tex,'trunk11')
                    for j in range(len(arc)):
                        k=(j+1)%len(arc)
                        m.faces.extend([(arc[j],arc[k],row[j]),(arc[k],row[k],row[j])])
                    arc=row
            for j in range(len(arc)):
                k=(j+1)%len(arc)
                m.faces.extend([(arc[j],arc[k],ring[j]),(arc[k],ring[k],ring[j])])
            arc=ring
        for j in range(1,len(arc)-1):m.faces.append((arc[0],arc[j],arc[j+1]))
    m.inner_end=len(m.p)
    tail_begin=len(m.p)
    def tail(r,c,s):
        y,x,w,u,v=r
        return (x+c*w,y,w*s),(u+2*c,v),'tail'
    m.loft([(.575,-2.115,.009,35,748),(.676,-2.134,.024,34,716),
            (.82,-2.132,.03,34,692),(.965,-2.115,.021,37,647),
            (1.37,-2.16,.032,33,534),(1.87,-2.104,.045,35,435),
            (2.12,-1.961,.064,73,345),(2.26,-1.812,.04,92,328)],tail,True,n=m.n//2)
    m.tail_strip=(tail_begin,len(m.p),m.n//2)
    for i in range(tail_begin,len(m.p)):
        x,y,z=m.p[i]
        m.uv[i]=((714+534*(y-.575)/1.685)/1536,
                 (516+60*((i-tail_begin)%(m.n//2))/(m.n//2))/1024)
    rng=random.Random(73)
    for i in range([100,44,17][m.lod]):
        dx=rng.uniform(-.060,.058)
        dz=rng.uniform(-.045,.045)
        length=rng.uniform(.25,.446)
        root=rng.uniform(.887,.935)
        arc=rng.uniform(.018,.046)
        curl=rng.uniform(-.022,.022)
        def strand(row,c,s):
            t=row[0]
            width=(.005+.002*m.lod)*(1-.83*t)
            x=-2.119+dx*(.105+.895*t**.68)-arc*math.sin(t*3.55)
            return (x+width*c,root-length*t,dz*(.14+1.2*t)+curl*math.sin(4*t)+width*s),(31+c*2+dx*55,690+58*t),'tail'
        m.loft([(0.,),(.33,),(.72,),(1.,)],strand,n=5,steps=1)
godot=os.environ.get('GODOT','/Applications/Godot-4.7.2.app/Contents/MacOS/Godot')
for i in range(3):
    m=Model('elephant',i)
    elephant(m)
    m.save()
    from trunk_motion import shape
    shape(here/'assets'/m.name/m.file)
