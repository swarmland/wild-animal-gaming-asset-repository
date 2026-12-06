extends Node3D

var species: Dictionary = {}
var names: Array = []
var current_species := 0
var current_lod := 0
var animal: Node3D
var player: AnimationPlayer
var clip := ""
var orbit := -0.9
var elevation := 0.48
var camera := Camera3D.new()
var focus := Vector3.ZERO
var radius := 0.05
var status := Label.new()
var paused := false

func _ready() -> void:
    add_child(camera)
    camera.near = 0.0001
    camera.far = 10
    var environment := WorldEnvironment.new()
    environment.environment = Environment.new()
    environment.environment.background_mode = Environment.BG_COLOR
    environment.environment.background_color = Color("#343d39")
    environment.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.environment.ambient_light_color = Color("#e0e8df")
    environment.environment.ambient_light_energy = 0.85
    add_child(environment)
    for direction in [Vector3(-55, -35, 0), Vector3(-20, 115, 0)]:
        var light := DirectionalLight3D.new()
        light.rotation_degrees = direction
        light.light_energy = 1.5 if get_child_count() == 2 else 0.8
        add_child(light)
    var layer := CanvasLayer.new()
    add_child(layer)
    var panel := PanelContainer.new()
    panel.position = Vector2(18, 18)
    layer.add_child(panel)
    var box := VBoxContainer.new()
    panel.add_child(box)
    box.add_child(status)
    var controls := HBoxContainer.new()
    box.add_child(controls)
    for item in [["Species", change_species], ["Detail", change_lod], ["Play / pause", toggle_play]]:
        var button := Button.new()
        button.text = item[0]
        button.pressed.connect(item[1])
        controls.add_child(button)
    var hint := Label.new()
    hint.text = "Drag to rotate   ·   Scroll to zoom"
    box.add_child(hint)
    var folders := PackedStringArray()
    if DirAccess.dir_exists_absolute("res://assets"):
        folders = DirAccess.get_directories_at("res://assets")
    for folder in folders:
        var levels: Array[String] = []
        for lod in range(3):
            var path := "res://assets/%s/%s-lod%d.glb" % [folder, folder, lod]
            if ResourceLoader.exists(path): levels.append(path)
        if not levels.is_empty(): species[folder] = levels
    names = species.keys()
    names.sort()
    if names.is_empty():
        status.text = "Install a species package in assets/ to begin."
    else:
        display_animal()

func change_species() -> void:
    if names.is_empty(): return
    current_species = (current_species + 1) % names.size()
    current_lod = 0
    display_animal()

func change_lod() -> void:
    if names.is_empty(): return
    current_lod = (current_lod + 1) % species[names[current_species]].size()
    display_animal()

func display_animal() -> void:
    if is_instance_valid(animal): animal.free()
    animal = load(species[names[current_species]][current_lod]).instantiate()
    add_child(animal)
    var bounds := AABB()
    var first := true
    for mesh: MeshInstance3D in animal.find_children("*", "MeshInstance3D", true, false):
        var part := mesh.global_transform * mesh.get_aabb()
        bounds = part if first else bounds.merge(part)
        first = false
    focus = bounds.get_center()
    radius = maxf(bounds.get_longest_axis_size() * 1.45, 0.001)
    var players := animal.find_children("*", "AnimationPlayer", true, false)
    player = null if players.is_empty() else players[0]
    clip = ""
    if player:
        for name in player.get_animation_list():
            if name != "RESET":
                clip = name
                player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
                player.play(clip)
                if paused: player.pause()
                break
    update_camera()
    update_status()

func toggle_play() -> void:
    if not player or clip.is_empty(): return
    paused = not paused
    if paused: player.pause()
    else: player.play(clip)
    update_status()

func update_status() -> void:
    status.text = "%s   ·   %s   ·   LOD %d%s" % [str(names[current_species]).capitalize(), clip, current_lod, "   ·   Paused" if paused else ""]

func update_camera() -> void:
    camera.position = focus + radius * Vector3(cos(orbit)*cos(elevation), sin(elevation), sin(orbit)*cos(elevation))
    camera.look_at(focus)

func _unhandled_input(event: InputEvent) -> void:
    if names.is_empty(): return
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        orbit -= event.relative.x * 0.009
        elevation = clampf(elevation + event.relative.y * 0.006, -1.4, 1.4)
        update_camera()
    if event is InputEventMouseButton and event.pressed:
        match event.button_index:
            MOUSE_BUTTON_WHEEL_UP: radius *= 0.9
            MOUSE_BUTTON_WHEEL_DOWN: radius *= 1.1
            _: return
        radius = clampf(radius, camera.near * 10, camera.far * 0.4)
        update_camera()
