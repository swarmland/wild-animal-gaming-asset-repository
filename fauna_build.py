import bpy as b, math, sys, os
from math import sin,cos,pi
from mathutils import Vector,Quaternion
import numpy as np
out=os.getcwd()
def build(species,lod):
    b.ops.wm.read_factory_settings(use_empty=True)
    scene=b.context.scene
    E,T,D=[species==s for s in ['elephant','tiger','wild-dog']]
    scale=1 if E else .53 if T else .40
    patches=[];verts=[]; faces=[]; colors=[]; weights=[]; bones={}
    def joint(name,p,parent='root'):
        bones[name]=(Vector(p),parent)
    joint('root',(0,0,0),None)
    joint('body',(0,0,1.5))
    joint('head',(1.10,0,2.12 if E else 1.7),'body')
    base=(.245,.215,.19) if E else (.76,.215,.026) if T else (.54,.259,.075)
    black=(.016,.012,.011); cream=(.93,.84,.65)
    def paint(p,c):
        x,y,z=p
        if c!=base:return c
        noise=sin(23*x+7*z+3*y)*sin(16*z-8*y+x)
        if E:return tuple(a*(.97+.09*noise+.045*sin(74*x+9*sin(z*6))) for a in c)
        if T:
            if z<1.24 and abs(x)<.82:return cream
            if z>1.04 and abs(sin(13*x+2.4*sin(3*z+x*3)+.42*sin(11*z)+y))<.26+.16*sin(19*x+3*z):return black
            if z<1.04 and abs(sin(17*z+3*x+2*y))<.27:return black
        if D:
            v=sin(x*6+3*y+sin(z*8))+cos(7*z+2*sin(x*5)+y)+.32*noise
            if v<-.78:return cream
            if v<.52:return black
        return tuple(a*(.97+.06*noise) for a in c)
    def loft(rows,bone,c=base,axis=0,n=None):
        n=n or [40,24,14][lod]
        first=len(verts)
        patches.append((first,len(rows),n,c,len(faces)))
        for k,(x,y,z,w,h) in enumerate(rows):
            for j in range(n):
                a=2*pi*j/n
                p=(x,y+w*cos(a),z+h*sin(a)) if axis==0 else (x+w*cos(a),y+h*sin(a),z)
                verts.append(p);colors.append(paint(p,c));weights.append(bone[k] if isinstance(bone,list) else bone)
                if k:
                    i=first+(k-1)*n+j;u=first+(k-1)*n+(j+1)%n
                    faces.append((i,u,u+n,i+n))
        faces.append(tuple(reversed(range(first,first+n))))
        faces.append(tuple(range(len(verts)-n,len(verts))))
    def oval(p,r,bone,c=base,n=None):
        count=n or [24,14,8][lod]
        x,y,z=p;a,w,h=r
        loft([(x-a*cos(t),y,z,w*sin(t),h*sin(t)) for t in np.linspace(.02,pi-.02,count)],bone,c,n=count*2)
    def tube(points,radii,bone,c):
        n=[18,12,8][lod];start=len(verts)
        patches.append((start,len(points),n,c,len(faces)))
        for k,p in enumerate(points):
            d=(Vector(points[min(k+1,len(points)-1)])-Vector(points[max(0,k-1)])).normalized()
            u=d.cross(Vector((0,1,0))).normalized();v=d.cross(u)
            for j in range(n):
                a=2*pi*j/n
                q=tuple(Vector(p)+radii[k]*(u*cos(a)+v*sin(a)))
                verts.append(q);colors.append(paint(q,c));weights.append(bone[k] if isinstance(bone,list) else bone)
                if k:
                    i=start+(k-1)*n+j;l=start+(k-1)*n+(j+1)%n
                    faces.append((i,l,l+n,i+n))
        faces.extend([tuple(reversed(range(start,start+n))),tuple(range(len(verts)-n,len(verts)))])
    if E:
        oval((-.17,0,1.98),(1.86,.92,1.02),'body')
        oval((1.53,0,2.37),(.77,.68,.86),'head')
        for s in [-1,1]:
            joint('ear'+str(s),(1.56,.48*s,2.65),'head')
            oval((1.19,.97*s,2.32),(.27,.73,.91),'ear'+str(s),(.225,.18,.16))
            tube([(1.93,.34*s,2.01),(2.28,.40*s,1.65),(2.68,.49*s,1.52),(3.02,.54*s,1.63),(3.18,.55*s,1.8)],[.122,.102,.076,.044,.005],'head',cream)
        points=[(2.10+.28*sin(k*.23)+.37*(k/12)**6,0,2.54-.18*k+.20*(k/12)**8) for k in range(13)]
        for k in range(12):joint('trunk'+str(k),points[k],'head' if not k else 'trunk'+str(k-1))
        tube(points,[.30-.017*k for k in range(13)],['trunk'+str(min(11,k)) for k in range(13)],base)
    else:
        rows=[(-1.48,1.59,.04,.05),(-1.35,1.58,.27,.34),(-1.09,1.56,.41,.48),(-.81,1.57,.39,.46),(-.39,1.6,.32,.36),(.08,1.56,.38,.47),(.54,1.54,.43,.55),(.89,1.57,.38,.52),(1.14,1.72,.32,.39),(1.41,1.88,.25,.28),(1.56,1.93,.12,.16)]
        loft([(x,0,z,w*(.79 if D else 1),h*(.87 if D else 1)) for x,z,w,h in rows],'body')
        oval((1.62,0,1.96),(.43,.31 if D else .42,.36 if D else .42),'head',black if D else base)
        oval((1.97,0,1.83),(.39 if D else .26,.195 if D else .30,.176),'head',black if D else cream)
        oval((2.30 if D else 2.19,0,1.89),(.082,.145,.083),'head',black)
        for s in [-1,1]:
            ear='ear'+str(s);joint(ear,(1.48,.22*s,2.15),'head')
            oval((1.44,.28*s,2.33 if D else 2.26),(.115,.19 if D else .14,.284 if D else .148),ear,black)
            oval((1.515,.28*s,2.355 if D else 2.27),(.056,.14 if D else .099,.218 if D else .113),ear,(.29,.155,.095))
            if T:oval((1.86,.238*s,1.81),(.26,.157,.15),'head',cream)
    for s in [-1,1]:
        x,y,z=(2.045,.47,2.49) if E else (1.909,.211,2.032) if D else (1.924,.285,2.036)
        oval((x,s*y,z),(.06,.053,.052),'head',black,10)
        oval((x+.032,s*(y+.025),z),(.029,.027,.032),'head',(.52,.225,.034),9)
        oval((x+.047,s*(y+.039),z),(.018,.017,.024),'head',black,8)
        oval((x+.055,s*(y+.049),z+.012),(.007,.007,.007),'head',cream,6)
    legs=[]
    for front in [True,False]:
        for s in [-1,1]:
            x=(.97 if front else -1.21) if E else (.82 if front else -1.03)
            y=s*(.50 if E else .236 if D else .29)
            name=('fore' if front else 'hind')+str(s);legs.append(name)
            joint(name,(x,y,1.72),'body')
            joint(name+'foot',(x,y,.19),name)
            if E:
                rows=[(.10,0,.279),(.27,0,.30),(.55,-.02,.26),(1,-.055,.29),(1.38,0,.36),(1.89,0,.43),(2.2,0,.28)]
            elif front:
                rows=[(.09,0,.088),(.24,-.04,.09),(.56,-.02,.098),(.92,-.09,.138),(1.18,-.13,.175),(1.52,0,.25),(1.84,-.015,.19),(1.94,-.025,.08)]
            else:
                rows=[(.09,0,.085),(.24,-.06,.078),(.52,-.19,.09),(.67,-.18,.11),(.96,.075,.166),(1.14,.108,.24),(1.45,.01,.33),(1.72,0,.28),(1.89,0,.11)]
            loft([(x+dx,y,z,r,r*(.92 if E else .64 if D else .78)) for z,dx,r in rows],name,axis=2)
            oval((x+(.045 if E else .087),y,.128 if E else .088),(.31,.278,.128) if E else (.194,.117,.088),name+'foot',base if E else cream)
            for j in [-1,0,1]:
                oval((x+(.30 if E else .226),y+j*(.124 if E else .061),.08 if E else .056),(.052,.068,.072) if E else (.057,.04,.049),name+'foot',(.44,.39,.31) if E else cream,7)
    tx=-1.86 if E else -1.31
    joint('tail',(tx,0,1.85 if E else 1.7),'body')
    for k in range(12):
        def tailpoint(t):
            return (tx-(.33 if E else 1.2 if D else 1.74)*t,0,(1.86 if E else 1.72)-(1.28 if E else .87)*sin(t*1.93))
        r=.048 if E else .122-.039*k/12 if D else .092-.028*k/12
        tube([tailpoint(k/12),tailpoint((k+1.03)/12)],[r,r], 'tail', (cream if k>=8 else black) if D else black if k%2 or E else base)
    mesh=b.data.meshes.new(species);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=b.data.objects.new(species,mesh);scene.collection.objects.link(obj)
    for f in mesh.polygons:f.use_smooth=True
    uv=mesh.uv_layers.new(name='SkinUV')
    size=2048 if lod==0 else 1024
    atlas=np.ones((size,size,4),dtype='f')
    # Give the torso a wide strip and pack the smaller surfaces below it.
    for index,(start,m,n,c,face) in enumerate(patches):
        if index==0: left,bottom,width,height=0,0,size,size//4
        else:
            width=size//10;height=size//12
            left=((index-1)%10)*width;bottom=size//4+((index-1)//10)*height
        pad=3
        for k in range(m-1):
            for j in range(n):
                poly=mesh.polygons[face+k*n+j]
                for li,(a,h) in zip(poly.loop_indices,[(k,j),(k,j+1),(k+1,j+1),(k+1,j)]):
                    uv.data[li].uv=((left+pad+a/(m-1)*(width-2*pad))/size,(bottom+pad+h/n*(height-2*pad))/size)
        for end in range(2):
            poly=mesh.polygons[face+(m-1)*n+end]
            for j,li in enumerate(poly.loop_indices):
                uv.data[li].uv=((left+1.5+end*(width-3)+cos(2*pi*j/n))/size,(bottom+height/2+sin(2*pi*j/n))/size)
        grid=np.array(verts[start:start+m*n]).reshape(m,n,3)
        a=np.clip((np.arange(width)+.5-pad)/(width-2*pad),0,1)*(m-1)
        h=((np.arange(height)+.5-pad)/(height-2*pad)%1)*n
        ia=np.minimum(a.astype(int),m-2);ih=h.astype(int)%n
        f=(a-ia)[None,:,None];g=(h-np.floor(h))[:,None,None]
        def row(j):return grid[ia,j[:,None]]*(1-f)+grid[ia+1,j[:,None]]*f
        x,y,z=np.moveaxis(row(ih)*(1-g)+row((ih+1)%n)*g,-1,0)
        rgb=np.broadcast_to(c,(height,width,3)).copy()
        sn=np.sin
        if c==base:
            grain=sn(145*x+8*sn(24*z)+3*y)*sn(131*z+9*sn(14*y+x))
            if T:
                stripe=12*x+1.26*sn(z*4+2*x)+.42*sn(8*x-6*z)+.22*sn(18*z+5*x)+.44*y
                if index==0:
                    rgb[z<1.39-.13*sn(2*x)]=cream
                if z.max()<1.99 and index!=0:stripe=16*z+2*sn(x*6)+y
                rgb[abs(sn(stripe))<.30+.19*sn(14*x+4*z)+.06*grain]=black
            if D:
                v=sn(7*x+3*y+sn(z*9))+np.cos(8*z+1.3*sn(x*7)+y)+.32*sn(26*x+17*z)+.12*grain
                rgb[v<.39]=black;rgb[v<-.97]=cream
            if E:
                lines=sn(68*x+3*sn(6*z+4*y)+sn(17*y+12*z))+sn(53*z+2*sn(9*x))
                rgb*=(.95+.08*lines+.09*grain)[:,:,None]
            else:rgb*=(.94+.09*grain)[:,:,None]
        atlas[bottom:bottom+height,left:left+width,:3]=rgb
    image=b.data.images.new(species+' coat',width=size,height=size)
    image.pixels.foreach_set(atlas.ravel());image.pack()
    col=mesh.color_attributes.new(name='Coat',type='FLOAT_COLOR',domain='POINT')
    col.data.foreach_set('color',np.array([(*c,1) for c in colors],dtype='f').ravel())
    mat=b.data.materials.new('Skin');mat.use_nodes=True
    nodes=mat.node_tree.nodes;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.78
    tex=nodes.new('ShaderNodeTexImage');tex.image=image;mat.node_tree.links.new(tex.outputs[0],bs.inputs[0]);mesh.materials.append(mat)
    arm=b.data.armatures.new('Skeleton');rig=b.data.objects.new('Rig',arm);scene.collection.objects.link(rig)
    b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
    for name,(p,parent) in bones.items():
        bone=arm.edit_bones.new(name);bone.head=p;bone.tail=p+Vector((0,.1,0))
        if parent:bone.parent=arm.edit_bones[parent]
    b.ops.object.mode_set(mode='OBJECT')
    for name in bones:
        group=obj.vertex_groups.new(name=name);ids=[j for j,w in enumerate(weights) if w==name]
        if ids:group.add(ids,1,'REPLACE')
    obj.parent=rig;obj.modifiers.new('Skeleton','ARMATURE').object=rig
    for v in mesh.vertices:v.co*=scale
    b.ops.object.mode_set(mode='EDIT')
    for bone in arm.edit_bones:bone.head*=scale;bone.tail*=scale
    b.ops.object.mode_set(mode='OBJECT')
    scene.render.fps=30
    for clip in (['Walk','EarFan'] if E else ['Stalk','LookAround'] if T else ['Trot','Listen']):
        moving=clip in ['Walk','Stalk','Trot'];frames=(48 if E else 54 if T else 24) if moving else 96
        rig.animation_data_create();rig.animation_data.action=b.data.actions.new(clip)
        for f in range(frames+1):
            t=f/frames;a=t*2*pi
            for bone in rig.pose.bones:
                bone.rotation_quaternion=Quaternion();bone.location=(0,0,0)
            def turn(name,axis,ang):rig.pose.bones[name].rotation_quaternion=Quaternion(axis,ang)
            turn('head',(0,0,1),(.033 if moving else .23)*sin(a))
            turn('tail',(0,0,1),(.19 if E else .36)*sin(a))
            for s in [-1,1]:turn('ear'+str(s),(0,0,1),s*(.09 if moving else .36)*sin(a+(1.57 if s<0 and D else 0)))
            if E:
                for k in range(12):turn('trunk'+str(k),(0,1,0),.038*sin(a-.18*k) if moving else -.074*(1-cos(a)))
            if moving:
                duty=.68 if E else .72 if T else .44
                for name,phase in zip(legs,[0,.5,.5,0] if D else [0,.5,.25,.75]):
                    u=(t+phase)%1;v=max(0,(u-duty)/(1-duty))
                    distance=(1.8 if E else .96 if T else 1.3)*(duty/2-u+v*v*(3-2*v))
                    ang=-math.asin(distance/(1.53*scale))
                    turn(name,(0,1,0),ang);turn(name+'foot',(0,1,0),-ang)
                    rig.pose.bones[name].location.z=scale*(.24*sin(pi*v)**2-1.53*(1-cos(ang)))
            for bone in rig.pose.bones:
                bone.keyframe_insert('rotation_quaternion',frame=f+1);bone.keyframe_insert('location',frame=f+1)
        rig.animation_data.action.use_fake_user=True;rig.animation_data.action=None
    scene.frame_set(1)
    b.ops.export_scene.gltf(filepath=os.path.join(out,species+'-lod'+str(lod)+'.glb'),export_animation_mode='ACTIONS',export_force_sampling=True,export_vertex_color='NONE',export_yup=True)
for species in ['elephant','tiger','wild-dog']:
    for lod in range(3):build(species,lod)
