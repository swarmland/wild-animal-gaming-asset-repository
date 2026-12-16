extends SceneTree

const LIGHT := preload("res://assets/elephant/ear_light.gd")
func _initialize():
    sample.call_deferred()

func sample():
    var lights := preload("res://assets/elephant/field_light.gd").new()
    for species in ["elephant","tiger","elephant","wild-dog"]:
        lights.configure(species,7.1)
        var solar := .62 if species=="elephant" else 1.
        var sky := .58 if species=="elephant" else .74
        if not is_equal_approx(lights.sun.shadow_opacity,solar) or not is_equal_approx(lights.sky.shadow_opacity,sky):
            push_error("Shadow strength failed to reset for "+species)
            quit(1)
            return
    lights.free()
    var previous: Texture2D
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        var path := "res://assets/elephant/elephant-lod%d.glb" % lod
        if doc.append_from_file(path, state) != OK:
            quit(1)
            return
        var animal := doc.generate_scene(state, 120.0, false, false)
        root.add_child(animal)
        var rig: Skeleton3D = animal.find_children("*", "Skeleton3D")[0]
        var mesh: MeshInstance3D = animal.find_children("*", "MeshInstance3D")[0]
        var player: AnimationPlayer = animal.find_children("*", "AnimationPlayer")[0]
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        var sun := DirectionalLight3D.new()
        root.add_child(sun)
        var layer := LIGHT.build(mesh.mesh.surface_get_material(0),sun,mesh.mesh)
        var cells: Texture2D = layer.next_pass.get_shader_parameter("cells")
        if cells == null or cells.get_size() != Vector2(256,256) or (previous != null and cells != previous):
            push_error("Missing or unshared elephant hide texture")
            quit(1)
            return
        previous = cells
        var arrays := mesh.mesh.surface_get_arrays(0)
        var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
        var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
        var affected := 0
        for i in uv.size():
            var t := uv[i]*Vector2(1536,1024)
            var cheek := t.x>914. and t.x<1112.5 and t.y>603. and t.y<952.
            var shaft := t.x>248. and t.x<518. and t.y>670. and t.y<960.
            if cheek or shaft:
                affected += 1
                if verts[i].x<1.5 or verts[i].y<1.69 or absf(verts[i].z)>.63:
                    push_error("Fine creases extend beyond the head and upper trunk")
                    quit(1)
                    return
        print(lod," head mask vertices ",affected)
        if affected == 0:
            quit(1)
            return
        var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
        var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
        var anchors := ["near_ear","near_top","far_ear","far_top","near_blade","far_blade"]
        var ids := []
        var joints := []
        for i in mesh.skin.get_bind_count():
            var bone := rig.find_bone(mesh.skin.get_bind_name(i))
            joints.append(bone if bone>=0 else mesh.skin.get_bind_bone(i))
        var tex: Texture2D = layer.next_pass.get_shader_parameter("rest_points")
        var points := tex.get_image()
        var panel := layer.next_pass.next_pass as ShaderMaterial
        if panel==null or panel.get_shader_parameter("rest_points")!=tex or panel.get_shader_parameter("cells")!=cells or panel.render_priority>=layer.next_pass.render_priority:
            push_error("Foreleg hide must share bind points and precede contact shade")
            quit(1)
            return
        var seams := {}
        var arms := Vector2i.ZERO
        var cuts := Vector2i.ZERO
        var counts := [0,0,0,0]
        var plates := 0
        for i in verts.size():
            var sample_color := points.get_pixel(i%256,i>>8)
            var rest := Vector3(sample_color.r,sample_color.g,sample_color.b)
            if rest!=verts[i]:
                push_error("Foot rest texture mismatch")
                quit(1)
                return
            var axis := rest.x-.978-.065*(rest.y-1.22)
            if rest.y>.69 and rest.y<1.8 and absf(rest.z)>.47 and axis>-.43 and axis<.395:
                var joint := str(rig.get_bone_name(joints[bones[4*i]]))
                if not (joint.begins_with("fore") or joint=="body"):
                    push_error("Foreleg hide reaches "+joint)
                    quit(1)
                    return
                var side := 0 if rest.z>0. else 1
                arms[side]+=1
                if seams.has(rest) and absf(uv[i].x-seams[rest].x)>.25:
                    cuts[side]+=1
                seams[rest]=uv[i]
            if rest.y>=.79 or absf(rest.x)>=1.61 or absf(rest.z)<=.09:
                continue
            var leg := str(rig.get_bone_name(joints[bones[4*i]]))
            if not (leg.begins_with("fore") or leg.begins_with("hind")):
                push_error("Unexpected lower leg shading on "+leg)
                quit(1)
                return
            counts[(2 if rest.x<0. else 0)+(1 if rest.z<0. else 0)]+=1
            var pixel := uv[i]*Vector2(1536,1024)
            if pixel.x>1070. and pixel.x<1270. and pixel.y<95.:
                plates+=1
                if rest.y>.15 or not leg.ends_with("foot"):
                    quit(1)
                    return
        print("Foreleg hide ",lod," vertices ",arms," shared seam points ",cuts)
        if mini(cuts.x,cuts.y)<2:
            quit(1)
            return
        print("Foot mask ",lod," vertices ",counts," including nail vertices ",plates)
        if counts.min()<30 or plates<14:
            quit(1)
            return
        rig.force_update_all_bone_transforms()
        LIGHT.follow(layer,rig)
        for key in anchors:
            var ref: Vector3 = layer.next_pass.get_shader_parameter(key)
            var idx := -1
            var distance := INF
            for i in verts.size():
                var p := uv[i]*Vector2(1536,1024)
                if p.y<127 or p.y>490 or not ((p.x>=1007 and p.x<=1198) or (p.x>=1355 and p.x<=1535)):
                    continue
                var d := verts[i].distance_to(ref)
                if d<distance:
                    distance=d
                    idx=i
            if idx<0:
                quit(1)
                return
            ids.append(idx)
        # Compare the shaft approximations to actual skinned sections.
        var sections := ["upper","middle","lower"]
        var pairs := []
        for section in sections:
            var middle: Vector3 = layer.next_pass.get_shader_parameter(section)
            var radius: float = [.169,.141,.124][pairs.size()]
            var pair := []
            for side in [-1.,1.]:
                var target := middle+Vector3(0.,0.,radius*side)
                # Bracket the desired height because coarse rings may be
                # several centimeters away along the shaft.
                var nearest := []
                for direction in [-1.,1.]:
                    var best := INF
                    var closest := -1
                    for i in verts.size():
                        if (verts[i].y-target.y)*direction<0.:
                            continue
                        var d := verts[i].distance_squared_to(target)
                        if d < best:
                            best=d
                            closest=i
                    nearest.append(closest)
                var lo: int = nearest[0]
                var hi: int = nearest[1]
                var t := clampf((target.y-verts[lo].y)/maxf(.00001,verts[hi].y-verts[lo].y),0.,1.)
                pair.append(Vector2(lo,1.-t))
                pair.append(Vector2(hi,t))
            pairs.append(pair)
        for clip in ["Walk","EarFan"]:
            var shaft_peak := 0.
            var relative := 0.
            var initial := Vector3.ZERO
            player.play(clip,0.)
            var blade_peak := 0.
            var peak := 0.
            var drift := 0.
            var blended := 0.
            var count := roundi(player.current_animation_length*120.)
            for frame in count:
                player.seek(frame/120.,true)
                rig.force_update_all_bone_transforms()
                LIGHT.follow(layer,rig)
                for section in sections.size():
                    var center: Vector3 = layer.next_pass.get_shader_parameter(sections[section])
                    var actual := Vector3.ZERO
                    for sample in pairs[section]:
                        var idx := int(sample.x)
                        for j in 4:
                            var bind := bones[4*idx+j]
                            var xf := rig.global_transform*rig.get_bone_global_pose(joints[bind])*mesh.skin.get_bind_pose(bind)
                            actual += .5*sample.y*(xf*verts[idx])*weights[4*idx+j]
                    shaft_peak=maxf(shaft_peak,center.distance_to(actual))
                    if section==2:
                        var local := LIGHT.skin_pose(rig,"head").affine_inverse()*center
                        if frame==0:
                            initial=local
                        relative=maxf(relative,local.distance_to(initial))
                for k in anchors.size():
                    var center: Vector3 = layer.next_pass.get_shader_parameter(anchors[k])
                    var idx: int = ids[k]
                    var point := Vector3.ZERO
                    for j in 4:
                        var bind := bones[4*idx+j]
                        var xf := rig.global_transform*rig.get_bone_global_pose(joints[bind])*mesh.skin.get_bind_pose(bind)
                        point += (xf*verts[idx])*weights[4*idx+j]
                    if k>=4:
                        if not center.is_finite() or not point.is_finite() or signf(center.z)!=signf(verts[idx].z):
                            quit(1)
                            return
                        blade_peak=maxf(blade_peak,center.distance_to(point))
                        continue
                    peak=maxf(peak,center.distance_to(point))
                    var bone := rig.find_bone("ear-1" if k<2 else "ear1")
                    var local := rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
                    drift=maxf(drift,point.distance_to(local*verts[idx]))
                    var head := LIGHT.skin_pose(rig,"head")
                    var approx := (local*verts[idx]).lerp(head*verts[idx],.24 if k%2 else .28)
                    blended=maxf(blended,point.distance_to(approx))
                    if not point.is_finite() or not center.is_finite() or signf(center.z)!=signf(verts[idx].z):
                        quit(1)
                        return
            print(lod," ",clip," ",count," poses, max gap mm ",peak*1000," rigid drift mm ",drift*1000," blended mm ",blended*1000)
            print("Shaft peak mm ",shaft_peak*1000," travel in head space mm ",relative*1000)
            if not is_finite(shaft_peak) or relative<.01 or shaft_peak>.005:
                quit(1)
                return
            print("Blade gap mm ",blade_peak*1000)
            if blade_peak>.10 or peak>.11 or blended>.025 or blended>=drift:
                quit(1)
                return
        animal.free()
        sun.free()
    quit()
