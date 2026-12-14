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
    var animal := doc.generate_scene(state)
    root.add_child(animal)
    player = animal.find_children("*", "AnimationPlayer")[0]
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
    if player:
        show_pose(elapsed)
        elapsed += delta
    return false
