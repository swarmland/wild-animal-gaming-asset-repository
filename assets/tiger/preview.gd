extends SceneTree

const SPECIES = "tiger"
const CLIPS = ["Stalk", "LookAround"]
const WIDTH = 3.28
const CENTER = Vector3(-0.16, 0.63, 0)
var camera: Camera3D
var player: AnimationPlayer
var contact
var elapsed := 0.0

func _initialize():
    setup.call_deferred()

func setup():
    var state := GLTFState.new()
    state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
    var doc := GLTFDocument.new()
    var lod := clampi(int(OS.get_environment("FAUNA_LOD")), 0, 2)
    var path := "res://assets/%s/%s-lod%d.glb" % [SPECIES, SPECIES, lod]
    if doc.append_from_file(path, state) != OK:
        quit(1)
        return
    # Preserve constant foot tracks when transitioning to the standing pose.
    var animal := doc.generate_scene(state, 30.0, false, false)
    root.add_child(animal)
    player = animal.find_children("*", "AnimationPlayer")[0]
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    contact = preload("res://assets/tiger/sole_contact.gd").new(animal, SPECIES)
    for clip in CLIPS:
        player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
    if "--check-stance" in OS.get_cmdline_user_args():
        check_stance(animal)
        return
    camera = Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.keep_aspect = Camera3D.KEEP_WIDTH
    camera.size = WIDTH
    root.add_child(camera)
    var world := Environment.new()
    world.background_mode = Environment.BG_COLOR
    world.background_color = Color("#243644")
    world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    world.ambient_light_color = Color("#e2edff")
    world.ambient_light_energy = 0.65
    camera.environment = world
    for angle in [35, -130]:
        var light := DirectionalLight3D.new()
        light.rotation_degrees = Vector3(-37, angle, 0)
        light.light_energy = 1.7 if angle == 35 else 0.85
        root.add_child(light)
    show_pose(0.0)

func show_pose(seconds: float, delta := 0.0):
    var clip: String = CLIPS[int(seconds / 4.0) % 2]
    if player.current_animation != clip:
        player.play(clip, 0.36 if seconds > 0 else 0.0)
    player.advance(delta)
    contact.resolve()
    var angle := TAU * seconds / 8.0
    camera.position = CENTER + Vector3(sin(angle), 0.16, cos(angle)) * WIDTH
    camera.look_at_from_position(camera.position, CENTER)

func _process(delta):
    if player and camera:
        elapsed += delta
        show_pose(elapsed, delta)
    return false

# Compare against the rig rest pose. Removing constant glTF tracks can
# leave a foot in its previous stride pose after switching to the idle clip.
func check_stance(animal: Node3D) -> void:
    var skeleton: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    var feet := []
    for foot in ["fore1foot", "fore-1foot", "hind1foot", "hind-1foot"]:
        var bone := skeleton.find_bone(foot)
        if bone < 0:
            push_error("Missing foot bone " + foot)
            quit(1)
            return
        feet.append(bone)
    var worst := 0.0
    var stride := player.get_animation(CLIPS[0]).length
    var idle := player.get_animation(CLIPS[1]).length
    for phase in 16:
        player.play(CLIPS[0])
        player.seek(stride * phase / 16.0, true)
        for blend in [0.0, 0.36]:
            player.play(CLIPS[1], blend)
            player.advance(blend + 0.02)
            for sample in 9:
                player.seek(idle * sample / 8.0, true)
                for bone in feet:
                    var pose := skeleton.get_bone_global_pose(bone)
                    var rest := skeleton.get_bone_global_rest(bone)
                    if not pose.is_finite():
                        push_error("Non-finite foot pose")
                        quit(1)
                        return
                    worst = maxf(worst, pose.origin.distance_to(rest.origin))
            player.play(CLIPS[0])
            player.seek(stride * phase / 16.0, true)
    print(SPECIES, " worst standing foot displacement (mm) ", worst * 1000.0)
    var low := INF
    for bone in feet:
        if contact.soles[bone].is_empty():
            push_error("No sole samples")
            quit(1)
            return
    for phase in 16:
        for direction in 2:
            player.play(CLIPS[direction], 0.0)
            player.seek(player.current_animation_length * phase / 16.0, true)
            player.play(CLIPS[1-direction], 0.36)
            for sample in 25:
                player.advance(0.015)
                contact.resolve()
                for bone in feet:
                    low = minf(low, contact.minimum(bone))
    print(SPECIES, " lowest sole during transitions (mm) ", low * 1000.0)
    if not check_head_uv(animal):
        push_error("Head texture wraps across the atlas")
        quit(1)
        return
    quit(0 if worst < 0.001 and is_finite(low) and low >= 0.0 else 1)

# The cylindrical head occupies the lower left portion of the atlas.
# A triangle straddling the rear cut must use a duplicate rim vertex.
func check_head_uv(animal: Node3D) -> bool:
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var arrays := source.mesh.surface_get_arrays(0)
    var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
    var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
    var count := 0
    var widest := 0.0
    for i in range(0, indices.size(), 3):
        var a := uv[indices[i]]
        var b := uv[indices[i+1]]
        var c := uv[indices[i+2]]
        var right := maxf(a.x, maxf(b.x, c.x))
        if right >= 0.75 or minf(a.y, minf(b.y, c.y)) <= 0.502:
            continue
        widest = maxf(widest, right - minf(a.x, minf(b.x, c.x)))
        count += 1
    print(SPECIES, " head triangles ", count, " max horizontal UV span ", widest)
    return count > 0 and widest < 0.04
