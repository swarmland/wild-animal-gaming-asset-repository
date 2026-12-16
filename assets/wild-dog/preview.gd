extends SceneTree

const SPECIES = "wild-dog"
const CLIPS = ["Trot", "Listen"]
const WIDTH = 2.4
const CENTER = Vector3(0, 0.51, 0)
var camera: Camera3D
var player: AnimationPlayer
var contact
var depth_layer: ShaderMaterial
var dust
var pads
var checking := false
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
    var animal := doc.generate_scene(state, 120.0, false, false)
    root.add_child(animal)
    # Runtime imports need explicit vertex color modulation for the baked shading.
    var hide: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var material := hide.mesh.surface_get_material(0) as BaseMaterial3D
    if not material or not (hide.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR):
        push_error("Missing vertex colors or surface material")
        quit(1)
        return
    material.vertex_color_use_as_albedo = true
    material.vertex_color_is_srgb = false
    player = animal.find_children("*", "AnimationPlayer")[0]
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    contact = preload("res://assets/wild-dog/sole_contact.gd").new(animal, SPECIES)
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
    world.ambient_light_energy = 0.55
    # Preserve detail on the sunlit side as the camera circles the model.
    world.tonemap_mode = Environment.TONE_MAPPER_REINHARDT
    world.tonemap_exposure = 1.0
    world.tonemap_white = 1.42
    world.adjustment_enabled = true
    world.adjustment_contrast = 0.956
    world.adjustment_saturation = 1.035
    camera.environment = world
    if "--coat" in OS.get_cmdline_user_args():
        preload("res://assets/wild-dog/mantle.gd").filter_skin(material)
    if "--field-light" in OS.get_cmdline_user_args():
        var daylight := preload("res://assets/wild-dog/field_light.gd").new()
        daylight.configure(SPECIES, WIDTH)
        if "--perspective" in OS.get_cmdline_user_args():
            for lamp in [daylight.sun, daylight.sky]:
                lamp.directional_shadow_max_distance = WIDTH * 3.5
        world.ambient_light_energy = .34
        world.ambient_light_color = Color("e2eaff")
        root.add_child(daylight)
        var plains := GradientTexture2D.new()
        plains.gradient = Gradient.new()
        plains.gradient.colors = PackedColorArray([Color("a5c8e2"), Color("f4c389"), Color("715237"), Color("aa784b")])
        plains.gradient.offsets = PackedFloat32Array([0., .38, .45, 1.])
        plains.fill_to = Vector2.DOWN
        var sheen := ShaderMaterial.new()
        sheen.shader = preload("res://assets/wild-dog/cornea.gdshader")
        sheen.set_shader_parameter("atlas_size", Vector2(2048, 2048))
        sheen.set_shader_parameter("iris", Vector2(110, 73))
        sheen.set_shader_parameter("radius", 53.)
        sheen.set_shader_parameter("habitat", plains)
        sheen.set_shader_parameter("plains_sun", daylight.sun.global_basis.z)
        depth_layer = preload("res://assets/wild-dog/leg_depth.gd").build(daylight.sun, material.albedo_texture)
        sheen.next_pass = depth_layer
        material.next_pass = sheen
    else:
        var bounce := DirectionalLight3D.new()
        bounce.rotation_degrees = Vector3(65, 38, 0)
        bounce.light_energy = 0.095
        bounce.light_color = Color("ffd2af")
        bounce.light_specular = 0.0
        root.add_child(bounce)
        for angle in [35, -130]:
            var light := DirectionalLight3D.new()
            light.rotation_degrees = Vector3(-37, angle, 0)
            light.light_energy = 1.36 if angle == 35 else 0.64
            root.add_child(light)
    if "--coat" in OS.get_cmdline_user_args():
        preload("res://assets/wild-dog/mantle.gd").attach(material, true, hide.mesh)
    if "--check-blink" in OS.get_cmdline_user_args():
        checking = true
        await check_blink(animal)
        return
    if "--paw-shade" in OS.get_cmdline_user_args():
        var floor_layer := CanvasLayer.new()
        floor_layer.layer = -1
        root.add_child(floor_layer)
        # Composite the floor before drawing the animal, so a distant
        # foot's contact shadow cannot paint over a nearer leg.
        world.background_mode = Environment.BG_CANVAS
        world.background_canvas_max_layer = 0
        var stage := WorldEnvironment.new()
        stage.environment = world
        root.add_child(stage)
        var backdrop := ColorRect.new()
        backdrop.color = world.background_color
        backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
        floor_layer.add_child(backdrop)
        backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
        pads = preload("res://assets/wild-dog/paw_shade.gd").new()
        floor_layer.add_child(pads)
        if not pads.bind(hide,contact.rig):
            push_error("Missing paw pad centers")
            quit(1)
            return
    if "--dust" in OS.get_cmdline_user_args():
        dust = preload("res://assets/wild-dog/footfall.gd").new()
        root.add_child(dust)
    if "--check-floor" in OS.get_cmdline_user_args():
        checking = true
        if not pads or DisplayServer.get_name()=="headless":
            push_error("Enable contact shading and a rendering display for --check-floor")
            quit(1)
            return
        var failures := await check_floor(pads)
        quit(1 if failures else 0)
        return
    show_pose(0.0)

