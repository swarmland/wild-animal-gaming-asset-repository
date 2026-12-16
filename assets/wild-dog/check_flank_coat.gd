extends SceneTree

const COAT = preload("res://assets/wild-dog/mantle.gd")

func _initialize():
    run.call_deferred()

func run():
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        if doc.append_from_file("res://assets/wild-dog/wild-dog-lod%d.glb" % lod,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var source: MeshInstance3D = animal.find_children("*","MeshInstance3D")[0]
        var mesh := source.mesh
        var hide := mesh.surface_get_material(0) as BaseMaterial3D
        COAT.attach(hide,true,mesh)
        var shell := hide.next_pass as ShaderMaterial
        var roots: ImageTexture = shell.get_shader_parameter("rest_points")
        for step in range(1,6):
            if not shell or not shell.get_shader_parameter("flank_coat") or shell.get_shader_parameter("rest_points")!=roots or shell.render_priority!=step:
                quit(1)
                return
            if shell.shader.get_shader_uniform_list().filter(func(u): return u.name=="nape_coat").size()!=1:
                quit(1)
                return
            if shell.get_shader_parameter("chin_coat") != (lod==2):
                push_error("Unexpected chin layer for detail %d" % lod)
                quit(1)
                return
            if shell.get_shader_parameter("cheek_fringe") != (lod==2):
                push_error("Unexpected cheek fringe for detail %d" % lod)
                quit(1)
                return
            if shell.get_shader_parameter("tail_coat") != (lod==2):
                push_error("Unexpected tail layer for detail %d" % lod)
                quit(1)
                return
            shell = shell.next_pass as ShaderMaterial
        var arrays := mesh.surface_get_arrays(0)
        var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
        var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
        var image := roots.get_image()
        if image==null or image.get_width()!=256 or image.get_height()!=ceili(v.size()/256.):
            quit(1)
            return
        var first := {}
        var seams := 0
        var count := 0
        var rig: Skeleton3D = animal.find_children("*","Skeleton3D")[0]
        var tail := 0
        var brush_points := {}
        var rear := 0
        var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
        var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
        for i in v.size():
            var c := image.get_pixel(i%256,i>>8)
            var p := Vector3(c.r,c.g,c.b)
            if p!=v[i]:
                push_error("Rest position mismatch at vertex %d" % i)
                quit(1)
                return
            var on_tail := false
            for k in range(i*4,i*4+4):
                if weights[k]>0. and String(rig.get_bone_name(source.skin.get_bind_bone(joints[k]))).begins_with("tail"):
                    on_tail=true
            if on_tail:
                tail+=1
                if p.x<-.595:
                    brush_points[p]=true
            if c.a!=(0. if on_tail else 1.):
                push_error("Wrong tail mask at %d" % i)
                quit(1)
                return
            if not on_tail and p.x<-.445 and p.y>.411 and p.y<.644 and abs(p.z)<.116:
                rear+=1
            if p.x<=-.56 or p.x>=.51 or p.y<=.27 or abs(p.z)<=.054:
                continue
            count+=1
            if first.has(p) and uv[i]!=first[p]:
                seams+=1
            first[p]=uv[i]
        print("LOD ",lod," roots ",v.size()," flank vertices ",count," shared across UV cuts ",seams)
        print("Rear coverage ",rear," excluded tail ",tail)
        if lod==2:
            print("Unique tail vertices in brush ",brush_points.size())
            if tail!=79 or brush_points.size()!=35:
                quit(1)
                return
        if rear<10 or tail<20 or count<250 or seams==0 or shell!=null:
            quit(1)
            return
        animal.free()
    quit()
