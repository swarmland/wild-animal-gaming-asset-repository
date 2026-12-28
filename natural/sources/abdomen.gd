extends SceneTree

# Run after the foreleg and coat passes. Preserve the ends of the
# flank marks, graduating into ivory along a broken ventral midline.
func _initialize():
    var path=OS.get_cmdline_user_args()[0]
    var source=Image.load_from_file(path)
    var out=source.duplicate()
    var noise=FastNoiseLite.new()
    noise.seed=782
    noise.frequency=1.
    for y in range(302,1544):
        var longitudinal=smoothstep(302.,465.,y)*(1.-smoothstep(1350.,1544.,y))
        var curve=5.*sin(y*.014)+2.*sin(y*.037)
        for x in range(1708,1876):
            var u=x-1791.5
            var span=absf(u)
            var width=lerpf(49.,82.,smoothstep(465.,669.,y)*(1.-smoothstep(1178.,1326.,y)))
            var clear=smoothstep(576.,675.,y)*(1.-smoothstep(1096.,1186.,y))
            width=lerpf(10.,width,clear)
            var weight=longitudinal*(1.-smoothstep(.52*width,width,span))
            if weight<=0.:continue
            var drift=noise.get_noise_2d(x*.041,y*.013)
            var axis=u-curve+2.7*drift+.001*u*(y-913.)
            var tuft=noise.get_noise_2d(axis*.18,y*.031)
            var strand=noise.get_noise_2d(axis*.61+tuft*.34,y*.075)
            var tick=noise.get_noise_2d(axis*1.76+tuft*.71,y*.114)
            var d=roundi(12.*drift+14.*tuft+8.*strand+5.*tick)
            var pigment=Color(0.,0.,0.,0.)
            for k in range(-8,9):
                pigment+=source.get_pixel(x,y+d+k*2)*float(9-abs(k))
            pigment/=81.
            var edge=22.+9.*sin(.025*y+u*.036)+7.*drift+5.*tuft+2.5*strand
            var fade=1.-smoothstep(edge-15.,edge+19.,absf(u-curve))
            var cream=Color(.85,.799,.742)*(1.+.073*drift)
            pigment=pigment.lerp(cream,.83*fade*(.18+.82*clear))
            pigment*=1.+.104*tuft+.154*strand+.146*tick+.056*drift
            out.set_pixel(x,y,source.get_pixel(x,y).lerp(pigment,weight))
    assert(out.save_png(OS.get_cmdline_user_args()[1])==OK)
    quit()

