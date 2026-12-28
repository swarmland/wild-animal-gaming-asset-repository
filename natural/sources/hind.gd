extends SceneTree

func sample_at(img:Image,x:float,y:float)->Color:
    x-=.5
    y-=.5
    var i=int(x)
    var j=int(y)
    return img.get_pixel(i,j).lerp(img.get_pixel(i+1,j),x-i).lerp(img.get_pixel(i,j+1).lerp(img.get_pixel(i+1,j+1),x-i),y-j)

func _initialize():
    var p=FileAccess.get_file_as_bytes("/private/tmp/hind.bin").to_float32_array()
    var a=FileAccess.get_file_as_bytes("/private/tmp/hind-join.bin").to_float32_array()
    var noise=FastNoiseLite.new()
    noise.frequency=1.
    noise.seed=948
    for layer in 3:
        var source=Image.load_from_file("/private/tmp/hind-base%d.png"%layer)
        var out=source.duplicate()
        var scale_u=source.get_width()/1536.
        for i in range(0,p.size(),7):
            var x=p[i]
            var y=p[i+1]
            var d=p[i+6]
            if floori((x-.5)*scale_u)==floori((x-1.5)*scale_u):continue
            var old=sample_at(source,p[i+2]*scale_u,p[i+3])
            var rim=sample_at(source,p[i+4]*scale_u,p[i+5])
            var side=1. if x<500 else -1.
            var w=(y-(960 if side>0 else 539))*side
            var position=x-(18 if side>0 else 1311)
            var shift=noise.get_noise_2d(x*.045,y*.043)
            var grain=noise.get_noise_2d(x*.51,y*.53)
            var u=322.+w*2.7+side*33.+8.*shift+.26*(position-100.)
            var v=554.-position*1.58+.004*w*w+shift*6.
            var field=sample_at(source,u*scale_u,v)
            if layer==0:
                var bend=noise.get_noise_2d(.028*x,.062*y)
                var fold=position+.008*w*w-.29*w+2.3*shift+3.*bend
                var sweep=fold*.73+1.15*sin(fold*.17)+.38*grain
                var furrow=pow(.5+.5*cos(sweep),4.)
                var lip=pow(.5+.5*cos(sweep+1.55),3.)
                var strength=(.88-.56*smoothstep(36.,142.,position))*(.8+.51*bend)
                var detail=1.+.155*grain+.054*shift+strength*(.109*lip-.24*furrow)
                field=field.lerp(old,.13+.76*smoothstep(68.,153.,position))*detail
                field=Color(.52,.415,.344).lerp(field,1.09)
            elif layer==2:
                field=Color(1.-field.g,field.r if side>0 else 1.-field.r,field.b).lerp(Color(.5,.5,1.),.32)
            var boundary=rim.lerp(old,(.84+.16*smoothstep(89.,141.,position))*smoothstep(.5,5.,d))
            out.set_pixel(int(x*scale_u),int(y),boundary.lerp(field,smoothstep(1.,26.,d)))
        if layer==0:
            var edges=FileAccess.get_file_as_bytes("/private/tmp/hind-edges.bin").to_float32_array()
            for iteration in 12:
                for k in range(0,edges.size(),4):
                    var delta=sample_at(source,edges[k+2],edges[k+3])-sample_at(out,edges[k],edges[k+1])
                    for j in 2:
                        for i in 2:
                            var x=int(edges[k]-.5)+i
                            var y=int(edges[k+1]-.5)+j
                            var weight=(1.-absf(x+.5-edges[k]))*(1.-absf(y+.5-edges[k+1]))
                            out.set_pixel(x,y,out.get_pixel(x,y)+delta*.67*weight)
        for pass_id in 6:
            for k in range(0,a.size(),4):
                var delta=sample_at(source,a[k+2]*scale_u,a[k+3])-sample_at(out,a[k]*scale_u,a[k+1])
                for j in 2:
                    for i in 2:
                        var x=int(a[k]*scale_u-.5)+i
                        var y=int(a[k+1]-.5)+j
                        out.set_pixel(x,y,out.get_pixel(x,y)+delta)
        out.save_png("/private/tmp/hind-result%d.png"%layer)
    quit()

