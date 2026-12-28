extends SceneTree

func _initialize():
    var n=int(OS.get_cmdline_user_args()[0])
    var uv=FileAccess.get_file_as_bytes("/private/tmp/tiger-sleeves.bin").to_float32_array()
    var rings=uv.size()/(4*(n+1))
    var path="/private/tmp/tiger-atlas-"
    var color=Image.load_from_file(path+"color.png")
    var normal=Image.load_from_file(path+"normal.png")
    var rough=Image.load_from_file(path+"roughness.png")
    var noise=FastNoiseLite.new()
    noise.frequency=.195
    noise.seed=372
    for y in range(110,476):
        if y>280 and y<305:continue
        var side=1 if y>=305 else 0
        var row_y=y-195*side
        var t=clampf((270.-row_y-.5)/150.,0.,1.)
        var row=t*(rings-1)
        var j=mini(int(row),rings-2)
        for x in range(670,911):
            var a=(x+.5-680.)/220.
            a-=floor(a)
            var angle=(a-.5)*TAU
            var lateral=sin(angle)
            var front=cos(angle)
            var k=int(a*n)
            var c=Color.BLACK
            var p=Vector2.ZERO
            for r in 2:
                var i=2*((side*rings+j+r)*(n+1)+k)
                var q=Vector2(uv[i],uv[i+1]).lerp(Vector2(uv[i+2],uv[i+3]),a*n-k)
                p+=q*(row-j if r else 1.-row+j)
            var u=int(p.x-.5)
            var v0=int(p.y-.5)
            var fx=p.x-.5-u
            c=color.get_pixel(u,v0).lerp(color.get_pixel(u+1,v0),fx).lerp(
                color.get_pixel(u,v0+1).lerp(color.get_pixel(u+1,v0+1),fx),p.y-.5-v0)
            var fibre=noise.get_noise_3d(front*108.,lateral*108.,y*.64)
            var clump=noise.get_noise_3d(front*26.,lateral*26.,y*.29)
            var grain=noise.get_noise_3d(front*183.,lateral*183.,y*1.8)
            var fade=smoothstep(.0,.19,t)*(1.-smoothstep(.77,1.,t))
            var inner=1.-smoothstep(-.66,.02,lateral+.12*clump+.08*fibre)
            var field=Color(.702,.439,.246).lerp(Color(.868,.80,.706),inner)
            field=field.lerp(c,.29)
            var shift=.038*clump+.022*fibre+.012*grain
            var h=t+.024*side+.107*front-.046*lateral+shift
            var rear=1.-smoothstep(-.55,.36,front+.15*clump)
            var stripe=1.-smoothstep(.012,.055,absf(h-.59)+.034*(1.-rear))
            var lower=1.-smoothstep(.005,.039,absf(h-.37-.04*lateral)+.026*(1.-rear))
            var ink=maxf(stripe,lower)*smoothstep(-.15,.46,-front-.28*lateral+.14*clump)
            field=field.lerp(Color(.109,.084,.072),ink*.94)
            field*=1.+.13*clump+.20*fibre+.12*grain
            color.set_pixel(x,y,c.lerp(field,fade))
            var v=Vector3(.62*fibre,.23*grain,1.).normalized()
            normal.set_pixel(x,y,Color(.5+.5*v.x,.5+.5*v.y,.5+.5*v.z))
            rough.set_pixel(x,y,Color(1,.79+.05*grain,0))
    # Sample each leg's original boundary texels independently, then
    # carry the dark bars into the pale inner coat around the heel.
    uv=FileAccess.get_file_as_bytes("/private/tmp/tiger-hocks.bin").to_float32_array()
    rings=uv.size()/(4*(n+1))
    var base=Image.load_from_file("res://sources/tiger.png")
    for side in 2:
        var left=50+350*side
        for y in range(548,873):
            var t=clampf((860.-y-.5)/300.,0.,1.)
            var row=t*(rings-1)
            var j=mini(int(row),rings-2)
            for x in range(left-12,left+312):
                var a=(x+.5-left)/300.
                a-=floor(a)
                var angle=(a-.5)*TAU
                var lateral=sin(angle)
                var front=cos(angle)
                var k=int(a*n)
                var p=Vector2.ZERO
                for r in 2:
                    var i=2*((side*rings+j+r)*(n+1)+k)
                    var q=Vector2(uv[i],uv[i+1]).lerp(Vector2(uv[i+2],uv[i+3]),a*n-k)
                    p+=q*(row-j if r else 1.-row+j)
                var c=sample_at(color,p)
                var fibre=noise.get_noise_3d(front*166.,lateral*166.,y*.76+side*73.)
                var clump=noise.get_noise_3d(front*31.,lateral*31.,y*.29+side*22.)
                var grain=noise.get_noise_3d(front*235.,lateral*235.,y*1.91+side*19.)
                var fade=smoothstep(0.,.16,t)*(1.-smoothstep(.82,1.,t))
                var inner=1.-smoothstep(-.58,.18,lateral+.084*clump+.045*fibre)
                var sample_x=lerpf(545.,576.,t)-front*13.+clump*3.
                var sample_y=436.-t*128.+6.*front+2.*fibre
                var cream=Color(.826,.75,.662).lerp(sample_at(base,Vector2(sample_x,sample_y)),.28)
                var field=Color(.679,.423,.239).lerp(cream,inner)
                var streak=.024*clump+.012*fibre+.007*grain
                var h=t+.053*front+.048*lateral+.012*side+streak
                var wave=.042*sin(angle*2.+.8*side)+.015*cos(3.*angle+.4)
                var taper=smoothstep(-.91,.33,-front+.44*lateral+.17*clump)
                var upper=absf(h-.715-wave*.61)+.022*inner+.015*(1.-taper)
                var ring=1.-smoothstep(.016,.066,upper)
                var hook=1.-smoothstep(.008,.054,absf(h-.49+.046*front+wave)+.026*(1.-taper))
                var fork=1.-smoothstep(.004,.035,absf(h-.655+.13*front+wave*.45)+.018*(1.-lateral))
                var ink=maxf(ring,maxf(hook*taper,fork*smoothstep(.25,.83,lateral)))
                field=field.lerp(Color(.089,.066,.051),ink*.94)
                field=field.lerp(c,.22*(1.-inner))
                field*=1.+.14*clump+.23*fibre+.13*grain
                color.set_pixel(x,y,c.lerp(field,fade))
                var v=Vector3(.60*fibre,.22*grain,1.).normalized()
                normal.set_pixel(x,y,Color(.5+.5*v.x,.5+.5*v.y,.5+.5*v.z))
                rough.set_pixel(x,y,Color(1,.78+.06*grain,0))
    var anatomy=FileAccess.get_file_as_bytes("/private/tmp/tiger-hip-position.bin").to_float32_array()
    var hip=FileAccess.get_file_as_bytes("/private/tmp/tiger-hips.bin").to_float32_array()
    for side in 2:
        var left=728+144*side
        for y in range(510,1011):
            var j=posmod(y-520,480)
            var k=(side*480+j)*4
            var lo=Vector2(hip[k],hip[k+1])
            var hi=Vector2(hip[k+2],hip[k+3])
            var angle=TAU*(j+.5)/480.
            var front=cos(angle)
            var outer=sin(angle)
            var start=sample_at(color,lo)
            var finish=sample_at(color,hi)
            for x in range(left-9,left+134):
                var t=clampf((x+.5-left)/124.,0.,1.)
                var tuft=noise.get_noise_3d(x*.61,front*97.,outer*97.)
                var grain=noise.get_noise_3d(x*1.43,front*254.,outer*254.)
                var clump=noise.get_noise_3d(x*.19,front*21.,outer*21.)
                var rear=1.-smoothstep(-.98,-.49,front)
                var u=lerpf(430.+front*38.,545.+front*102.,t)+9.*sin(PI*t)+1.6*tuft
                var v=lerpf(302.,110.+rear*48.,t)-13.*front*sin(PI*t)+1.5*tuft
                var pos=3*((side*480+j)*124+clampi(x-left,0,123))
                var px=anatomy[pos]
                var py=anatomy[pos+1]
                var across=smoothstep(-.25,.43,outer)*(1.-smoothstep(.58,.86,t))
                var h=clampf((py-.47)/.46,0.,1.)
                var axis=px+.53
                var center=430.+132.*h+18.*sin(h*PI)
                var width=323.+130.*h
                var tangent=1.42*tuft+1.96*clump
                var su=center+width*axis+tangent+(side-.5)*7.
                var sv=296.-194.*h+1.4*grain+1.6*clump
                var shade=sample_at(base,Vector2(lerpf(u,su,across),lerpf(v,sv,across)))
                var inner=smoothstep(-.08,.67,-outer+.09*tuft+.15*clump)
                var pale=sample_at(base,Vector2(559.+front*14.+21.*t,387.-73.*t+4.*tuft))
                var ink=1.-smoothstep(.163,.308,shade.get_luminance()+.018*tuft)
                var warmth=Color(.634,.378,.226).lerp(shade,.71)
                warmth=warmth.lerp(Color(.118,.081,.058),ink*.69*smoothstep(.05,.56,outer))
                # Follow the actual flank markings down over the gluteal
                # curve. Bend and taper each bar before it reaches the knee.
                var depth=1.-t
                var comb=depth*depth*(83.+46.*front)+4.*sin(8.*depth+angle*2.)*depth
                var swirl=noise.get_noise_3d(front*14.,outer*14.,x*.16+side*13.)
                var lock=noise.get_noise_3d(front*114.,outer*114.,x*.48+swirl*2.)
                var hair=noise.get_noise_3d(front*352.,outer*352.,x*.92+lock*2.)
                var strand_shift=clump*3.1+tuft*1.6+grain*.76+lock*2.27+hair*1.2+swirl*3.4
                var arc=j+comb+strand_shift*minf(depth*12.,1.)
                var off=4*(480*side+posmod(int(arc),480))
                var off2=4*(480*side+posmod(int(arc)+1,480))
                var st=Vector2(hip[off+2],hip[off+3]).lerp(Vector2(hip[off2+2],hip[off2+3]),arc-floor(arc))
                var stripe=sample_at(color,st)
                var strength=1.-smoothstep(.145,.407,stripe.get_luminance()+.089*depth+.032*lock)
                var tawny=Color(.659,.394,.231).lerp(shade,.41)
                var pigment=tawny.lerp(Color(.119,.082,.067),strength*.93)
                var release=.355+.09*sin(5.*angle+side)+.12*front
                var flow=smoothstep(release,release+.285,t+.057*clump+.045*swirl)*smoothstep(.05,.59,outer)
                warmth=warmth.lerp(pigment,flow)
                var field=warmth.lerp(Color(.80,.726,.646).lerp(pale,.41),inner)
                var bars=t+.16*front-.042*cos(angle*3.)+.019*tuft+.022*clump
                var band=1.-smoothstep(.008,.045,absf(bars-.43))
                var accent=1.-smoothstep(.006,.038,absf(bars-.25+.045*front))
                field=field.lerp(Color(.132,.096,.079),maxf(accent,band)*inner*.78)
                field*=1.+.10*tuft+.09*grain+.07*clump+(.21*hair+.17*lock+.118*swirl)*smoothstep(.11,.58,outer)
                var edge=smoothstep(.01,.115,t)
                var join=smoothstep(.87,.999,t+.014*clump+.016*lock)
                var c=start.lerp(field,edge).lerp(finish,join)
                color.set_pixel(x,y,c)
                var v3=Vector3(.25*grain,.57*tuft,1.).normalized()
                normal.set_pixel(x,y,Color(.5+.5*v3.x,.5+.5*v3.y,.5+.5*v3.z))
                rough.set_pixel(x,y,Color(1,.81+.052*grain,0))
    # Match the bilinear footprint at every shared end-ring vertex.
    var ends=FileAccess.get_file_as_bytes("/private/tmp/thigh-edges.bin").to_float32_array()
    for i in range(0,ends.size(),4):
        var u=int(ends[i])
        var v=int(ends[i+1]-.5)
        var tone=sample_at(color,Vector2(ends[i+2],ends[i+3]))
        for x in [u-1,u]:
            for y in [v,v+1]:
                color.set_pixel(x,y,tone)
                if y<530:color.set_pixel(x,y+480,tone)
                if y>=990:color.set_pixel(x,y-480,tone)
    # Sample the same periodic fur field in both gutters of the cut.
    for y in range(21,492):
        for x in range(492,621):
            var angle=TAU*((x-500)%112+.5)/112.
            if x<500:angle+=TAU
            var t=(y+.5-32.)/448.
            var u=cos(angle)
            var h=sin(angle)
            var tuft=noise.get_noise_3d(42.*u,42.*h,t*141.)
            var grain=noise.get_noise_3d(110.*u,110.*h,t*573.)
            var flow=noise.get_noise_3d(13.*u,13.*h,t*79.)
            var silk=noise.get_noise_3d(94.*u,94.*h,t*89.)
            var s=t+.005*tuft+.002*grain+.005*flow+.005*silk
            var stripe=0.
            for i in 11:
                var mid=[.076,.158,.247,.335,.422,.511,.602,.69,.769,.849,.918][i]
                var width=[.015,.019,.014,.02,.018,.022,.017,.019,.017,.021,.016][i]
                var tilt=.012*sin(1.92*i+angle)+.006*sin(2.*angle+i*3.41)
                var d=absf(s-mid-tilt)
                var edge=width*(1.+.21*cos(2.*angle+i)+.13*flow)
                var ink=1.-smoothstep(edge*.31,edge*1.62,d)
                if i<5:ink*=smoothstep(-.95,-.42,h+.08*flow)
                stripe=maxf(stripe,ink)
            stripe=maxf(stripe,smoothstep(.949,.971,s))
            var pale=maxf(.89*smoothstep(.21,.88,t),1.-smoothstep(-.75,.28,h+.15*flow))
            var c=Color(.61,.371,.225).lerp(Color(.747,.698,.635),pale)
            c=c.lerp(Color(.185,.146,.129),stripe)
            var brush=noise.get_noise_3d(73.*u+4.*t,73.*h-6.*t,t*42.)
            c*=1.+.24*grain+.22*tuft+.19*flow+.19*silk+.19*brush
            var tangent=Vector3(.49*silk+.21*tuft,.18*grain,1.).normalized()
            color.set_pixel(x,y,c)
            normal.set_pixel(x,y,Color(.5+.5*tangent.x,.5+.5*tangent.y,.5+.5*tangent.z))
            rough.set_pixel(x,y,Color(1.,.8+.055*grain+.03*tuft,0.))
    color.save_png(path+"color.png")
    rough.save_png(path+"roughness.png")
    normal.save_png(path+"normal.png")
    print("forelegs baked")
    quit()

func sample_at(tex:Image,p:Vector2)->Color:
    var u=int(p.x-.5)
    var v=int(p.y-.5)
    var fx=p.x-.5-u
    return tex.get_pixel(u,v).lerp(tex.get_pixel(u+1,v),fx).lerp(
        tex.get_pixel(u,v+1).lerp(tex.get_pixel(u+1,v+1),fx),p.y-.5-v)
