extends SceneTree

func sample_at(img:Image,x:float,y:float)->Color:
    x-=.5
    y-=.5
    var i=int(x)
    var j=int(y)
    return img.get_pixel(i,j).lerp(img.get_pixel(i+1,j),x-i).lerp(img.get_pixel(i,j+1).lerp(img.get_pixel(i+1,j+1),x-i),y-j)

func _initialize():
    var source=Image.load_from_file("/private/tmp/inner-base.png")
    var out=source.duplicate()
    var p=FileAccess.get_file_as_bytes("/private/tmp/inner.bin").to_float32_array()
    var noise=FastNoiseLite.new()
    noise.frequency=1.
    noise.seed=419
    for y in range(1088,1695):
        for x in range(1680,1904):
            var u=x-1791.5
            var width=lerpf(55.,101.,smoothstep(1130.,1210.,y)*(1.-smoothstep(1300.,1440.,y)))
            var mask=smoothstep(1088.,1218.,y)*(1.-smoothstep(1536.,1695.,y))
            mask*=1.-smoothstep(.54*width,width,absf(u))
            var drift=noise.get_noise_2d(x*.055,y*.014)
            var axis=x+1.8*drift+.015*u*sin(y*.033)
            var lock=noise.get_noise_2d(axis*.19,y*.027)
            var hair=noise.get_noise_2d(axis*.92+lock*.62,y*.094)
            var fine=noise.get_noise_2d(axis*2.7,y*.12)
            var field=Color(.839,.798,.731).lerp(Color(.714,.464,.244),smoothstep(1400.,1600.,y+drift*29.+12.*lock))
            field=field.lerp(Color(.68,.41,.213),.52*smoothstep(31.,77.,absf(u)+drift*9.))
            field*=1.+.116*drift+.14*lock+.141*hair+.093*fine
            source.set_pixel(x,y,source.get_pixel(x,y).lerp(field,.97*mask))
    out=source.duplicate()
    for i in range(0,p.size(),7):
        var x=p[i]
        var y=p[i+1]
        var d=p[i+6]
        var old=sample_at(source,p[i+2],p[i+3])
        var rim=sample_at(source,p[i+4],p[i+5])
        var drift=noise.get_noise_2d(.055*x,.037*y)
        var axis=x-.15*y+drift*2.
        var lock=noise.get_noise_2d(.21*axis,.059*y)
        var hair=noise.get_noise_2d(axis*.86+lock*.36,y*.137)
        var fine=noise.get_noise_2d(axis*1.68,y*.21)
        var cream=Color(.85,.8,.732)
        var field=cream.lerp(Color(.682,.422,.213),1.-smoothstep(539.,590.,y+8.*drift+3.*lock))
        field=field.lerp(old,.094)*(1.+.12*drift+.119*lock+.128*hair+.097*fine)
        var c=rim.lerp(old,.16*smoothstep(0.,8.,d))
        c=c.lerp(field,smoothstep(.5,10.,d))
        out.set_pixel(int(x),int(y),c)
    var a=FileAccess.get_file_as_bytes("/private/tmp/join.bin").to_float32_array()
    for pass_id in 6:
        for k in range(0,a.size(),4):
            var delta=sample_at(source,a[k+2],a[k+3])-sample_at(out,a[k],a[k+1])
            for j in 2:
                for i in 2:
                    var x=int(a[k]-.5)+i
                    var y=int(a[k+1]-.5)+j
                    out.set_pixel(x,y,out.get_pixel(x,y)+delta)
    out.save_png("/private/tmp/inner-result.png")
    quit()

