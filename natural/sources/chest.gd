extends SceneTree

func sample_at(img:Image,x:float,y:float)->Color:
    x-=.5
    y-=.5
    var i=int(x)
    var j=int(y)
    return img.get_pixel(i,j).lerp(img.get_pixel(i+1,j),x-i).lerp(img.get_pixel(i,j+1).lerp(img.get_pixel(i+1,j+1),x-i),y-j)

func _initialize():
    var p=FileAccess.get_file_as_bytes("/private/tmp/chest.bin").to_float32_array()
    var a=FileAccess.get_file_as_bytes("/private/tmp/chest-join.bin").to_float32_array()
    var noise=FastNoiseLite.new()
    noise.frequency=1.
    noise.seed=948
    for layer in 3:
        var source=Image.load_from_file("/private/tmp/chest-base%d.png"%layer)
        var out=source.duplicate()
        var scale_u=source.get_width()/1536.
        for i in range(0,p.size(),7):
            var x=p[i]
            var y=p[i+1]
            var d=p[i+6]
            if floori((x-.5)*scale_u)==floori((x-1.5)*scale_u):continue
            var old=sample_at(source,p[i+2]*scale_u,p[i+3])
            var rim=sample_at(source,p[i+4]*scale_u,p[i+5])
            var side=1. if x>1240 else -1.
            var w=(x-(1311 if side>0 else 1182))*side
            var shift=noise.get_noise_2d(x*.049,y*.035)
            var grain=noise.get_noise_2d(x*.51,y*.53)
            var u=336.+w*2.75+side*17.+7.*shift-.27*(y-927.)
            var v=245.+(y-845.)*1.86+.005*w*w+shift*5.
            var field=sample_at(source,u*scale_u,v)
            if layer==0:
                var fine=sample_at(source,322.+w*2.95+side*61.,377.+108.*sin((y-923.)*.019)+shift*4.)
                var bend=noise.get_noise_2d(.061*x,.026*y)
                var fold=y+.009*w*w+.21*w+2.1*shift+3.*bend
                var sweep=fold*.85+1.1*sin(fold*.17)+.33*grain
                var furrow=pow(.5+.5*cos(sweep),4.)
                var lip=pow(.5+.5*cos(sweep+1.55),3.)
                var strength=(.12+.53*smoothstep(882.,931.,y))*(.72+.52*bend)
                var detail=1.+.114*grain+.07*shift+strength*(.101*lip-.225*furrow)
                field=field.lerp(fine,.17).lerp(old,.18)*detail
                field=Color(.52,.415,.344).lerp(field,1.075)
            elif layer==2:
                field=field.lerp(Color(.5,.5,1.),.55)
                if side<0:field.r=1.-field.r
            var boundary=rim.lerp(old,.84*smoothstep(.5,5.,d))
            out.set_pixel(int(x*scale_u),int(y),boundary.lerp(field,smoothstep(1.,23.,d)))
        if layer==0:
            var edges=FileAccess.get_file_as_bytes("/private/tmp/chest-edges.bin").to_float32_array()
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
        out.save_png("/private/tmp/chest-result%d.png"%layer)
    quit()

