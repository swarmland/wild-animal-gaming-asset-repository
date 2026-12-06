extends SceneTree

const POSITION_METERS := 0.001
const ROTATION_DEGREES := 0.1
const SCALE_UNITS := 0.001

func _initialize() -> void:
    quit(run(OS.get_cmdline_user_args()))

func run(args: PackedStringArray) -> int:
    if args.size() != 2:
        printerr("Usage: godot --headless --script tools/check_loop.gd -- FILE.glb CLIP")
        return 2
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    # Transform tracks can be inspected without decoding embedded textures.
    state.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
    var error := document.append_from_file(args[0], state)
    if error != OK:
        printerr("Could not load %s (%s)" % [args[0], error_string(error)])
        return 2
    var scene := document.generate_scene(state)
    if scene == null:
        printerr("Could not generate scene from ", args[0])
        return 2
    var matches: Array[Animation] = []
    for player: AnimationPlayer in scene.find_children("*", "AnimationPlayer", true, false):
        if player.has_animation(args[1]):
            matches.append(player.get_animation(args[1]))
    var result := 2
    if matches.size() == 1:
        result = check_tracks(matches[0])
    else:
        printerr("Expected one clip named '%s', found %d." % [args[1], matches.size()])
    scene.free()
    return result

func check_tracks(clip: Animation) -> int:
    # Sample the authored endpoint, including when the importer enabled wrapping.
    clip.loop_mode = Animation.LOOP_NONE
    var checked := 0
    var failed := 0
    for track in clip.get_track_count():
        if clip.track_get_key_count(track) == 0 or not clip.track_is_enabled(track):
            continue
        var gap: float
        var tolerance: float
        var unit: String
        match clip.track_get_type(track):
            Animation.TYPE_POSITION_3D:
                var start := clip.position_track_interpolate(track, 0)
                gap = start.distance_to(clip.position_track_interpolate(track, clip.length))
                tolerance = POSITION_METERS
                unit = "m translation"
            Animation.TYPE_ROTATION_3D:
                var start := clip.rotation_track_interpolate(track, 0).normalized()
                var end := clip.rotation_track_interpolate(track, clip.length).normalized()
                # Relative quaternion vector length remains precise for small angles.
                var delta := start.inverse() * end
                gap = rad_to_deg(2 * atan2(Vector3(delta.x, delta.y, delta.z).length(), abs(delta.w)))
                tolerance = ROTATION_DEGREES
                unit = "degrees rotation"
            Animation.TYPE_SCALE_3D:
                var start := clip.scale_track_interpolate(track, 0)
                var difference := (start - clip.scale_track_interpolate(track, clip.length)).abs()
                gap = difference[difference.max_axis_index()]
                tolerance = SCALE_UNITS
                unit = "scale"
            _:
                continue
        checked += 1
        if not is_finite(gap) or gap > tolerance:
            failed += 1
            printerr("%s: %.6f %s (limit %.6f)" % [clip.track_get_path(track), gap, unit, tolerance])
    print("Checked %d transform tracks, %d outside tolerance." % [checked, failed])
    if checked == 0:
        printerr("Clip has no supported transform tracks.")
        return 2
    return 1 if failed else 0
