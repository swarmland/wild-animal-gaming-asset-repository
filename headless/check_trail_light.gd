extends SceneTree
func _initialize():
    run.call_deferred()
func run():
    var viewer=load("res://field.tscn").instantiate()
    root.add_child(viewer)
    viewer.set_process(false)
    viewer.index=1
    for lod in 3:
        viewer.lod=lod
        viewer.idle=false
        viewer.select()
        for i in 540:
            if i in [190,370]: viewer.toggle_idle()
            viewer._process(1./60.)
            if i%50==0:
                viewer.angle+=.52
                viewer.update_view()
            var shader=viewer.eye_pass.next_pass
            assert(shader.get_shader_parameter("ground_offset")==viewer.projection.get_shader_parameter("ground_offset"))
            assert(shader.get_shader_parameter("trail_offset")==viewer.backdrop.material.get_shader_parameter("offset"))
        print("matched trail ",lod)
    quit()
