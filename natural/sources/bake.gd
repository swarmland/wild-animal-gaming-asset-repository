extends SceneTree

func _initialize():
    for species in OS.get_cmdline_user_args():
        var dog=species=="wild-dog"
        var path="/private/tmp/"+species+"-"
        var data=FileAccess.get_file_as_bytes(path+"unwrap.bin").to_float32_array()
        var last=data.size()/805-1
        var grid=[]
        for i in last+1:
            for a in 161:
                var k=(161*i+a)*5
                grid.append(Vector4(data[k+1],data[k+2],data[k+3],data[k+4]))
        var base=Image.load_from_file("res://sources/"+species+".png")
        base.convert(Image.FORMAT_RGB8)
        var color=Image.create(2048,2048,false,Image.FORMAT_RGB8)
        color.blit_rect(base,Rect2i(0,0,1536,1024),Vector2i.ZERO)
        var rough=Image.create(1024,2048,false,Image.FORMAT_RGB8)
        var normal=Image.create(1024,2048,false,Image.FORMAT_RGB8)
        for kind in ["roughness","normal"]:
            var src=Image.load_from_file(path+kind+".png")
            src.convert(Image.FORMAT_RGB8)
            var dst=rough if kind=="roughness" else normal
            for j in 2:
                dst.blit_rect(src,Rect2i(0,0,1024,1024),Vector2i(0,1024*j))
        var noise=FastNoiseLite.new()
        noise.frequency=.19
        noise.seed=1705
        var grain=FastNoiseLite.new()
        grain.noise_type=FastNoiseLite.TYPE_CELLULAR
        grain.cellular_return_type=FastNoiseLite.RETURN_DISTANCE2_SUB
        grain.frequency=.18
        grain.seed=463
        var crown=PackedFloat32Array()
        var mane=PackedFloat32Array()
        if not dog:
            crown=FileAccess.get_file_as_bytes(path+"crown.bin").to_float32_array()
            mane=FileAccess.get_file_as_bytes(path+"mane.bin").to_float32_array()
        var nasal_width=PackedFloat32Array()
        if dog: nasal_width.resize(340*286)
        var row=0
        for y in 1024:
            var v=lerpf(data[0],data[last*805],clampf((y-32.)/960.,0.,1.))
            if not dog and v<634.:
                if v<568.:v=550.+(v-550.)*5./18.
                elif v<591.:v=555.+(v-568.)*22./23.
                else:v=577.+(v-591.)*57./43.
            while row<last-1 and data[(row+1)*805]>v:
                row+=1
            var f=inverse_lerp(data[row*805],data[(row+1)*805],v)
            for x in 1536:
                var a=minf(159.999,absf(x-767.5)*160./741.)
                var k=row*161+int(a)
                var p:Vector4=grid[k].lerp(grid[k+1],a-int(a)).lerp(grid[k+161].lerp(grid[k+162],a-int(a)),f)
                var u=(462. if dog else 392.)+signf(767.5-x)*p.x
                var c=sample_color(base,u,p.y).lerp(sample_color(base,p.z,v),p.w)
                # Keep the underside clear of the blank surround in the profile source.
                var underside=smoothstep(855. if dog else 876.,893. if dog else 924.,v)
                if underside>0.:
                    var phi=(x-767.5)*PI/741.
                    var chin=sample_color(base,(462. if dog else 392.)-sin(phi)*lerpf(92.,19.,underside),(920. if dog else 930.)-cos(phi)*lerpf(33.,9.,underside))
                    var mask=1.-smoothstep(.015,.075,maxf(c.r,c.b)-minf(c.r,c.b))
                    var gray=mask*(1.-smoothstep(.02,.1,absf(c.g-.5)))
                    var planar=sample_color(base,(462. if dog else 392.)-signf(x-767.5)*p.x*.46,(951. if dog else 972.)+clampf((p.z-(1176. if dog else 1270.))*.22,-54.,24.))
                    chin=chin.lerp(planar,smoothstep(.38,.98,underside))
                    c=c.lerp(chin,maxf(underside,gray*smoothstep(841.,866.,v)))
                if not dog:
                    # Continue the cheek texture around the lower jaw without
                    # projecting the grey gap between chin and neck.
                    var az=absf(x-767.5)*PI/741.
                    var tuft=noise.get_noise_2d(x*.77,y*.19)
                    var strand=noise.get_noise_2d(x*2.4+tuft,y*.34)
                    var feather=smoothstep(.92,1.44,az+.085*tuft)*smoothstep(811.,894.,v+tuft*17.)
                    var fur=sample_color(base,clampf(1122.-(az-1.15)*106.+tuft*8.,949.,1129.),clampf(v-16.+strand*8.,757.,946.))
                    c=c.lerp(fur*(1.+.17*strand),feather)
                    var jaw=smoothstep(873.,926.,v+tuft*7.)
                    var coat=sample_color(base,1040.+p.x*.45+tuft*5.,789.+(p.z-1150.)*.51+strand*4.)
                    c=c.lerp(coat*(1.+.16*strand),jaw)
                if dog:
                    if x>=598 and x<938 and y>=132 and y<418:
                        nasal_width[(y-132)*340+x-598]=p.x
                    # Center both nasal openings over the sculpted recesses.
                    var front=1.-smoothstep(.37,.79,absf(x-767.5)*PI/741.)
                    var bridge=smoothstep(781.,810.,v)*(1.-smoothstep(857.,878.,v))
                    var aligned=sample_color(base,470.5+signf(767.5-x)*p.x*(1.045+.12*smoothstep(20.,38.,p.x)),851.+(v-834.)*1.12)
                    c=c.lerp(aligned,front*bridge)
                    # Short fur sweeps back from the bridge. Taper at the mouth.
                    var fur_zone=smoothstep(.31,.57,absf(x-767.5)*PI/741.)*(1.-smoothstep(.85,1.16,absf(x-767.5)*PI/741.))*smoothstep(791.,819.,v)*(1.-smoothstep(856.,870.,v))
                    if fur_zone>0.:
                        var lateral=absf(x-767.5)
                        var drift=noise.get_noise_2d(lateral*.24,y*.16)*2.8
                        var fibre=noise.get_noise_2d(x*.46,2.39*(y+.51*lateral+drift))
                        var base_tone=noise.get_noise_2d(x*.17,y*.44)
                        c*=1.+fur_zone*(.25*fibre+.1*base_tone)
                    # A fine tapered mouth crease continues from the philtrum.
                    var az=absf(x-767.5)*PI/741.
                    var d=1.-cos(az)
                    var crease=867.-23.*d-8.*d*d
                    var line=exp(-pow((v-crease)/2.35,2))*(1.-smoothstep(.89,1.29,az))
                    c=c.lerp(Color(.045,.031,.027),.82*line)
                # At the rear meridian a side projection samples a single
                # column. Wrap the nape with a transverse patch instead.
                var rear=absf(x-767.5)*PI/741.
                var blend=smoothstep(2.01,2.88,rear)
                if blend>0:
                    var offset=signf(x-767.5)*p.x
                    var t=clampf((v-(634. if dog else 550.))/(266. if dog else 388.),0.,1.)
                    var nape=sample_color(base,1002.+offset*.28,94.+t*75.) if dog else sample_color(base,1188.+offset*.29,48.+t*90.)
                    c=c.lerp(nape,blend*(1.-smoothstep(.43,.88,t)))
                if not dog and v<769.:
                    var coverage=maxf(smoothstep(1.34,2.28,rear),1.-smoothstep(554.,605.,v))
                    coverage*=1.-smoothstep(636.,768.,v)
                    if coverage>0:
                        var pos=Vector2.ZERO
                        for j in 2:
                            var i=(k+j*161)*2
                            var q=Vector2(crown[i],crown[i+1]).lerp(Vector2(crown[i+2],crown[i+3]),a-int(a))
                            pos+=q*(f if j==1 else 1.-f)
                        var z=signf(x-767.5)*p.x*.00108
                        c=c.lerp(mantle(base,noise,pos.x,pos.y,z),coverage)
                if dog:
                    var brow=(1.-smoothstep(681.,746.,v))*(1.-smoothstep(1.2,2.,rear))
                    c*=1.-.135*brow
                var socket=Vector2((p.x-(72 if dog else 78))/21.,(p.y-(747 if dog else 686))/15.).length()
                c=c.lerp(Color(.061,.043,.038),(1.-smoothstep(.76,1.12,socket))*(1.-p.w))
                color.set_pixel(x,y+1024,c)
                var eye=Vector2((p.x-(72 if dog else 78))/15.,(p.y-(747 if dog else 686))/11.).length()
                var nose=Vector2(p.x/39.,(p.y-(850 if dog else 829))/24.).length()
                var wet=maxf(1.-smoothstep(.65,1.1,eye),.64*(1.-smoothstep(.65,1.2,nose)))*(1.-p.w)
                if wet>0:
                    var i=int(x*2./3.)
                    rough.set_pixel(i,1024+y,Color(1,.81-.44*wet,0))
                    normal.set_pixel(i,1024+y,Color(.5,.5,1))
        if dog:
            # The side profile contains a dark hair parting at the elbow.
            # Break it into short locks before sampling both coat charts.
            for y in range(132,256):
                for x in range(832,919):
                    var drift=noise.get_noise_2d(x*.24,y*.17)
                    var strand=noise.get_noise_2d(x*2.3+y*1.51,y*.71)
                    var tuft=noise.get_noise_2d(x*.87+y*.42,y*.29)
                    var extent=Vector2((x-876.+(y-201.)*.21)/38.,(y-201.)/59.).length()
                    var alpha=1.-smoothstep(.41,1.,extent+.081*tuft+.06*drift)
                    var mottling=drift*.47+tuft*.21+strand*.13
                    var edge=215.+(x-876.)*.39+9.*mottling
                    var patch=Color(.205,.162,.132).lerp(Color(.424,.309,.216),smoothstep(.05,.47,mottling))
                    patch=patch.lerp(Color(.656,.602,.532),smoothstep(edge-11.,edge+14.,float(y)))
                    patch*=1.+.19*tuft+.21*strand+.14*drift
                    color.set_pixel(x,y,base.get_pixel(x,y).lerp(patch,.93*alpha))
            # Broaden the white breast patch where the side projection
            # compresses the ventral fur into a narrow strip of pixels.
            for y in range(145,316):
                for x in range(886,1022):
                    var ridge=noise.get_noise_2d(x*.27,y*.21)
                    var curl=noise.get_noise_2d(x*.92,y*.37)
                    var fibre=noise.get_noise_2d(x*3.1+curl*2.,y*.59)
                    var center=967.-.46*(y-228.)+ridge*5.+2.*curl
                    var width=30.+.12*(y-216.)
                    var fade=(1.-smoothstep(width*.49,width,absf(x-center)))*smoothstep(153.,192.,y)*(1.-smoothstep(261.,303.,y))
                    var ochre=Color(.608,.428,.268)
                    var edge=smoothstep(6.,20.,absf(x-center)+ridge*5.)
                    var patch=Color(.714,.671,.607).lerp(ochre,edge*.50)
                    # The chest and both inner legs sample this patch.
                    # Keep the fur fine here and place distinct markings
                    # on the unwrapped neck where they cannot repeat.
                    var axis=x+.24*(y-208.)+ridge*1.37
                    var lock=noise.get_noise_2d(axis*1.41,y*.34)
                    var hair=noise.get_noise_2d(axis*4.3+lock,y*.71)
                    var border=smoothstep(243.,272.,y+ridge*17.+curl*5.+lock*4.)
                    patch=patch.lerp(Color(.164,.128,.11),border)
                    var field=patch*(1.+.105*ridge+.085*curl+.124*hair+.089*lock+.067*fibre)
                    color.set_pixel(x,y,base.get_pixel(x,y).lerp(field,fade*.97))
        var stations=FileAccess.get_file_as_bytes(path+"coat.bin").to_float32_array()
        for y in 2048:
            var length=(y-32.)/590.-1.52
            var side_u=stations[3*y]
            var upper=stations[3*y+1]
            var lower=stations[3*y+2]
            var collar=smoothstep(.45,1.03,length)
            var depth=clampf((1.73-length)/1.28,0.,1.)
            for x in range(1536,2048):
                var angle=clampf((x-1791.5)/249.,-1.,1.)*PI
                var lateral=sin(angle)
                var ventral=cos(angle)
                var v=lerpf(upper,lower,.5+.5*ventral)
                var c=sample_color(color if dog else base,side_u+6*lateral,v)
                if not dog and ventral<-.33 and length>.38:
                    var strength=smoothstep(.38,.96,length)*smoothstep(.33,.84,-ventral)
                    var height=lerpf(mane[3*y],mane[3*y+1],.5+.5*ventral)
                    var z=mane[3*y+2]*lateral*(1.-.11*ventral)
                    c=c.lerp(mantle(base,noise,length*.53,height,z),strength)
                var mix_chest=collar*smoothstep(.25,.92,ventral)
                if mix_chest>0.:
                    var tuft=noise.get_noise_2d(x*1.2,y*.23)
                    var strand=noise.get_noise_2d(x*3.5+tuft,y*.48)
                    var turn=noise.get_noise_2d(x*.28,y*.066)
                    var u=(462. if dog else 392.)-lateral*(149. if dog else 211.)+turn*31.+tuft*6.
                    var throat_v=(932. if dog else 969.)+depth*(77. if dog else 43.)-absf(lateral)*(29. if dog else 12.)
                    var throat=sample_color(base,u,throat_v+tuft*6.)
                    if not dog:
                        var ruff=sample_color(base,1055.-lateral*87.+tuft*14.,717.+depth*195.+turn*17.)
                        # Flow around the front of the shoulders. The collar
                        # meets the original side projection at station 1.13.
                        var sweep=absf(lateral)*.105+tuft*.018+turn*.026
                        # The profile sheet includes cheek whiskers beyond
                        # this station. Keep them off the lower neck.
                        var russet=sample_color(base,950.+lateral*26.+tuft*3.,179.+depth*46.+turn*5.)
                        russet=Color(.653,.392,.202).lerp(russet,.26)
                        var veil=smoothstep(1.123,1.182,length)*smoothstep(.30,.68,ventral)
                        c=c.lerp(russet*(1.+.18*strand+.12*tuft+.085*turn),veil)
                        mix_chest*=smoothstep(1.11,1.34,length-sweep+.029*turn+.021*tuft)
                        var cream=Color(.847,.781,.702).lerp(ruff,.25)
                        throat=cream.lerp(throat,.13+.07*turn)
                        var under=noise.get_noise_2d(x*.34,y*.11)
                        throat*=1.+.11*under+.075*turn
                    else:
                        # The dog foreleg joins the chest at station 1.08.
                        # Carry the side marking across that cut, then break up
                        # its edge along the grain of the throat.
                        var seam=smoothstep(.56,.98,length)*(1.-smoothstep(1.09,1.245,length))
                        var flank=sample_color(color,side_u+6.*lateral,v)
                        c=c.lerp(flank,seam*smoothstep(.18,.47,ventral))
                        mix_chest*=smoothstep(1.082,1.30,length+.04*turn+.019*tuft-.029*absf(lateral))
                        # A small dark island breaks the symmetry above
                        # the right shoulder, fading before the UV join.
                        var d=Vector2((lateral-.32)/.24,(length-1.203)/.072).length()
                        var island=1.-smoothstep(.64,1.31,d+.33*tuft+.51*turn)
                        c=c.lerp(Color(.188,.146,.119)*(1.+.17*strand),island)
                        var mottled=sample_color(base,907.+lateral*43.+tuft*7.,125.+depth*113.)
                        throat=throat.lerp(mottled,smoothstep(.16,.65,depth)*.65)
                    throat*=1.+.21*strand+.18*tuft
                    c=c.lerp(throat,clampf(mix_chest*(1.+.25*turn),0.,1.))
                if dog and y>1568 and y<1780 and absf(x-1792.)<100.:
                    var span=absf(x-1792.)
                    var weight=smoothstep(1569.,1610.,y)*(1.-smoothstep(1650.,1780.,y))
                    weight*=1.-smoothstep(52.,100.,span)
                    var swirl=noise.get_noise_2d(x*.24,y*.064)
                    var axis=(x-1792.)*(1.+.00087*(y-1580.))+swirl*3.6
                    var lock=noise.get_noise_2d(axis*1.44,y*.21)
                    var hair=noise.get_noise_2d(axis*3.82+.83*lock,y*.52)
                    var stain=Vector2((axis+39.+.14*(y-1646.))/16.,(y-1646.)/40.).length()
                    var freckle=1.-smoothstep(.46,1.23,stain+.35*lock+.21*hair+.39*swirl)
                    var bib=c.lerp(Color(.248,.178,.124),freckle*.85)
                    bib*=1.+.168*lock+.17*hair+.135*swirl
                    c=c.lerp(bib,weight)
                color.set_pixel(x,y,c)
        if dog:
            # The side projection compresses entire hairs to horizontal
            # bands at the underside. Preserve the broad color patches but
            # turn the grain lengthwise, fading before the foreleg seams.
            var source=color.duplicate()
            for y in range(822,1510):
                for x in range(1745,1839):
                    var span=absf(x-1791.5)
                    var halfwidth=lerpf(46.,13.,smoothstep(1040.,1198.,y))
                    var fade=1.-smoothstep(.58*halfwidth,halfwidth,span)
                    fade*=smoothstep(822.,946.,y)*(1.-smoothstep(1375.,1510.,y))
                    if fade<=0.:continue
                    var bend=noise.get_noise_2d(.25*x,.06*y)
                    var axis=x+2.3*bend+.015*(y-1270.)*sin(x*.016)
                    var clump=noise.get_noise_2d(axis*.96,y*.135)
                    var strand=noise.get_noise_2d(axis*3.8+clump,y*.36)
                    var d=int(23.*bend+10.*clump+5.*strand)
                    var field=Color(0.,0.,0.,0.)
                    for k in range(-10,11):
                        field+=source.get_pixel(x,y+d+6*k)*float(11-abs(k))
                    field*=(1.+.17*clump+.215*strand+.09*bend)/121.
                    color.set_pixel(x,y,source.get_pixel(x,y).lerp(field,.97*fade))
            # Use the finished collar atlas to match the cheeks to the neck.
            var coords=FileAccess.get_file_as_bytes(path+"collar.bin").to_float32_array()
            row=0
            for y in range(78,781):
                var v=lerpf(data[0],data[last*805],(y-32.)/960.)
                while row<last-1 and data[(row+1)*805]>v:row+=1
                var f=inverse_lerp(data[row*805],data[(row+1)*805],v)
                for x in range(1536):
                    var a=minf(159.999,absf(x-767.5)*160./741.)
                    if a<78.:continue
                    var k=row*161+int(a)
                    var coord=Vector3.ZERO
                    for j in 2:
                        var i=(k+j*161)*3
                        var q=Vector3(coords[i],coords[i+1],coords[i+2]).lerp(Vector3(coords[i+3],coords[i+4],coords[i+5]),a-int(a))
                        coord+=q*(f if j else 1.-f)
                    var sweep=noise.get_noise_2d(x*.21,y*.59)
                    var t=1.-smoothstep(1.,1.68,coord.z+.085*sweep)
                    t*=smoothstep(78.,97.,a)*smoothstep(78.,125.,y)*(1.-smoothstep(659.,780.,y))
                    if t<=0.:continue
                    var patch=sample_color(color,1791.5+signf(x-767.5)*coord.x,coord.y)
                    var fibre=noise.get_noise_2d(x*.32,(y-.45*absf(x-767.5)+sweep*4.)*1.9)
                    color.set_pixel(x,y+1024,color.get_pixel(x,y+1024).lerp(patch*(1.+.19*fibre),.90*t))
        rough.resize(1536,2048,Image.INTERPOLATE_BILINEAR)
        normal.resize(1536,2048,Image.INTERPOLATE_BILINEAR)
        for entry in [rough,normal]:
            entry.crop(2048,2048)
            entry.blit_rect(entry.duplicate(),Rect2i(416,0,512,2048),Vector2i(1536,0))
        # Orient small-scale texture relief along the actual throat fur.
        for y in range(1550,1980):
            for x in range(1670,1914):
                var a=smoothstep(1550.,1660.,y)*(1.-smoothstep(85.,122.,absf(x-1792.)))
                var dx=color.get_pixel(x+1,y).get_luminance()-color.get_pixel(x-1,y).get_luminance()
                var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                var bump=Vector3(-1.27*dx,1.1*dy,1.).normalized()
                normal.set_pixel(x,y,normal.get_pixel(x,y).lerp(Color(.5+.5*bump.x,.5+.5*bump.y,.5+.5*bump.z),a))
                rough.set_pixel(x,y,rough.get_pixel(x,y).lerp(Color(1,.84+.09*dx,0),a))
        if dog:
            # Two periodic ear strips, with a soft transition over the rolled rim.
            for side in [-1,1]:
                var top=20 if side<0 else 272
                for y in range(top-12,top+234):
                    var h=clampf(1.-(y-top)/216.,0.,1.)
                    var width=44.
                    var heights=[0.,.171,.445,.719,.893,.969,1.]
                    var widths=[44.,83.,105.,101.,78.,43.,8.]
                    for j in 6:
                        if h<=heights[j+1]:
                            width=lerpf(widths[j],widths[j+1],inverse_lerp(heights[j],heights[j+1],h))
                            break
                    for x in range(1232,1536):
                        var angle=(x-1384.)*PI/136.
                        var c=cos(angle)
                        var s=sin(angle)
                        var u=590.+32.*h+s*width*.84
                        var inner=sample_color(base,u if side<0 else 922.-u,692.-194.*h)
                        var outer=sample_color(base,1004.+28.*h+s*width*.46,699.-192.*h)
                        var grain_ear=noise.get_noise_3d(48.*s,48.*c,y*.92)
                        var tone=outer.lerp(inner,smoothstep(-.47,.44,c+.13*grain_ear))
                        var rim=1.-smoothstep(.06,.48,absf(c))
                        color.set_pixel(x,y,tone*(1.+.08*grain_ear+.07*rim))
                        rough.set_pixel(x,y,Color(1,.79+.064*grain_ear,0))
                for y in range(top-8,top+228):
                    for x in range(1236,1533):
                        var dx=color.get_pixel(x+1,y).get_luminance()-color.get_pixel(x-1,y).get_luminance()
                        var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                        var n=Vector3(-dx*1.28,dy*1.28,1.).normalized()
                        normal.set_pixel(x,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
            # Microrelief follows the nasal planum. Fade it inside each pit.
            for y in range(1156,1442):
                var v=900.-(y-1056.)*266./960.
                for x in range(598,938):
                    var z=nasal_width[(y-1156)*340+x-598]
                    var shape=Vector2(z/36.,(v-828.)/28.).length()
                    var mask=1.-smoothstep(.82,1.14,shape)
                    if mask<=0.:continue
                    var h=v-834.+3.4*smoothstep(22.,39.,z)
                    var pit=Vector2((z-20.)/10.6,h/7.35).length()
                    var flare=smoothstep(25.,38.,z)
                    var slit=Vector2((z-28.)/10.,h/lerpf(3.65,1.32,flare)).length()
                    var blend=maxf(.46-absf(pit-slit),0.)
                    pit=minf(pit,slit)-blend*blend/1.84
                    var skin=smoothstep(.61,1.16,pit)
                    var r=leather(grain,x,y)
                    var dx=leather(grain,x+1,y)-leather(grain,x-1,y)
                    var dy=leather(grain,x,y+1)-leather(grain,x,y-1)
                    var n=Vector3(-dx*.51,dy*.56,1.).normalized()
                    var c=color.get_pixel(x,y)
                    # Deepen the recess while retaining a narrow, damp outer rim.
                    var edge=exp(-pow((pit-1.11)/.24,2))
                    var tint=c*Color(.76,.78,.82)*(.38+.62*skin+.18*(r-.5))
                    tint=tint.lerp(Color(.017,.014,.015),(.8-.46*flare)*(1.-skin))
                    tint+=Color(.045,.037,.032)*edge*(.45+.55*r)
                    color.set_pixel(x,y,c.lerp(tint,mask))
                    normal.set_pixel(x,y,normal.get_pixel(x,y).lerp(Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z),mask*skin))
                    rough.set_pixel(x,y,rough.get_pixel(x,y).lerp(Color(1,lerpf(.93,.51-.13*r,skin)-.13*edge,0),mask))
        if not dog:
            # Follow the tiger's sculpted nasal wings in the head chart.
            for y in range(1250,1440):
                var v=938.-(y+.5-1056.)*388./960.
                for x in range(680,856):
                    var z=absf(x-767.5)
                    var h=v-816.+.40*(z-42.)
                    var pit=Vector2((z-42.)/18.,h/7.2).length()
                    var edge=exp(-pow((pit-1.07)/.25,2))
                    var rise=1.-smoothstep(0.,5.,798.+6.5*exp(-pow(z/29.,2))-v)
                    var lower=1.-smoothstep(839.,846.,v+.46*z)
                    var area=rise*lower*(1.-smoothstep(58.,70.,z))
                    if area<=0.:continue
                    var c=color.get_pixel(x,y)
                    var pink=smoothstep(.048,.156,c.r-c.g)
                    var skin=pink*(1.-smoothstep(51.,64.,z))
                    var well=1.-smoothstep(.56,1.23,pit)
                    var r=leather(grain,x,y)
                    var spot=noise.get_noise_2d(.61*x,.56*y)
                    var dx=leather(grain,x+1,y)-leather(grain,x-1,y)
                    var dy=leather(grain,x,y+1)-leather(grain,x,y-1)
                    var n=Vector3(-dx*.68,dy*.67,1.).normalized()
                    var tint=c*(1.+skin*(.22*(r-.54)+.12*spot))
                    tint=tint.lerp(Color(.035,.017,.021),.82*well)
                    var mask=area*maxf(skin,well)
                    color.set_pixel(x,y,c.lerp(tint,area))
                    normal.set_pixel(x,y,normal.get_pixel(x,y).lerp(Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z),mask*(1.-well)))
                    rough.set_pixel(x,y,rough.get_pixel(x,y).lerp(Color(1,lerpf(.55-.17*r-.105*edge,.9,well),0),mask))
            # Match the end of the longitudinal torso wrap around the
            # tail base. Blend to short downward fur inside the ring.
            for y in range(814,1007):
                for x in range(1342,1479):
                    var h=(909.5-y)/(1040.*.0795)
                    var z=(x-1409.5)/(1040.*.05088*(1.+.11*h))
                    var r=Vector2(z,h).length()
                    var angle=atan2(z,-h)
                    var edge=sample_color(color,1791.5+249.*angle/PI,31.5)
                    var wave=noise.get_noise_2d(.36*x,.13*y)
                    var tip=noise.get_noise_2d(x*2.1+1.7*wave,y*.39)
                    var lock=noise.get_noise_2d(x*.81+.11*y,y*.19)
                    var line=h-.33*z*z+.062*wave+.045*lock+.022*tip
                    var mark=1.-smoothstep(.039,.134,absf(line+.43))
                    var basecoat=Color(.582,.349,.207).lerp(Color(.802,.731,.629),smoothstep(.49,1.,-line))
                    var c=basecoat.lerp(Color(.126,.085,.073),mark*.9)
                    c*=1.+.22*tip+.17*lock+.11*wave
                    color.set_pixel(x,y,c.lerp(edge,smoothstep(.57,.967,r+.02*wave)))
                    rough.set_pixel(x,y,Color(1.,.815+.04*lock,0.))
                    var n=Vector3(.24*tip,.11*wave,1.).normalized()
                    normal.set_pixel(x,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
            for y in range(668,805):
                for x in range(1316,1453):
                    color.set_pixel(x,y,mantle(base,noise,.862+(736.-y)/2100.,1.25264,(x-1384.)/2100.))
                    rough.set_pixel(x,y,Color(1,.81,0))
                    normal.set_pixel(x,y,Color(.5,.5,1))
            # Unroll the two ear cups. Use periodic coordinates on the back
            # so the pale patch and guard hairs cross the UV cut together.
            for side in [-1,1]:
                var top=20 if side<0 else 272
                for y in range(top-12,top+234):
                    var h=clampf(1.-(y-top)/216.,0.,1.)
                    var width=54.*sqrt(maxf(0.,1.-pow((h-.43)/.58,2.)))
                    for x in range(1232,1536):
                        var a=(x-1384.)*PI/136.
                        var c=cos(a)
                        var s=sin(a)
                        var u=529.+21.*h+s*width*.72
                        var inner=sample_color(base,u if side<0 else 780.-u,599.-93.*h)
                        var fibre=noise.get_noise_3d(49.*s+side*6.,50.*c,y*.38)
                        var tuft=noise.get_noise_3d(13.*s,14.*c+side*3.,y*.095)
                        var mark=Vector2((s+.06*side+.16*(h-.59))/.57,(h-.59)/.197)
                        var guard=noise.get_noise_3d(140.*s+side*3.+.18*y,90.*c,y*.67)
                        var edge=mark.length()+.115*tuft+.058*fibre+.085*guard
                        var pale=1.-smoothstep(.86,1.13,edge)
                        var streak=sample_color(base,531.+34.*s,594.-74.*h+4.*c).get_luminance()
                        var outer=Color(.139,.111,.095).lerp(Color(.845,.792,.732),pale)
                        outer*=1.+(.6-.39*pale)*(streak-.41)+(.41-.27*pale)*guard
                        outer=outer.lerp(Color(.35,.223,.123),.6*(1.-smoothstep(.02,.33,h)))
                        var shade=smoothstep(-.12,.37,c+tuft*.08)
                        var coat=outer.lerp(inner*(.74+.19*h),shade)
                        color.set_pixel(x,y,coat*(1.+.19*fibre+.11*tuft))
                        rough.set_pixel(x,y,Color(1,.79+.06*fibre,0))
                for y in range(top-8,top+228):
                    for x in range(1236,1533):
                        var dx=color.get_pixel(x+1,y).get_luminance()-color.get_pixel(x-1,y).get_luminance()
                        var dy=color.get_pixel(x,y+1).get_luminance()-color.get_pixel(x,y-1).get_luminance()
                        var n=Vector3(-dx,dy,1.).normalized()
                        normal.set_pixel(x,y,Color(.5+.5*n.x,.5+.5*n.y,.5+.5*n.z))
        # Reserved atlas corner. Radial fibres, dark limbus and recessed
        # pupil use a smooth low-roughness surface for moving highlights.
        for y in 174:
            for x in 220:
                var q=Vector2(x-110.,y-73.)/(53. if dog else 56.)
                var r=q.length()
                var a=q.angle()
                var fibre=noise.get_noise_2d(a*220.,r*9.)
                var fine=noise.get_noise_2d(a*481.,r*17.)
                var iris=Color(.485,.304,.145) if dog else Color(.525,.426,.264)
                var pupil=.51 if dog else .39
                iris*=clampf(.84+.41*fibre+.245*fine+.40*q.y-.068*cos(25.*r+1.6*fibre),.18,1.35)
                var ring=smoothstep(pupil-.018,pupil+.038,r)*(1.-smoothstep(.71,1.06,r))
                var tint=Color(.036,.029,.027).lerp(iris,ring)
                var sheen=1.-smoothstep(.88,1.13,r)
                if y>=137:
                    var fur=sample_color(base,(397. if dog else 314.)+(x-110.)*.24,(700. if dog else 634.)+(y-137.)*1.05)
                    var grain_lid=noise.get_noise_2d(x*1.6,y*1.95)
                    var fold=sin((y-137.)*.58+.34*grain_lid)
                    var skin=Color(.163,.113,.099) if dog else Color(.18,.141,.12)
                    var base_lid=fur.lerp(skin,.59)*(1.+.24*grain_lid+.105*fold)
                    tint=base_lid.lerp(Color(.055,.036,.029),smoothstep(145.,164.,y))
                    sheen=.77*smoothstep(160.,166.,y)*(1.-smoothstep(38.,62.,absf(x-110.)))
                    if x<16:
                        tint=Color(.126,.088,.069).lerp(Color(.32,.25,.196),smoothstep(140.,159.,y))
                        sheen=.11
                color.set_pixel(x,y,tint)
                rough.set_pixel(x,y,Color(1,.64-.39*sheen,0))
                normal.set_pixel(x,y,Color(.5,.5,1))
        for y in range(24,116):
            for x in range(222,252):
                var strand_tint=Color(.31,.265,.24) if dog else Color(.93,.895,.82)
                color.set_pixel(x,y,strand_tint)
                normal.set_pixel(x,y,Color(.5,.5,1))
                rough.set_pixel(x,y,Color(1,.53,0))
        if dog:
            # Keep the short dorsal fur separate from the pad and nail.
            for x in range(1009,1209):
                for y in range(330,441):
                    var grain_paw=noise.get_noise_2d(x*2.4,y*.43)
                    var tuft=noise.get_noise_2d(x*.47,y*.17)
                    var tick=noise.get_noise_2d(x*4.,y*2.)
                    var pad=smoothstep(400.,421.,y+tuft*6.+grain_paw*4.)
                    var dirt=smoothstep(358.,419.,y+tuft*17.)
                    var spot=smoothstep(.34,.64,noise.get_noise_2d(.19*x,.22*y)+.18*grain_paw)
                    var c=Color(.79,.752,.695).lerp(Color(.509,.435,.361),dirt*.72+spot*.28)
                    c*=1.+.19*grain_paw+.16*tuft+.127*tick
                    c=c.lerp(Color(.167,.14,.12)*(1.+.22*tick),pad)
                    var r=.81+.06*tick
                    if x>1120:
                        var tip=smoothstep(1156.,1202.,x)
                        var stria=noise.get_noise_2d(x*.18,y*1.32)
                        c=Color(.122,.102,.094).lerp(Color(.344,.286,.213),tip)*(1.+.17*stria)
                        r=.54+.068*stria
                    color.set_pixel(x,y,c)
                    rough.set_pixel(x,y,Color(1,r,0))
                    normal.set_pixel(x,y,Color(.5+.083*grain_paw,.5+.045*tick,1))
        color.save_png(path+"atlas-color.png")
        rough.save_png(path+"atlas-roughness.png")
        normal.save_png(path+"atlas-normal.png")
    quit()

func sample_color(tex:Image,x:float,y:float)->Color:
    var i=int(x)
    var j=int(y)
    return tex.get_pixel(i,j).lerp(tex.get_pixel(i+1,j),x-i).lerp(tex.get_pixel(i,j+1).lerp(tex.get_pixel(i+1,j+1),x-i),y-j)

func leather(grain: FastNoiseLite,x:int,y:int)->float:
    return smoothstep(.0,.41,1.+grain.get_noise_2d(x*1.28,y))


# Sample a shared field along the arched neck and across the spine.
func mantle(base:Image,noise:FastNoiseLite, x:float, y:float, z:float)->Color:
    var along=x+.73*(y-1.17)
    var spread=z*(1.+.46*(.84-x))
    var flow=spread/(1.+.48*(.87-along))
    var tuft=noise.get_noise_2d(flow*273.,along*58.)
    var hair=noise.get_noise_2d(flow*1700.+tuft*1.4,along*207.)
    var grain=noise.get_noise_2d(flow*780.,along*127.)
    var drift=noise.get_noise_2d(z*47.,along*54.)
    var u=along+.006*tuft+.01*drift+.004*hair+.002*grain
    var arch=noise.get_noise_2d(along*27.,spread*28.)
    var t=absf(spread+.019*sin(along*24.)+.011*arch)
    u+=.024*arch+.004*grain+.005*sin(39.*z+along*21.)
    var line=0.
    for k in 7:
        var start=[.365,.494,.601,.718,.806,.865,.974][k]
        var width=[.017,.013,.022,.016,.013,.009,.012][k]
        var shift=sin(k*2.31+1.4)*.16*t+.019*sin(t*23.+k*.83)-.28*t
        var d=absf(u-start-shift-.112*sin(k*5.4)*z)
        if (k==2 and z<.02) or (k==4 and z>-.04):
            d=minf(d,absf(u-start-shift+.042-.28*t)+.006)
        var fade=1.-smoothstep(.13,.26,t+drift*.048)
        if k==3 or k==5:fade*=smoothstep(.008,.054,t+.011*drift)
        line=maxf(line,fade*(1.-smoothstep(width*.27,width*1.64,d)))
    var base_hair=sample_color(base,1050.+(along-.64)*73.+10.*tuft,150.+155.*z+drift*10.)
    var pigment=Color(.565,.322,.168).lerp(base_hair,.36)
    pigment=pigment.lerp(Color(.74,.567,.39),smoothstep(.8,.98,along)*.4)
    var coat=pigment.lerp(Color(.103,.081,.067)+base_hair*.069,line)
    return coat*(1.+.21*hair+.16*grain+.15*tuft+.106*drift+.055*arch)
