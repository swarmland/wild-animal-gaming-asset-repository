extends SceneTree

const SPECIES = "tiger"
const CLIPS = ["Stalk", "LookAround"]
const WIDTH = 3.28
const CENTER = Vector3(-0.16, 0.63, 0)
var camera: Camera3D
var player: AnimationPlayer
var elapsed := 0.0

func _initialize():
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

func show_pose(seconds: float):
    var clip: String = CLIPS[int(seconds / 4.0) % 2]
    if player.current_animation != clip:
        player.play(clip)
    player.seek(fmod(fmod(seconds, 4.0), player.get_animation(clip).length), true)
    var angle := TAU * seconds / 8.0
    camera.position = CENTER + Vector3(sin(angle), 0.16, cos(angle)) * WIDTH
    camera.look_at_from_position(camera.position, CENTER)

func _process(delta):
    if player and camera:
        show_pose(elapsed)
        elapsed += delta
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
    quit(0 if worst < 0.001 else 1)
