extends SceneTree

const SPECIES = "elephant"
const CLIPS = ["Walk", "EarFan"]
const WIDTH = 7.1
const CENTER = Vector3(0.5, 1.62, 0)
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
    contact = preload("res://assets/elephant/sole_contact.gd").new(animal, SPECIES)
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
    if not check_ears(animal):
        push_error("Ear rig regression")
        quit(1)
        return
    quit(0 if worst < 0.001 and is_finite(low) and low >= 0.0 else 1)

# Check that both flexible margins are weighted and follow their own tracks.
func check_ears(animal: Node3D) -> bool:
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var data := source.mesh.surface_get_arrays(0)
    var skeleton: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    for side in ["-1", "1"]:
        var joint := skeleton.find_bone("pinna" + side)
        if joint < 0 or skeleton.get_bone_parent(joint) != skeleton.find_bone("ear" + side):
            return false
        var count := 0
        for bind in source.skin.get_bind_count():
            if source.skin.get_bind_name(bind) != "pinna" + side and source.skin.get_bind_bone(bind) != joint:
                continue
            for i in data[Mesh.ARRAY_BONES].size():
                if data[Mesh.ARRAY_BONES][i] == bind and data[Mesh.ARRAY_WEIGHTS][i] > 0.5:
                    count += 1
        if count == 0:
            return false
        for clip in CLIPS:
            player.play(clip, 0.0)
            var start := Quaternion.IDENTITY
            var travel := 0.0
            for frame in 121:
                player.seek(player.current_animation_length * frame / 120.0, true)
                var q := skeleton.get_bone_pose_rotation(joint)
                if not q.is_finite():
                    return false
                if frame == 0:
                    start = q
                if frame == 120 and start.angle_to(q) > 0.001:
                    return false
                travel = maxf(travel, start.angle_to(q))
            print(clip, " pinna", side, " weighted vertices ", count, " excursion deg ", rad_to_deg(travel))
            if travel < 0.05:
                return false
    return true
