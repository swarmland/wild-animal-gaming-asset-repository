extends SceneTree

func _initialize():
    verify.call_deferred()

func verify():
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = 8.56
    var perspective := "--perspective" in OS.get_cmdline_user_args()
    var distance_to_subject := 9.0
    if perspective:
        distance_to_subject = 7.1 * 2.55
        camera.projection = Camera3D.PROJECTION_PERSPECTIVE
        camera.fov = rad_to_deg(2.0 * atan(0.5 / 2.55))
    root.add_child(camera)
    for lod in 3:
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var doc := GLTFDocument.new()
        var path := "res://assets/elephant/elephant-lod%d.glb" % lod
        if doc.append_from_file(path,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*","Skeleton3D")[0]
        var player: AnimationPlayer = animal.find_children("*","AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var contact = preload("res://assets/elephant/sole_contact.gd").new(animal,"elephant")
        var shade = preload("res://assets/elephant/sole_shade.gd").new()
        root.add_child(shade)
        if not shade.bind(contact):
            quit(1)
            return
        var ring := {}
        for bone in contact.soles:
            var rest := rig.get_bone_global_rest(bone)
            var points := PackedVector3Array()
            for local in contact.soles[bone]:
                if (rest*local).y<.005 and not points.has(local):
                    points.append(local)
            if points.size()!=[32,22,14][lod]:
                print("Unexpected sole size ",points.size())
                quit(1)
                return
            ring[bone]=points
        for clip in ["Walk","EarFan"]:
            player.play(clip,0.)
            var count := roundi(player.current_animation_length*120.)
            var peak := 0.
            var error_y := 0.
            var span := 0.
            var tested := 0
            for i in count:
                var t := float(i)/count
                player.seek(player.current_animation_length*t,true)
                rig.force_update_all_bone_transforms()
                camera.look_at_from_position(Vector3(sin(t*TAU),.09+.26*t,cos(t*TAU)).normalized()*distance_to_subject,Vector3.ZERO)
                shade.project(rig,camera)
                for bone in ring:
                    var patch: Polygon2D = shade.patches[bone]
                    var h: Vector3 = patch.material.get_shader_parameter("heights")
                    span=maxf(span,Vector2(h.y,h.z).length()*2.)
                    var frame: Transform3D = shade.frames[bone]
                    var pose := rig.global_transform*rig.get_bone_global_pose(bone)
                    if not patch.visible or not h.is_finite():
                        quit(1)
                        return
                    for local in ring[bone]:
                        var q: Vector3 = frame.affine_inverse()*local
                        var unit := Vector2(q.x,q.z).normalized()
                        var world: Vector3 = pose*local
                        var floor_point := Vector3(world.x,0.,world.z)
                        var expected := camera.unproject_position(floor_point)
                        peak=maxf(peak,expected.distance_to(patch.transform*unit))
                        error_y=maxf(error_y,absf(world.y-h.x-unit.dot(Vector2(h.y,h.z))))
                        tested+=1
            print(lod," ",clip," samples ",tested," peak pixels ",peak," height error mm ",error_y*1000," span mm ",span*1000)
            if peak>(.35 if perspective else .05) or error_y>.0001 or (clip=="Walk" and span<.02):
                quit(1)
                return
        shade.free()
        animal.free()
    quit()
