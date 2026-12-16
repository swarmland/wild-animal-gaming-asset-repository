extends SceneTree

func _initialize():
    verify.call_deferred()

func verify():
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = 2.4
    var perspective := "--perspective" in OS.get_cmdline_user_args()
    var distance_to_subject := 3.0
    if perspective:
        distance_to_subject = 2.4 * 2.55
        camera.projection = Camera3D.PROJECTION_PERSPECTIVE
        camera.fov = rad_to_deg(2.0 * atan(0.5 / 2.55))
    root.add_child(camera)
    for lod in 3:
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var doc := GLTFDocument.new()
        var path := "res://assets/wild-dog/wild-dog-lod%d.glb" % lod
        if doc.append_from_file(path,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*","Skeleton3D")[0]
        var source: MeshInstance3D = animal.find_children("*","MeshInstance3D")[0]
        var player: AnimationPlayer = animal.find_children("*","AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var shade = preload("res://assets/wild-dog/paw_shade.gd").new()
        root.add_child(shade)
        if not shade.bind(source,rig) or shade.anchors.size()!=4:
            quit(1)
            return
        for clip in ["Trot","Listen"]:
            player.play(clip,0.)
            var peak := 0.
            var tested := 0
            var lifted := 0
            for i in 96:
                var t := i/96.
                player.seek(player.current_animation_length*t,true)
                rig.force_update_all_bone_transforms()
                camera.look_at_from_position(Vector3(sin(t*TAU),.16,cos(t*TAU)).normalized()*distance_to_subject,Vector3.ZERO)
                shade.project(rig,camera)
                for bone in shade.anchors:
                    var pose := rig.global_transform*rig.get_bone_global_pose(bone)
                    var points: PackedVector3Array = pose*shade.anchors[bone]
                    for point in points:
                        # The diffuse patch can remain after the contact darkening fades.
                        var pixel := camera.unproject_position(Vector3(point.x,0.,point.z))
                        var nearest := INF
                        for stamp in shade.stamps:
                            nearest=minf(nearest,pixel.distance_to(stamp[0].origin))
                        if point.y<.015:
                            peak=maxf(peak,nearest)
                            tested+=1
                        elif point.y>.08:
                            lifted+=1
            print(lod," ",clip," active pad samples ",tested," above 80 mm ",lifted," peak projection error px ",peak)
            if peak>.01 or tested<200 or (clip=="Trot" and lifted==0):
                quit(1)
                return
        animal.free()
        shade.free()
    quit()
