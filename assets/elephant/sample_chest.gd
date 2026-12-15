extends SceneTree

# Run once per export. Blender reads these column-major 4x3 skin transforms.
func _initialize():
    sample.call_deferred()

func sample():
    var args := OS.get_cmdline_user_args()
    if args.size() != 1 or not DirAccess.dir_exists_absolute(args[0]):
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
        var file := FileAccess.open(args[0].path_join("elephant-lod%d.chestposes" % lod), FileAccess.WRITE)
        if file == null:
            push_error("Could not open pose output")
            quit(1)
            return
        var probe := mesh.find_blend_shape_by_name("Probe")
        if probe < 0:
            quit(1)
            return
        file.store_line(FileAccess.get_sha256(path))
        for clip in ["Walk", "EarFan"]:
            player.play(clip, 0.0)
            for phase in roundi(player.current_animation_length * 120.0):
                player.seek(phase / 120.0, true)
                rig.force_update_all_bone_transforms()
                var transforms := PackedVector3Array()
                for i in mesh.skin.get_bind_count():
                    var bone := rig.find_bone(mesh.skin.get_bind_name(i))
                    if bone < 0:
                        bone = mesh.skin.get_bind_bone(i)
                    var t := rig.get_bone_global_pose(bone) * mesh.skin.get_bind_pose(i)
                    transforms.append_array([t.basis.x, t.basis.y, t.basis.z, t.origin])
                for index in mesh.get_blend_shape_count():
                    file.store_float(mesh.get_blend_shape_value(index))
                file.store_buffer(transforms.to_byte_array())
        file.close()
        animal.free()
    quit()
