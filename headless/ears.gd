extends SceneTree
func _initialize():
    run.call_deferred()
func run():
    var f=load("res://field.tscn").instantiate()
    root.add_child(f)
    f.set_process(false)
    var blends = "blends" in OS.get_cmdline_user_args()
    for idx in [0]:
        f.index=idx
        for lod in 3:
            f.lod=lod
            f.select()
            var m=f.animal.find_children("*","MeshInstance3D")[0]
            var file=FileAccess.open("/private/tmp/"+f.ANIMALS[idx][0]+"-lod"+str(lod)+(".earblend" if blends else ".earposes"),FileAccess.WRITE)
            var probe=FileAccess.open("/private/tmp/"+f.ANIMALS[idx][0]+"-lod"+str(lod)+(".blendprobe" if blends else ".loopprobe"),FileAccess.WRITE)
            var shape=m.find_blend_shape_by_name("Probe")
            for id in [3,4]:
                for start in (8 if blends else 1):
                    f.player.stop()
                    f.idle=id==4
                    f.play_clip(0)
                    var duration=f.player.current_animation_length
                    if blends:
                        f.player.seek(duration*start/8.,true)
                        f.toggle_idle()
                    for phase in (45 if blends else roundi(duration*120.)):
                        if blends:
                            if phase>0:f.player.advance(1./120.)
                            f.grounder.resolve()
                        else:f.player.seek(phase/120.,true)
                        f.rig.force_update_all_bone_transforms()
                        var a=PackedVector3Array()
                        for b in m.skin.get_bind_count():
                            var bone=f.rig.find_bone(m.skin.get_bind_name(b))
                            if bone<0:bone=m.skin.get_bind_bone(b)
                            var t=f.rig.get_bone_global_pose(bone)*m.skin.get_bind_pose(b)
                            a.append_array([t.basis.x,t.basis.y,t.basis.z,t.origin])
                        file.store_buffer(a.to_byte_array())
                        probe.store_float(m.get_blend_shape_value(shape))
            file.close()
            probe.close()
    quit()
