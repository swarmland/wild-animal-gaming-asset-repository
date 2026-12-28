extends SceneTree
func _initialize():
    check.call_deferred()

func check():
    var viewer=load("res://field.tscn").instantiate()
    root.add_child(viewer)
    viewer.set_process(false)
    var key=InputEventKey.new()
    key.pressed=true
    key.keycode=KEY_G
    for species in [0,1,2]:
        viewer.index=species
        for detail in 3:
            viewer.lod=detail
            viewer.select()
            viewer.player.seek(.42,true)
            var t=viewer.player.current_animation_position
            for cycle in 4:
                viewer._unhandled_input(key)
                var current=viewer.surface.mesh.surface_get_material(0).next_pass
                var n=0
                while current!=viewer.eye_pass:
                    assert(current!=null and n<5)
                    assert(current.get_shader_parameter("tiger_ruff") == (species==1))
                    n+=1
                    assert(current.render_priority==n)
                    assert(current.get_shader_parameter("face_coat") == (species==2))
                    current=current.next_pass
                assert(n==(5 if species and cycle%2==1 else 0))
                assert(viewer.player.current_animation_position==t)
            print(species," lod ",detail," toggle and time OK")
            await process_frame
    quit()
