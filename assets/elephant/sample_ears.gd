extends SceneTree

# Run once per export. Blender reads these column-major 4x3 skin transforms.
func _initialize():
    sample.call_deferred()

func sample():
    var args := OS.get_cmdline_user_args()
    if (args.size() != 1 and not (args.size()==2 and args[1] in ["--switches","--tail"])) or not DirAccess.dir_exists_absolute(args[0]):
        push_error("Pass an existing temporary directory after --")
        quit(1)
        return
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var path := "res://assets/elephant/elephant-lod%d.glb" % lod
        if doc.append_from_file(path, state) != OK:
            quit(1)
            return
        var animal := doc.generate_scene(state, 120.0, false, false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
        var mesh: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
        var player: AnimationPlayer = animal.find_children("*", "AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var file := FileAccess.open(args[0].path_join("elephant-lod%d" % lod + (".switches" if args.has("--switches") else (".tailposes" if args.has("--tail") else ".earposes"))), FileAccess.WRITE)
        if file == null:
            push_error("Could not open pose output")
            quit(1)
            return
        var probe := mesh.find_blend_shape_by_name("Probe")
        if probe < 0:
            quit(1)
            return
        file.store_line(FileAccess.get_sha256(path))
        var switches := OS.get_cmdline_user_args().has("--switches")
        if switches:
            var contact = preload("res://assets/elephant/sole_contact.gd").new(animal, "elephant")
            var clips = ["EarFan", "Walk"]
            for clip in clips:
                player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
            for direction in 2:
                for phase in 16:
                    player.play(clips[1-direction], 0.)
                    player.seek(phase * player.current_animation_length / 16., true)
                    contact.begin(player, clips[direction], direction == 0)
                    for k in 32:
                        player.advance(1./24.)
                        contact.advance_step(1./24.)
                        record(file, rig, mesh, -1)
        else:
            for clip in ["Walk", "EarFan"]:
                player.play(clip, 0.0)
                for phase in roundi(player.current_animation_length * 120.0):
                    player.seek(phase / 120.0, true)
                    record(file, rig, mesh, -1 if args.has("--tail") else probe)
        file.close()
        animal.free()
    quit()

func record(file: FileAccess, rig: Skeleton3D, mesh: MeshInstance3D, probe: int):
    rig.force_update_all_bone_transforms()
    var transforms := PackedVector3Array()
    for i in mesh.skin.get_bind_count():
        var bone := rig.find_bone(mesh.skin.get_bind_name(i))
        if bone < 0:
            bone = mesh.skin.get_bind_bone(i)
        var t := rig.get_bone_global_pose(bone) * mesh.skin.get_bind_pose(i)
        transforms.append_array([t.basis.x, t.basis.y, t.basis.z, t.origin])
    if probe < 0:
        for i in mesh.get_blend_shape_count():
            file.store_float(mesh.get_blend_shape_value(i))
    else:
        file.store_float(mesh.get_blend_shape_value(probe))
    file.store_buffer(transforms.to_byte_array())
