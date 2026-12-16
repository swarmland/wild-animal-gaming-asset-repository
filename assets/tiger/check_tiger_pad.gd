extends SceneTree

func _initialize():
    verify.call_deferred()

func verify():
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = .68
    var perspective := "--perspective" in OS.get_cmdline_user_args()
    var distance_to_subject := 9.0
    if perspective:
        distance_to_subject = 3.28 * 2.55
        camera.projection = Camera3D.PROJECTION_PERSPECTIVE
        camera.fov = rad_to_deg(2.0 * atan(0.5 / 2.55))
    root.add_child(camera)
    for lod in 3:
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var doc := GLTFDocument.new()
        var path := "res://assets/tiger/tiger-lod%d.glb" % lod
        if doc.append_from_file(path,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*","Skeleton3D")[0]
        var player: AnimationPlayer = animal.find_children("*","AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var contact = preload("res://assets/tiger/sole_contact.gd").new(animal,"tiger")
        var shade = preload("res://assets/tiger/tiger_pad.gd").new()
        root.add_child(shade)
        if not shade.bind(animal.find_children("*","MeshInstance3D")[0],rig):
            quit(1)
            return
        var ring := {}
        # Recover the rim from the actual sole geometry, independent of UVs.
        for id in shade.frames:
            var inverse: Transform3D = shade.frames[id].affine_inverse()
            var points := PackedVector3Array()
            var verts: PackedVector2Array = shade.patches[id].polygon
            for j in verts.size()-1:
                var target := verts[j]/3.2
                for local in contact.soles[id.x]:
                    var p: Vector3 = inverse*local
                    if absf(p.y)<.0001 and Vector2(p.x,p.z).distance_to(target)<.0001 and not points.has(local):
                        points.append(local)
                        break
            var expected_count: int = [32,22,14][lod] if id.y==0 else [11,8,5][lod]
            if points.size()!=expected_count:
                print("Unexpected pad ring ",id," ",points.size()," expected ",expected_count)
                quit(1)
                return
            ring[id]=points
        for clip in ["Stalk","LookAround"]:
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
                    var pose := rig.global_transform*rig.get_bone_global_pose(bone.x)
                    if not patch.visible or not h.is_finite():
                        quit(1)
                        return
                    for j in ring[bone].size():
                        var local: Vector3 = ring[bone][j]
                        var unit := patch.polygon[j]/3.2
                        var world: Vector3 = pose*local
                        var floor_point := Vector3(world.x,0.,world.z)
                        var expected := camera.unproject_position(floor_point)
                        peak=maxf(peak,expected.distance_to(patch.transform*unit))
                        error_y=maxf(error_y,absf(world.y-h.x-unit.dot(Vector2(h.y,h.z))))
                        tested+=1
            print(lod," ",clip," samples ",tested," peak pixels ",peak," height error mm ",error_y*1000," span mm ",span*1000)
            if peak>(.25 if perspective else .05) or error_y>.0001 or (clip=="Stalk" and span<.001):
                quit(1)
                return
        shade.free()
        animal.free()
    quit()
