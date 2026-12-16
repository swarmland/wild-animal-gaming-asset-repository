extends SceneTree

func _initialize():
    run.call_deferred()

func run():
    for level in 3:
        var doc = GLTFDocument.new()
        var state = GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        if doc.append_from_file("res://assets/elephant/elephant-lod%d.glb" % level, state) != OK:
            quit(1)
            return
        var animal = doc.generate_scene(state, 120., false, false)
        root.add_child(animal)
        var player = animal.find_children("*","AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var contact = preload("res://assets/elephant/sole_contact.gd").new(animal,"elephant")
        var clips = ["EarFan","Walk"]
        for name in clips:
            player.get_animation(name).loop_mode = Animation.LOOP_LINEAR
        for fps in [24,60]:
            var dt = 1./fps
            var peak_speed = 0.
            var peak_slide = 0.
            var peak_jump = 0.
            var peak_head = 0.
            var first_frame = 0.
            var hip_change = 0.
            var floor_min = INF
            var switches = 0
            var unsupported = 0
            var longest = 0
            var peak_knee = 0.
            for direction in 2:
                for phase in 8:
                    for fraction in [.1,.3,.6,.85]:
                        contact.tracks.clear()
                        player.stop()
                        player.play(clips[1-direction],0.)
                        player.seek(phase*player.current_animation_length/8.,true)
                        var head = contact.rig.find_bone("head")
                        contact.begin(player,clips[direction],direction==0)
                        var speed = 0.
                        for k in maxi(1,roundi(contact.duration*fraction*fps)):
                            player.advance(dt)
                            speed = contact.advance_step(dt)/dt
                        var old = contact.joint(head)
                        var last = {}
                        var heights = {}
                        var knees = {}
                        var flight = 0
                        var slide = {}
                        for foot in contact.soles:
                            last[foot] = Vector2(contact.joint(foot).origin.x,contact.minimum(foot))
                            slide[foot] = 0.
                            knees[foot] = contact.joint(contact.rig.get_bone_parent(foot)).origin
                            heights[foot] = contact.joint(contact.rig.get_bone_parent(contact.rig.get_bone_parent(foot))).origin.y
                        contact.begin(player,clips[1-direction],direction==1)
                        peak_head = maxf(peak_head,old.basis.get_rotation_quaternion().angle_to(contact.joint(head).basis.get_rotation_quaternion()))
                        for foot in contact.soles:
                            peak_jump = maxf(peak_jump,absf(contact.joint(foot).origin.x-last[foot].x))
                        var travel = 0.
                        var frame = 0
                        while not contact.tracks.is_empty():
                            player.advance(dt)
                            var step = contact.advance_step(dt)
                            if frame==0:
                                first_frame = maxf(first_frame,old.basis.get_rotation_quaternion().angle_to(contact.joint(head).basis.get_rotation_quaternion()))
                                peak_speed = maxf(peak_speed,absf(speed-step/dt)/contact.gait_speed)
                            travel += step
                            frame += 1
                            var support = false
                            for foot in contact.soles:
                                var knee = contact.joint(contact.rig.get_bone_parent(foot)).origin
                                peak_knee = maxf(peak_knee,knee.distance_to(knees[foot]))
                                knees[foot] = knee
                                var y = contact.joint(contact.rig.get_bone_parent(contact.rig.get_bone_parent(foot))).origin.y
                                hip_change = maxf(hip_change,absf(y-heights[foot]))
                                heights[foot] = y
                                var x = contact.joint(foot).origin.x + travel
                                var h = contact.minimum(foot)
                                support = support or h < .003
                                floor_min = minf(floor_min,h)
                                if h < .003 and last[foot].y < .003:
                                    slide[foot] += absf(x-last[foot].x)
                                    peak_slide = maxf(peak_slide,slide[foot])
                                last[foot] = Vector2(x,h)
                            flight = 0 if support else flight+1
                            longest = maxi(longest,flight)
                            if not support: unsupported += 1
                        switches += 1
            print(level," ",fps," fps ",switches," reversals, speed delta % ",100*peak_speed," slide mm ",1000*peak_slide," instant ankle shift mm ",1000*peak_jump," head degrees ",rad_to_deg(peak_head)," minimum mm ",1000*floor_min," first head degrees ",rad_to_deg(first_frame)," hip change mm ",1000*hip_change," unsupported ",unsupported," longest s ",float(longest)/fps," knee mm ",peak_knee*1000.)
            if switches != 64 or peak_speed > .12 or peak_slide > .010 or peak_jump > .00001 or peak_head > .002 or first_frame > .08 or floor_min < -.00001 or hip_change*fps > (1.95 if contact.period < 1. else 1.5) or peak_knee*fps > 3.4 or float(longest)/fps > .13 or (contact.period >= 1. and unsupported > 0):
                push_error("Interrupted transition outside measured tolerances")
                quit(1)
                return
        animal.free()
    quit()
