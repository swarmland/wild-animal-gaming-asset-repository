extends SceneTree
func _initialize():
    var base=Image.load_from_file("res://sources/elephant.png")
    var color=Image.load_from_file("/private/tmp/base"+OS.get_cmdline_user_args()[0]+".png")
    var noise=FastNoiseLite.new()
    noise.frequency=.18
    noise.seed=392
    # Unroll both sides of the bend between the forehead and the shaft.
    # Keep the eyelid from the frontal image out of the side projection.
    for i in range(302,465):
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
        for j in range(671,709):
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
    color.save_png("/private/tmp/crown-map"+OS.get_cmdline_user_args()[0]+".png")
    quit()
func sample(tex:Image,x:float,y:float)->Color:
    var i=int(x)
    var j=int(y)
    return tex.get_pixel(i,j).lerp(tex.get_pixel(i+1,j),x-i).lerp(tex.get_pixel(i,j+1).lerp(tex.get_pixel(i+1,j+1),x-i),y-j)