func check_floor(shade: Node2D) -> int:
    var bg := shade.get_parent().get_child(0) as ColorRect
    # Cover the shadow pass without rebuilding the polygon buffers.
    var cover := ColorRect.new()
    shade.get_parent().add_child(cover)
    cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    cover.color = bg.color
    cover.hide()
    var failures := 0
    for frame in 192:
        show_pose((frame+1)/24.,1./24.)
        if frame%12!=8:
            continue
        cover.hide()
        await RenderingServer.frame_post_draw
        var shaded := root.get_texture().get_image()
        cover.show()
        await RenderingServer.frame_post_draw
        var plain := root.get_texture().get_image()
        cover.color = Color.GREEN
        await RenderingServer.frame_post_draw
        var key := root.get_texture().get_image()
        cover.color = bg.color
        cover.hide()
        var solid := 0
        var painted := 0
        var floor_hits := 0
        for y in range(0,plain.get_height(),4):
            for x in range(0,plain.get_width(),4):
                var a := plain.get_pixel(x,y)
                var b := shaded.get_pixel(x,y)
                if a==key.get_pixel(x,y):
                    solid+=1
                    if absf(a.g-b.g)>.012:
                        painted+=1
                elif a.g-b.g>.025:
                    floor_hits+=1
        print("Floor ",frame," opaque ",solid," changed ",painted," ground ",floor_hits)
        if solid<100 or painted>0 or floor_hits<10:
            failures+=1
    cover.queue_free()
    print("Floor failures ",failures)
    return failures

func show_pose(seconds: float, delta := 0.0):
    var clip: String = CLIPS[int(seconds / 4.0) % 2]
    if player.current_animation != clip:
        if player.current_animation.is_empty():
            player.play(clip, 0.0)
        else:
            contact.begin(player, clip, clip == CLIPS[1])
    player.advance(delta)
    var travel := delta*1.625 if clip==CLIPS[0] else 0.
    if not contact.tracks.is_empty():
        travel = contact.advance_step(delta)
    else:
        contact.resolve()
    var angle := TAU * seconds / 8.0
    var view := Vector3(sin(angle), 0.16, cos(angle)).normalized()
    var distance_to_subject := WIDTH
    if "--perspective" in OS.get_cmdline_user_args():
        camera.projection = Camera3D.PROJECTION_PERSPECTIVE
        distance_to_subject = WIDTH * 2.55
        camera.fov = rad_to_deg(2.0 * atan(0.5 / 2.55))
    camera.position = CENTER + view * distance_to_subject
    camera.look_at_from_position(camera.position, CENTER)
    if depth_layer:
        preload("res://assets/wild-dog/leg_depth.gd").follow(depth_layer,contact.rig)
    if dust: dust.advance(contact,delta,travel)
    if pads: pads.project(contact.rig,camera)

func _process(delta):
    if player and camera and not checking:
        elapsed += delta
        show_pose(elapsed, delta)
    return false

