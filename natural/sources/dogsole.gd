extends SceneTree
func _initialize():
    var color=Image.load_from_file("/private/tmp/dogsole-0.png")
    var rough=Image.load_from_file("/private/tmp/dogsole-1.png")
    var normal=Image.load_from_file("/private/tmp/dogsole-2.png")
    var n=FastNoiseLite.new()
    n.frequency=1.
    n.seed=271
    var cells=FastNoiseLite.new()
    cells.noise_type=FastNoiseLite.TYPE_CELLULAR
    cells.frequency=.34
    cells.seed=45
    var original=color.duplicate()
    var source=FileAccess.get_file_as_bytes("/private/tmp/dogsole-rim.bin").to_float32_array()
    for k in 10:
        var ring=[]
        for j in range(0,source.size(),3):
            if int(source[j])==k:ring.append(Vector2(source[j+1],source[j+2]))
        var big=k<2
        var cx=118+221*(k%2)
        var cy=621
        var extent=102 if big else 51
        if not big:
            cx=63+110*((k-2)%4)
            cy=787 if k<6 else 900
        for y in range(cy-extent,cy+extent):
            for x in range(cx-extent,cx+extent):
                var p=Vector2(x+.5-cx,y+.5-cy)/(94. if big else 46.)
                if big:p*=94./58.
                var a=p.x
                var b=p.y
                var drift=n.get_noise_2d(x*.065,y*.065)
                var grain=n.get_noise_2d(x*.49,y*.49)
                var tick=n.get_noise_2d(x*.92,y*.92)
                var pore=smoothstep(.08,.57,1.+cells.get_noise_2d(x,y))
                var r=Vector2(a*1.14,b*1.19).length()
                if big:
                    # The central pad narrows towards the two middle digits.
                    var heel=-.685+.145*b*b-.098*cos(10.*b)
                    var toe=.75-.84*pow(absf(b),1.45)
                    var width=.7-.275*a-.213*a*a
                    r=1.+maxf((absf(b)-width)*.91,maxf(a-toe,heel-a))
                    r=maxf(r,.22+.81*p.length())
                else:
                    var lean=[.27,.10,-.12,-.24][(k-2)%4]
                    var skew:float=b+lean*a-.038*sin(k*1.4)
                    r=Vector2((a-.048+.07*skew*skew)*(1.103+.044*sin(k)),skew*(1.129-.12*a+.065*cos(2.*k))).length()
                var boundary=r+.032*drift+.018*grain
                var pad=1.-smoothstep(.91,1.025,boundary)
                var base=Color(.202,.175,.158) if k%2==0 else Color(.242,.194,.161)
                var edge=smoothstep(.69,.99,r)
                var wear=smoothstep(.03,.51,drift+.39*grain-.33*absf(b))
                base=base.lerp(Color(.47,.382,.321),.38*wear)
                var pigment=base*(1.+.214*drift+.14*grain+.082*tick-.29*pore-.28*edge)
                var hair=n.get_noise_2d(x*.21,y*.91+drift*2.)
                var fur=Color(.451,.385,.319).lerp(Color(.201,.17,.14),smoothstep(.28,1.37,a))*(1.+.23*hair+.21*drift+.15*grain)
                var t:float=fposmod(p.angle()/TAU,1.)*ring.size()
                var pt:Vector2=ring[int(t)%ring.size()].lerp(ring[(int(t)+1)%ring.size()],t-floor(t))
                var fringe=original.get_pixel(int(pt.x),int(pt.y))
                var furline=smoothstep(.78,1.,p.length()*(58./94. if big else 1.)+.046*hair)
                color.set_pixel(x,y,fur.lerp(pigment,pad).lerp(fringe,furline))
                rough.set_pixel(x,y,Color(1.,lerpf(.82,.58+.07*grain+.075*pore,pad),0.))
                var tilt=Vector2(a,b)*smoothstep(.77,.956,boundary)*pad*.29
                var bevel=Vector3(tilt.x+.112*grain,tilt.y+.103*tick,1.).normalized()
                normal.set_pixel(x,y,Color(.5+.5*bevel.x,.5+.5*bevel.y,.5+.5*bevel.z))
    for k in 3:
        [color,rough,normal][k].save_png("/private/tmp/dogsole-out-%d.png"%k)
    quit()

