extends SceneTree
func _initialize():
    run.call_deferred()
func run():
    var f=load("res://field.tscn").instantiate()
    root.add_child(f)
    f.set_process(false)
    for idx in [0,1,2]:
        f.index=idx
        for lod in 3:
            f.lod=lod
            f.select()
            var m=f.animal.find_children("*","MeshInstance3D")[0]
            var file=FileAccess.open("/private/tmp/"+f.ANIMALS[idx][0]+"-lod"+str(lod)+".occlusion",FileAccess.WRITE)
            for id in [3,4]:
                f.player.play(f.ANIMALS[idx][id],0)
                for phase in [0,11,23,35,47,54]:
                    f.player.seek(f.player.current_animation_length*phase/60.,true)
                    f.rig.force_update_all_bone_transforms()
                    var a=PackedVector3Array()
                    for b in m.skin.get_bind_count():
                        var bone=f.rig.find_bone(m.skin.get_bind_name(b))
                        if bone<0:bone=m.skin.get_bind_bone(b)
                        var t=f.rig.get_bone_global_pose(bone)*m.skin.get_bind_pose(b)
                        a.append_array([t.basis.x,t.basis.y,t.basis.z,t.origin])
                    file.store_buffer(a.to_byte_array())
            file.close()
    quit()