# Compare against the rig rest pose. Removing constant glTF tracks can
# leave a foot in its previous stride pose after switching to the idle clip.
# Compare the same sole vertices through stance in a traveling frame.
func check_planted_feet(rig: Skeleton3D) -> bool:
    var phases := {"fore-1foot": 0.0, "fore1foot": 0.5, "hind-1foot": 0.5, "hind1foot": 0.0}
    var slide := 0.0
    var low := INF
    var high := -INF
    player.play(CLIPS[0], 0.0)
    for foot in phases:
        var bone := rig.find_bone(foot)
        var points: PackedVector3Array = contact.soles[bone]
        var sampled := false
        var initial := PackedVector3Array()
        for step in 177:
            var phase := step / 400.0
            player.seek(player.current_animation_length * fposmod(phase - phases[foot], 1.0), true)
            rig.force_update_all_bone_transforms()
            var current := (rig.global_transform * rig.get_bone_global_pose(bone)) * points
            if step == 0:
                initial = current
            var bottom := INF
            for k in current.size():
                bottom = minf(bottom, current[k].y)
                if initial[k].y < 0.005:
                    sampled = true
                    slide = maxf(slide, absf(current[k].x + 1.30 * phase - initial[k].x))
            low = minf(low, bottom)
            high = maxf(high, bottom)
        if not sampled:
            return false
    print("Trot sole slide, min and max clearance (mm) ", Vector3(slide, low, high) * 1000.0)
    return low >= 0.0 and high < 0.002 and slide < 0.00025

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
    if not check_planted_feet(skeleton):
        push_error("Trot sole contact regression")
        quit(1)
        return
    if not check_follow_through(animal):
        push_error("Head or hair animation regression")
        quit(1)
        return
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

# Verify the imported animation curves as played by Godot, including both
# sides of the loop. LOD2 retains head movement and the eyelid track.
func check_follow_through(animal: Node3D) -> bool:
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    var joint := rig.find_bone("head")
    var detail := clampi(int(OS.get_environment("FAUNA_LOD")), 0, 2)
    var count := source.get_blend_shape_count()
    if joint < 0 or count != (7 if detail == 2 else 11):
        return false
    if source.find_blend_shape_by_name("LoadDiagonal1") != count-2 or source.find_blend_shape_by_name("LoadDiagonal2") != count-1:
        return false
    for clip in CLIPS:
        player.play(clip, 0.0)
        var start := Quaternion.IDENTITY
        var sniff := source.find_blend_shape_by_name("Sniff")
        var ribs := source.find_blend_shape_by_name("Inhale")
        var expansion := PackedFloat32Array()
        if sniff < 0 or ribs < 0:
            return false
        var breaths := 0
        var previous := 0.0
        var threshold := 0.5 if clip == CLIPS[1] else 0.24
        var initial := PackedFloat32Array()
        var peak := 0.0
        var ears := [rig.find_bone("ear1"), rig.find_bone("ear-1")]
        if ears.has(-1):
            return false
        var rest: Array[Quaternion] = []
        var onset := [-1.0, -1.0]
        var flick_start: Array[Quaternion] = []
        var flick := [0.0, 0.0]
        var gaze := Vector2.ZERO
        var negative := source.find_blend_shape_by_name("GazeNegativeZ")
        var positive := source.find_blend_shape_by_name("GazePositiveZ")
        if negative < 0 or positive < 0:
            return false
        var response := 0.0
        for sample in 241:
            player.seek(player.current_animation_length * sample / 240.0, true)
            var rotation := rig.get_bone_pose_rotation(joint)
            if not rotation.is_finite():
                return false
            if sample == 0:
                start = rotation
            elif sample == 240 and not start.is_equal_approx(rotation):
                return false
            peak = maxf(peak, rotation.angle_to(start))
            for side in 2:
                var ear := rig.get_bone_pose_rotation(ears[side])
                if not ear.is_finite():
                    return false
                if sample == 0:
                    rest.append(ear)
                elif sample == 240 and not ear.is_equal_approx(rest[side]):
                    return false
                if onset[side] < 0.0 and ear.angle_to(rest[side]) > deg_to_rad(2.0):
                    onset[side] = player.current_animation_length * sample / 240.0
                if sample == 159:
                    flick_start.append(ear)
                if sample >= 159 and sample <= 183:
                    flick[side] = maxf(flick[side], rad_to_deg(ear.angle_to(flick_start[side])))
            var eyes := Vector2(source.get_blend_shape_value(negative), source.get_blend_shape_value(positive))
            if eyes.x * eyes.y > 0.00001:
                return false
            gaze = gaze.max(eyes)
            var intake := source.get_blend_shape_value(sniff)
            if previous < threshold and intake >= threshold:
                breaths += 1
            previous = intake
            expansion.append(source.get_blend_shape_value(ribs))
            for i in count:
                var weight := source.get_blend_shape_value(i)
                if not is_finite(weight) or weight < -0.00001 or weight > 1.00001:
                    return false
                if sample == 0:
                    initial.append(weight)
                elif sample == 240 and absf(weight - initial[i]) > 0.00001:
                    return false
                if detail < 2 and i > 0 and i <= 4:
                    response = maxf(response, absf(weight - initial[i]))
        print(clip, " nasal pulses ", breaths, " chest peaks ", expansion[81 if clip == CLIPS[1] else 72], " ", expansion[172 if clip == CLIPS[1] else 192])
        if clip == CLIPS[1]:
            if expansion[81] < 0.95 or expansion[172] < 0.71 or expansion[144] > 0.12:
                return false
        elif expansion[72] < 0.34 or expansion[192] < 0.34 or expansion[132] > 0.07:
            return false
        if breaths != (3 if clip == CLIPS[1] else 2):
            return false
        if onset.has(-1.0):
            return false
        if clip == CLIPS[1]:
            print("Listen ear onset seconds ", onset, " flick degrees ", flick)
            if onset[1] - onset[0] < 0.05 or flick[0] > 1.0 or flick[1] < 12.0:
                return false
        print(clip, " gaze peaks ", gaze)
        if (clip == CLIPS[1] and minf(gaze.x, gaze.y) < 0.99) or (clip == CLIPS[0] and gaze.length() > 0.00001):
            return false
        print(clip, " peak head degrees ", rad_to_deg(peak), " hair weight change ", response)
        if peak < deg_to_rad(12.0 if clip == CLIPS[1] else 1.0):
            return false
        if detail < 2 and response < 0.01:
            return false
    return true

