extends SceneTree
func _initialize():
    run.call_deferred()

func run():
    var f=load("res://field.tscn").instantiate()
    root.add_child(f)
    f.set_process(false)
    for idx in 3:
        f.index=idx
        for lod in 3:
            f.lod=lod
            f.distance=0.
            f.select()
            var width=f.ANIMALS[idx][6]
            var travel=0.
            var worst=0.
            var samples=0
            for resting in [false,true]:
                f.idle=resting
                f.play_clip(0)
                for step in 72:
                    f.angle=TAU*step/72.
                    f.portrait=.14*sin(step*.2)+.14
                    f.update_view()
                    f._process(1./30.)
                    if not resting:travel+=f.ANIMALS[idx][5]/30.
                    var m=f.backdrop.material
                    var shift=m.get_shader_parameter("offset")
                    for bone in f.foot_indices:
                        var pos=f.rig.global_transform*f.rig.get_bone_global_pose(bone).origin
                        pos.y=0.
                        var screen=f.camera.unproject_position(pos)/root.get_visible_rect().size
                        var world=m.get_shader_parameter("soil_origin")+screen.x*m.get_shader_parameter("soil_u")+screen.y*m.get_shader_parameter("soil_v")
                        var error=(world+Vector2(shift,0.))*width-Vector2(pos.x+travel,pos.z)
                        worst=maxf(worst,error.length())
                        samples+=1
            print(f.ANIMALS[idx][0]," LOD",lod," samples ",samples," max projection error (mm) ",worst*1000.)
            if not is_finite(worst) or worst>.0002:
                quit(1)
                return
    quit(0)
