extends SceneTree
func _initialize():
    run.call_deferred()
func run():
    var f=load("res://field.tscn").instantiate()
    root.add_child(f)
    f.set_process(false)
    for idx in [2]:
        f.index=idx
        for lod in 3:
            f.lod=lod
            f.select()
            var m=f.animal.find_children("*","MeshInstance3D")[0]
            var file=FileAccess.open("/private/tmp/"+f.ANIMALS[idx][0]+"-lod"+str(lod)+".pose",FileAccess.WRITE)
            var curves=PackedFloat32Array()
            for id in [3,4]:
                f.player.play(f.ANIMALS[idx][id],0)
                for phase in 60:
                    f.player.seek(f.player.current_animation_length*phase/60.,true)
                    for ch in range(m.get_blend_shape_count()):
                        curves.append(m.get_blend_shape_value(ch))
                    var a=PackedVector3Array()
                    for b in m.skin.get_bind_count():
                        var bone=f.rig.find_bone(m.skin.get_bind_name(b))
                        if bone<0:bone=m.skin.get_bind_bone(b)
                        var t=f.rig.get_bone_global_pose(bone)*m.skin.get_bind_pose(b)
                        a.append_array([t.basis.x,t.basis.y,t.basis.z,t.origin])
                    file.store_buffer(a.to_byte_array())
            file.close()
            file=FileAccess.open("/private/tmp/wild-dog-lod"+str(lod)+".curves",FileAccess.WRITE)
            file.store_buffer(curves.to_byte_array())
            file.close()
    quit()