# Render a mask of the central iris region using the actual skinned mesh.
# A visible iris before and after closure prevents an empty render passing.
func check_blink(animal: Node3D) -> void:
    if DisplayServer.get_name() == "headless":
        push_error("Use a rendering display for --check-blink")
        quit(1)
        return
    var source: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
    var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
    var head := rig.find_bone("head")
    var mask := ShaderMaterial.new()
    mask.shader = Shader.new()
    mask.shader.code = """shader_type spatial;
render_mode unshaded;
void fragment() {
    float radius = length(UV * 2048.0 - vec2(110.0, 73.0));
    ALBEDO = radius < 45.0 ? vec3(1., 0., 1.) : vec3(0.);
}"""
    source.material_override = mask
    camera.size = 0.148
    player.play(CLIPS[1])
    var failures := 0
    for side in [-1.0, 1.0]:
        var eye := Vector3(0.756, 0.837, 0.0778 * side)
        for angle in [0.0, 0.65, 1.18]:
            var counts := []
            for phase in [-0.15, 0.0, 0.26]:
                player.seek(2.58 + phase, true)
                var transform := rig.global_transform * rig.get_bone_global_pose(head)
                var center := transform * rig.get_bone_global_rest(head).affine_inverse() * rig.to_local(eye)
                camera.look_at_from_position(center + Vector3(cos(angle), 0.02, sin(angle)*side), center)
                await RenderingServer.frame_post_draw
                var frame := root.get_texture().get_image()
                # Count at native resolution so a thin exposed sliver cannot
                # disappear between downsampled pixels.
                var width := frame.get_width()
                var height := frame.get_height()
                var hits := 0
                for x in range(int(width*.22), int(width*.78)):
                    for y in range(int(height*.17), int(height*.83)):
                        var pixel := frame.get_pixel(x, y)
                        if pixel.r > 0.8 and pixel.b > 0.8 and pixel.g < 0.2:
                            if phase == 0.0 and hits < 3:
                                print("Exposed iris pixel ",x,",",y)
                            hits += 1
                counts.append(hits)
            print(SPECIES, " side ", side, " angle ", angle, " iris samples ", counts)
            if counts[0] < 20 or counts[1] != 0 or counts[2] < 20:
                failures += 1
    print("Blink failures ", failures)
    quit(0 if failures == 0 else 1)
