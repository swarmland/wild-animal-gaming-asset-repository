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
        var stem := "wild-dog-lod%d" % lod
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var doc := GLTFDocument.new()
        if doc.append_from_file("res://assets/wild-dog/" + stem + ".glb", state) != OK:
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
        file.store_line(FileAccess.get_sha256("res://assets/wild-dog/" + stem + ".glb"))
        for clip in ["Trot", "Listen"]:
            player.play(clip, 0.0)
            for frame in count:
                player.seek(player.current_animation_length * frame / float(count), true)
                rig.force_update_all_bone_transforms()
                for index in mesh.get_blend_shape_count():
                    file.store_float(mesh.get_blend_shape_value(index))
                var data := PackedVector3Array()
                for i in mesh.skin.get_bind_count():
                    var joint := rig.find_bone(mesh.skin.get_bind_name(i))
                    if joint < 0:
                        joint = mesh.skin.get_bind_bone(i)
                    if joint < 0:
                        quit(1)
                        return
                    var transform := rig.get_bone_global_pose(joint) * mesh.skin.get_bind_pose(i)
                    data.append_array([transform.basis.x, transform.basis.y, transform.basis.z, transform.origin])
                file.store_buffer(data.to_byte_array())
        file.close()
        animal.free()
    quit()
