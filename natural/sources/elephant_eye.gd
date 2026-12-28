extends SceneTree

func _initialize():
    var path="/private/tmp/elephant-"
    var base=Image.load_from_file("res://sources/elephant.png")
    var color=base.duplicate()
    var normal=Image.load_from_file(path+"normal.png")
    var rough=Image.load_from_file(path+"roughness.png")
    var noise=FastNoiseLite.new()
    noise.frequency=.18
    noise.seed=392
    # Reserve an unused corner of the hide sheet for the eye and lid folds.
    for y in 184:
        for x in 246:
            var q=Vector2(x-122.,y-74.)/46.
            var r=q.length()
            var a=q.angle()
            var fibre=noise.get_noise_2d(a*242.,r*10.)
            var detail=noise.get_noise_2d(a*103.,r*18.)
            var iris=Color(.36,.244,.161)*(.88+.41*fibre+.24*detail+.29*q.y+.08*sin(31.*r+.7*detail))
            var pupil=Vector2(q.x*.91,q.y*1.14).length()
            var tint=Color(.039,.028,.024).lerp(iris,smoothstep(.46,.54,pupil)*(1.-smoothstep(.78,1.04,r)))
            if y>=138:
                var f=(y-138.)/39.
                var fold=f+.04*noise.get_noise_2d(x*.38,y*.5)
                var skin=sample(base,790.+x*.31,266.+y-138.)
                tint=skin*(.74+.083*sin(fold*28.)+.20*noise.get_noise_2d(x*.86,y*2.3))
                tint=tint.lerp(Color(.103,.06,.043),smoothstep(.39,1.,fold))
            if x<21 and y>94 and y<131:
                tint=Color(.121,.086,.059).lerp(Color(.292,.224,.161),smoothstep(100.,122.,y))
            color.set_pixel(x,y,tint)
    for y in 184:
        for x in 164:
            var r=Vector2(x*1.5-122.,y-74.).length()
            rough.set_pixel(x,y,Color(1,lerpf(.22,.78,smoothstep(39.,63.,r)),0))
            if y>=138:
                var fold=(y-138.)/39.+.045*noise.get_noise_2d(x*.57,y*.5)
                var groove=sin(28.*fold)
                normal.set_pixel(x,y,Color(.5,.5+.081*groove,1.))
                rough.set_pixel(x,y,Color(1,lerpf(.78,.36,smoothstep(.77,.98,fold)*(1.-smoothstep(43.,68.,absf(x*1.5-122.)))),0))
            else:normal.set_pixel(x,y,Color(.5,.5,1))
    # Periodic mapping makes the furrows and wear continuous at the cut.
    for y in 128:
        var angle=(y+.5-14.)*TAU/100.
        var a=cos(angle)
        var b=sin(angle)
        for x in range(258,637):
            var t=(x+.5-300.)/318.
            var fibre=noise.get_noise_3d(x*.08,45.*a,45.*b)
            var stain=noise.get_noise_3d(x*.24,8.*a,8.*b)
            var speck=noise.get_noise_3d(x*1.8,71.*a,71.*b)
            var polish=smoothstep(.16,.69,t+.06*stain)
            var ivory=Color(.56,.437,.311).lerp(Color(.822,.75,.616),polish)
            ivory*=1.+.066*fibre+.058*stain+.025*speck
            var depth=t+.016*stain+.008*sin(4.*angle)
            var crease=sin(137.*depth)
            var hide=sample(base,475.+a*39.+t*160.,312.+b*63.-112.*t)
            var cheek=sample(base,822.+67.*t+6.*a,357.+b*18.+t*93.)
            hide=cheek.lerp(hide,.15+.22*smoothstep(.07,.15,t))
            hide*=1.+.094*speck+.042*crease
            var join=smoothstep(.152,.168,t+.004*stain)
            var groove=exp(-pow((t-.157+.003*stain)/.014,2))
            color.set_pixel(x,y,hide.lerp(ivory,join)*(1.-.27*groove))
            var slope=Vector3(lerpf(.26*crease+.28*speck,.041*stain,join),lerpf(.33*fibre,.095*fibre,join),1.).normalized()
            normal.set_pixel(int(x/1.5),y,Color(.5+.5*slope.x,.5+.5*slope.y,.5+.5*slope.z))
            rough.set_pixel(int(x/1.5),y,Color(1,lerpf(.81,.65-.24*polish,join)+.052*stain,0))
    var stations=FileAccess.get_file_as_bytes(path+"skull.bin").to_float32_array()
    for i in 520:
        var k=i*7
        var x=stations[k]
        for j in 410:
            var angle=clampf((798.-594.-j)/380.,-.5,.5)*PI
            var t=.5+.5*sin(angle)
            var y=lerpf(stations[k+2],stations[k+1],t)
            var z=stations[k+3]*cos(angle)
            var side=sample(base,stations[k+4],lerpf(stations[k+6],stations[k+5],t))
            var bridge=sample(base,1294.-164.*z,187.+(3.21-y)*179.)
            var fade=smoothstep(1.72,1.98,x)*smoothstep(2.14,2.38,y)
            fade*=smoothstep(1.95,2.23,x+.86*(y-2.50))*(1.-smoothstep(.29,.53,z))
            color.set_pixel(704+i,594+j,side.lerp(bridge,fade))
    # Unroll both sides of the bend between the forehead and the shaft.
    # Keep the eyelid from the frontal image out of the side projection.
    for i in range(242,525):
        var offset=clampf(absf(i-383.),0.,131.)
        var a=1.25*minf(1.,offset/82.)+(PI-1.25)*maxf(0.,(offset-82.)/49.)
        var side=signf(i-383.)
        var c=cos(a)
        var s=sin(a)
        var start=Vector2(2.41+.53*c,.48*s)
        var b=start+Vector2(-.115*(1.+c),-.082*s)
        var end=Vector2(1.65,.169*s)
        var d=end+Vector2(.338+.191*c,.092*s)
        var rim=sample(color,716.+495.*.97/1.21,608.+380.*a/PI)
        for j in range(656,1006):
            var t=clampf((j-670.)/320.,0.,1.)
            var u=1.-t
            var p=u*u*u*start+3.*u*u*t*b+3.*u*t*t*d+t*t*t*end
            var col=1294.-side*minf(55.,164.*p.y)
            var row=187.+(3.21-p.x)*179.
            var mix_t=smoothstep(.22,1.,t)
            var face=sample(base,col+mix_t*(.48*c-6.*side*s),row+mix_t*(62.76+1.2*side*s*c))
            var cheek=sample(base,906.+t*35.-13.*a,clampf(row+28.,315.,399.))
            var side_mix=smoothstep(.205,.39,p.y)*(1.-smoothstep(.38,.81,t))
            var detail=sample(base,450.-a*61.+23.*t,255.+t*240.+9.*sin(a*4.+t*5.))
            var grain=noise.get_noise_2d(i*2.4,j*2.3)
            var relief=clampf((detail.r-.5)*.7+.071*grain,-.23,.23)
            var tone=face.lerp(cheek,side_mix)*(1.+relief*side_mix)
            var weight=lerpf(smoothstep(0.,.12,t),smoothstep(.002,.026,t),1.-smoothstep(55.,82.,offset))
            color.set_pixel(i,j,rim.lerp(tone,weight))
            normal.set_pixel(int(i/1.5),j,Color(.5+.11*grain,.5+.09*noise.get_noise_2d(i*3.,j*1.7),1))
            rough.set_pixel(int(i/1.5),j,Color(1,.82+.045*grain,0))
    # Derive the large grooves from hide luminance. The chart's vertical
    # axis runs down the shaft, so the tangent normal uses the inverse sign.
    for y in range(661,1001):
        for i in range(163,348):
            var x=int(i*1.5)
            var amount=smoothstep(667.,710.,y)*(1.-smoothstep(962.,993.,y))
            amount*=1.-smoothstep(71.,126.,absf(x-383.))
            var dx=color.get_pixel(x+2,y).get_luminance()-color.get_pixel(x-2,y).get_luminance()
            var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
            var gr=normal.get_pixel(i,y)
            var bump=Vector3(gr.r*2.-1.-amount*dx*1.64,gr.g*2.-1.+amount*dy*2.25,1.).normalized()
            normal.set_pixel(i,y,Color(.5+.5*bump.x,.5+.5*bump.y,.5+.5*bump.z))
    # Cylindrical shaft. Use periodic coordinates for the creases across
    # the back seam and feather into the existing brow and nostril maps.
    for y in range(584,983):
        var row=y-71.
        var fade=smoothstep(529.,565.,row)*(1.-smoothstep(841.,878.,row))
        var span=clampf(34.-.052*(row-529.),16.,34.)
        for x in range(1364,1536):
            var a=(x-1450.)*PI/72.
            var c=cos(a)
            var s=sin(a)
            var warp=noise.get_noise_3d(c*9.,s*9.,row*.21)
            var fine=noise.get_noise_3d(30.*c,30.*s,row*1.4)
            var groove=fade*(4.5*warp+1.35*sin(2.*a+row*.069)+.42*fine)
            var u=1296.-2.*cos((row-510.)*.011)-span*s+.48*c
            var face=sample(base,u,row+groove)
            var grain=sample(base,308.+58.*s+18.*c,302.+(row-529.)*.45+14.*c)
            var texture_weight=fade*(.43+.12*warp+.08*(1.-c))
            var hide=face.lerp(grain,texture_weight)
            # Short branching furrows break up the regular bands toward
            # the grasping end. Wrap all noise fields around the cylinder.
            var interior=smoothstep(531.,564.,row)*(1.-smoothstep(872.,878.,row))
            var distal=smoothstep(728.,857.,row)
            var slow=noise.get_noise_3d(13.*c,13.*s,row*.096)
            var bend=2.1*slow+.55*fine+.31*sin(3.*a+.043*row)
            var furrow=noise.get_noise_3d(58.*c,58.*s,row*.41+2.4*slow)
            var pebble=noise.get_noise_3d(92.*c,92.*s,row*3.8+fine)
            var channel=1.-smoothstep(.02,.125,absf(furrow+.12*pebble))
            var trough=noise.get_noise_3d(17.*c,17.*s,(row+bend)*1.23)
            var fissure=1.-smoothstep(.024,.184,absf(trough+.11*pebble))
            var patch=sample(base,326.+45.*s+18.*c+4.*slow,272.+.48*(row-525.)+11.*c+bend)
            var crossfade=clampf(.19+.20*distal+.18*slow,0.,.68)
            var worn=face.lerp(patch,.58+.12*warp)
            var hide_new=hide.lerp(worn,crossfade)
            var tip=sample(base,u,row+groove+2.75*bend)
            hide_new=hide_new.lerp(tip.lerp(patch,.46+.15*warp),.43*distal)
            var ridge=noise.get_noise_3d(9.*c,9.*s,.65*row+1.32*slow+.22*fine)
            var dust=1.035+.145*ridge+.093*pebble+.061*slow+.095*trough-.17*channel-.16*fissure
            var original=hide*(1.+fade*(.075*fine+.061*warp))
            color.set_pixel(x,y,original.lerp(hide_new*dust,interior))
            rough.set_pixel(int(x/1.5),y,Color(1,.8+.07*fine+interior*(.06*channel-.053*pebble),0))
    for y in range(589,978):
        for i in range(912,1022):
            var x=int(i*1.5)
            var dx=color.get_pixel(x+2,y).get_luminance()-color.get_pixel(x-2,y).get_luminance()
            var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
            var bump=Vector3(-1.65*dx,1.85*dy,1.).normalized()
            normal.set_pixel(i,y,Color(.5+.5*bump.x,.5+.5*bump.y,.5+.5*bump.z))
    # Continuous lower leg strips. Fade back to the side projection at
    # the top ring and avoid the old painted nails near the floor.
    for front in [true,false]:
        var bottom=238 if front else 490
        var height=.50 if front else .367
        for y in range(bottom-213,bottom+12):
            var h=clampf((bottom-y)/(398. if front else 548.),0.,height)
            var t=h/height
            for x in range(712,990):
                var a=(posmod(x-726,248)-124.)*TAU/248.
                var wave=noise.get_noise_2d(cos(a)*9.+sin(a)*17.,y*.27)
                var ca=cos(a)
                var sa=sin(a)
                var grain=noise.get_noise_3d(ca*56.,sa*56.,y*1.28)
                var warp=noise.get_noise_3d(ca*14.,sa*14.,y*.22)
                var folds=noise.get_noise_3d(ca*28.,sa*28.,y*.66+warp*4.)
                var q=sin(a+.12*sin(a*3.)+.05*wave)
                var u=(581. if front else 111.)+q*(29. if front else 32.)
                var v=lerpf(867.,779. if front else 813.,t)+wave*1.6+sin(3.*a+t*3.)*1.6
                var wrinkled=sample(base,u,v)
                var worn=sample(base,571.+32.*sin(a+.31),860.-t*17.+4.*wave)
                var arc=a+.11*sa+.053*warp
                var fibre=noise.get_noise_3d(78.*cos(arc),78.*sin(arc),y*.32)
                var wear=clampf(.75+.12*wave-.75*smoothstep(.25,.78,t),0.,1.)
                var skin=wrinkled.lerp(worn,wear)
                var top_v=(779.+(.5-h)*248. if front else 813.+(.367-h)*260.)
                var top_u=586.+27.*cos(a) if front else 112.5+30.5*cos(a)
                var top=sample(base,top_u,top_v)
                # Retain the upper border, break up horizontal bands below it.
                var fade=smoothstep(.67,.98,t)
                var patch=sample(base,295.+42.*ca+26.*sa,258.+y*.57+warp*7.)
                skin=skin.lerp(patch,.32+.13*warp)
                var dust=1.-smoothstep(.018,.135,h+.016*warp)
                var cut=1.-smoothstep(.012,.115,absf(folds+.16*grain))
                skin*=1.-.23*dust-.19*cut+.09*warp
                top=top.lerp(patch,(1.-smoothstep(.72,.99,t))*.30)
                var tint=skin*(1.04+.27*grain+.083*wave+.21*fibre*wear)
                color.set_pixel(x,y,tint.lerp(top,fade))
                rough.set_pixel(int(x/1.5),y,Color(1.,.81+.04*grain,0.))
        for y in range(bottom-210,bottom+9):
            for i in range(477,657):
                var x=int(1.5*i)
                var dx=color.get_pixel(x+2,y).get_luminance()-color.get_pixel(x-2,y).get_luminance()
                var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                var n=Vector3(-1.65*dx,1.9*dy,1.).normalized()
                normal.set_pixel(i,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
            # The 1024-wide maps land a third of a texel off at the
            # second UV boundary. Match their filtered edge samples.
            for image in [rough,normal]:
                var seam=image.get_pixel(483,y).lerp(image.get_pixel(484,y),.5)
                image.set_pixel(648,y,seam)
                image.set_pixel(649,y,seam)
    # Reserved plate patch. Vertical grain, a scuffed lower rim and dusty edges.
    for y in range(4,99):
        for x in range(1065,1276):
            var bend=noise.get_noise_2d(x*.51,y*.26)
            var ridge=noise.get_noise_2d(x*1.42+1.05*bend,y*.065)
            var wear=noise.get_noise_2d(x*1.57,y*1.31)
            var split=smoothstep(.29,.61,-ridge)*smoothstep(36.,75.,y+12.*bend)
            var grain=noise.get_noise_2d(x*.42,y*.29)
            var soil=smoothstep(53.,79.,y+grain*9.+wear*4.)
            var tint=Color(.59,.511,.423).lerp(Color(.354,.292,.24),soil)
            color.set_pixel(x,y,tint*(1.+.16*ridge+.18*grain+.133*wear-.29*split))
            rough.set_pixel(int(x/1.5),y,Color(1.,.61+.13*soil+.085*grain,0.))
            normal.set_pixel(int(x/1.5),y,Color(.5+.055*ridge,.5+.016*grain,1.))
    # The last flank ring lies at x=-1.91. Match its projected profile
    # around the perimeter and let smaller creases run across the sacrum.
    for y in range(207,462):
        for x in range(1205,1345):
            var z=(x-1274.5)/(135.*.45)
            var h=(333.5-y)/(184.*.59)
            var r=Vector2(z,h).length()
            var fold=noise.get_noise_2d(x*.32,y*.27)
            var grain=noise.get_noise_2d(x*1.94,y*1.86)
            var crack=noise.get_noise_2d(.89*x,.77*y+1.3*fold)
            # Extrapolate the side sheet with a continuous height gradient.
            # Sampling by angle alone stretches the rim into radial spokes.
            var inward=maxf(0.,1.-r*r)
            var vary=1.-smoothstep(.58,.97,r)
            var u0=99.5+7.*z-19.*inward+vary*(3.*fold+1.8*grain)
            var v0=402.-106.5*h+inward*12.+vary*(4.*crack+1.9*grain)
            var edge=sample(base,u0,v0)

            var u=318.+(x-1275.)*.84+3.*fold
            var v=358.+(y-334.)*.71-19.*z*z+1.6*fold
            var skin=sample(base,u,v)
            var liner=1.-smoothstep(.02,.137,absf(crack+.091*grain))
            skin*=1.+.13*grain+.076*fold-.135*liner
            color.set_pixel(x,y,skin.lerp(edge,smoothstep(.19,.94,r+.083*fold+.052*crack)))
    # Periodic tail skin, angled grooves and fine longitudinal roughness.
    for y in range(507,585):
        var a=TAU*(y+.5-516.)/60.
        var c=cos(a)
        var s=sin(a)
        for x in range(704,1259):
            var t=clampf((x-714.)/534.,0.,1.)
            var warp=noise.get_noise_3d(x*.18,c*7.,s*7.)
            var creases=noise.get_noise_3d(x*.96+warp*2.7,c*7.,s*7.)
            var grit=noise.get_noise_3d(x*1.17,c*24.,s*24.)
            var fibre=noise.get_noise_3d(x*.24,c*49.,s*49.)
            var line=1.-smoothstep(.022,.162,absf(creases+.12*grit))
            var skin=sample(base,289.+c*39.+s*11.+warp*7.,467.-189.*t+16.*s+3.*grit)
            var tone=Color(.484,.407,.341).lerp(skin,.61)
            tone*=.94+.12*warp+.155*grit+.105*fibre-.245*line
            tone*=.47+.53*smoothstep(.074,.24,t+.015*warp)
            color.set_pixel(x,y,tone)
    for rect in [Rect2i(1208,210,134,249),Rect2i(707,509,548,74)]:
        for y in range(rect.position.y,rect.end.y):
            for i in range(ceili(rect.position.x/1.5),floori(rect.end.x/1.5)):
                var x=int(i*1.5)
                var dx=color.get_pixel(x+1,y).get_luminance()-color.get_pixel(x-1,y).get_luminance()
                var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                var n=Vector3(-1.02*dx,1.39*dy,1.).normalized()
                normal.set_pixel(i,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
                rough.set_pixel(i,y,Color(1.,.81+.065*dx,0.))
    # Use section coordinates before the blade curls and its lower edge lifts.
    var sections=FileAccess.get_file_as_bytes("/private/tmp/pinna-width.bin").to_float32_array()
    for side in [-1,1]:
        var origin=1366 if side==-1 else 1185
        for j in 360:
            var y=130+j
            var t=(j+.5-15.)/330.
            var left=sections[2*j]
            var right=sections[2*j+1]
            for i in range(-7,164):
                var x=origin-side*i
                var d=(i+.5)/118.
                var f=clampf((right-1.59+d)/(right-left),0.,1.)
                var sy=187.+264.*t
                var outer=147.+78.*exp(-pow((sy-312.)/102.,2.))-56.*maxf(0.,(sy-385.)/90.)
                var sx=1294.-side*lerpf(103.,maxf(124.,outer-3.),f)
                var original=sample(base,sx,sy)
                var grain=noise.get_noise_2d(x*1.93,y*1.84)
                var fine=noise.get_noise_2d(x*3.8,y*3.5)
                var wave=noise.get_noise_2d(x*.41,y*.27)
                var marbling=noise.get_noise_2d(x*.15,y*.18)
                var skin=sample(base,295.+i*.78+4.*wave,225.+j*.72)
                var c=original.lerp(skin,.19+.07*wave)
                var vein=0.
                var branch=0.
                var u=d/1.26
                var a=t+.008*wave+.002*grain+.001*fine
                for k in 7:
                    var end=[.11,.224,.37,.49,.62,.76,.92][k]+.021*sin(4.*k+side)
                    var line=lerpf(.43+.037*(k-3)+.018*sin(k*11.+side),end,pow(maxf(u,.001),.84))+.019*sin(u*(7.+2.*sin(k))+k+side)+.006*sin(19.*u+k*3.5)
                    var width=.008-.004*clampf(u,0.,1.)
                    var delta=absf(line-a)
                    vein=maxf(vein,1.-smoothstep(.0,width,delta))
                    var start=.25+.18*sin(k*4.3+side)
                    if u>start:
                        var split=(u-start)*(.14+.107*cos(k*2.))
                        var fine_d=absf(line+split-a)
                        branch=maxf(branch,(1.-smoothstep(.0,.0045,fine_d))*smoothstep(0.,.08,u-start))
                var fade=smoothstep(.04,.25,u)*(1.-smoothstep(.65,1.,f))
                var ridge=(vein+.78*branch)*fade*clampf(.81+.53*marbling+.39*wave,.23,1.12)
                var groove=smoothstep(.54,.91,f)*noise.get_noise_2d(x*.23,y*.77)
                var rim=smoothstep(.88,1.,f)
                c*=1.+.145*grain+.11*fine+.076*wave+.066*marbling+.21*groove-.205*ridge-.12*rim
                c.r+=.014*marbling+.019*rim+.015*ridge
                color.set_pixel(x,y,c)
        var start_x=1019 if side==1 else 1358
        for y in range(131,489):
            for i in range(ceili((start_x+4.)/1.5),floori((start_x+172.)/1.5)):
                var x=int(i*1.5)
                var dx=color.get_pixel(x+1,y).get_luminance()-color.get_pixel(x-1,y).get_luminance()
                var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                var n=Vector3(-1.24*dx,1.72*dy,1.).normalized()
                normal.set_pixel(i,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
                rough.set_pixel(i,y,Color(1.,.79+.085*noise.get_noise_2d(x,y),0.))
    # A disk for the terminal pad, with two nested charts for the passages.
    # Match the shaft's border at radius 98 and hide the join in the roll.
    for y in range(616,840):
        for x in range(1121,1345):
            var q=Vector2(x+.5-1233.,y+.5-728.)
            var a=q.angle()
            var r=q.length()
            var d=Vector2(q.x/50.,(absf(q.y)-39.)/26.).length()
            var fade=smoothstep(76.,97.,r)
            var edge=sample(color,1449.5+72.*a/PI,949.5+1.2*sin(a)*cos(a))
            var grit=noise.get_noise_2d(x*1.52,y*1.77)
            var marbling=noise.get_noise_2d(x*.27,y*.28)
            var lines=noise.get_noise_2d(q.x*.39,q.y*.32+1.8*marbling)
            var groove=1.-smoothstep(.015,.116,absf(lines+.11*grit))
            var rim=exp(-pow((d-1.07+.018*marbling)/.14,2))
            var lip=exp(-pow((d-1.04+.014*lines)/.096,2))
            var fold=exp(-pow((d-1.21+.068*lines+.048*marbling)/.094,2))
            var roll=sin(29.*d+.37*marbling+.4*lines)*(1.-smoothstep(1.25,1.73,d))
            var skin=sample(base,343.+q.x*.58,308.+q.y*.57)
            skin=skin.lerp(Color(.447,.367,.318),.72)
            skin*=1.+.11*grit+.088*marbling-.12*groove+.115*lip-.073*fold+.023*roll+.05*rim
            var inner=smoothstep(.60,.975,d+.012*marbling)
            skin=Color(.049,.035,.031).lerp(skin,inner)
            color.set_pixel(x,y,skin.lerp(edge,fade))
            rough.set_pixel(int(x/1.5),y,Color(1.,lerpf(.89,.765+.052*grit-.15*rim,inner),0.))
    for y in range(619,837):
        for i in range(750,895):
            var x=int(i*1.5)
            var dx=color.get_pixel(x+2,y).get_luminance()-color.get_pixel(x-2,y).get_luminance()
            var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
            var n=Vector3(-1.31*dx,1.6*dy,1.).normalized()
            normal.set_pixel(i,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
    # The two charts have different tangent frames. Ease both normals
    # toward the geometric normal at their shared ring.
    for y in range(939,957):
        for i in range(912,1022):
            var fade=smoothstep(941.,947.,y)
            normal.set_pixel(i,y,normal.get_pixel(i,y).lerp(Color(.5,.5,1.),fade))
            rough.set_pixel(i,y,rough.get_pixel(i,y).lerp(Color(1.,.797,0.),fade))
    for y in range(619,837):
        for i in range(750,895):
            var r=Vector2((i+.5)*1.5-1233.,y+.5-728.).length()
            var fade=smoothstep(86.,96.,r)
            normal.set_pixel(i,y,normal.get_pixel(i,y).lerp(Color(.5,.5,1.),fade))
            rough.set_pixel(i,y,rough.get_pixel(i,y).lerp(Color(1.,.797,0.),fade))
    color.save_png(path+"eye-color.png")
    rough.save_png(path+"eye-roughness.png")
    normal.save_png(path+"eye-normal.png")
    quit()


func sample(tex:Image,x:float,y:float)->Color:
    var i=int(x)
    var j=int(y)
    return tex.get_pixel(i,j).lerp(tex.get_pixel(i+1,j),x-i).lerp(tex.get_pixel(i,j+1).lerp(tex.get_pixel(i+1,j+1),x-i),y-j)
