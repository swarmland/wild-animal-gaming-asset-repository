extends SceneTree

func _initialize():
    sample.call_deferred()

func sample():
    var args := OS.get_cmdline_user_args()
    var paws := args.size() == 2 and args[1] == "--paws"
    var count := 400 if paws else 60
    if (args.size() != 1 and not paws) or not DirAccess.dir_exists_absolute(args[0]):
        push_error("Supply an existing output directory after --")
        quit(1)
        return
    for lod in 3:
        var stem := "tiger-lod%d" % lod
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var doc := GLTFDocument.new()
        if doc.append_from_file("res://assets/tiger/" + stem + ".glb", state) != OK:
            quit(1)
            return
        var animal := doc.generate_scene(state, 120.0, false, false)
        root.add_child(animal)
        var mesh: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
        var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
        var player: AnimationPlayer = animal.find_children("*", "AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var file := FileAccess.open(args[0].path_join(stem + (".paws" if paws else ".pose")), FileAccess.WRITE)
        if not file:
            quit(1)
            return
        file.store_line(FileAccess.get_sha256("res://assets/tiger/" + stem + ".glb"))
        for clip in ["Stalk", "LookAround"]:
            player.play(clip, 0.0)
            for frame in count:
                player.seek(player.current_animation_length * frame / float(count), true)
                if not write_pose(file, mesh, rig):
                    quit(1)
                    return
        if paws:
            var grounder = preload("res://assets/tiger/sole_contact.gd").new(animal, "tiger")
            var clips := ["Stalk", "LookAround"]
            for phase in 16:
                for direction in 2:
                    player.play(clips[direction], 0.0)
                    player.seek(player.current_animation_length * phase / 16.0, true)
                    player.play(clips[1-direction], 0.36)
                    for step in 25:
                        player.advance(0.015)
                        grounder.resolve()
                        if not write_pose(file, mesh, rig):
                            quit(1)
                            return
        file.close()
        animal.free()
    quit()

func write_pose(file: FileAccess, mesh: MeshInstance3D, rig: Skeleton3D) -> bool:
    rig.force_update_all_bone_transforms()
    for index in mesh.get_blend_shape_count():
        file.store_float(mesh.get_blend_shape_value(index))
    var data := PackedVector3Array()
    for i in mesh.skin.get_bind_count():
        var joint := rig.find_bone(mesh.skin.get_bind_name(i))
        if joint < 0:
            joint = mesh.skin.get_bind_bone(i)
        if joint < 0:
            return false
        var transform := rig.get_bone_global_pose(joint) * mesh.skin.get_bind_pose(i)
        data.append_array([transform.basis.x, transform.basis.y, transform.basis.z, transform.origin])
    file.store_buffer(data.to_byte_array())
    return true
