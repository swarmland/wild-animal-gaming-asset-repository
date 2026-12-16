extends SceneTree

const COAT = preload("res://assets/tiger/mantle.gd")

func _initialize():
    run.call_deferred()

func run():
    for lod in 3:
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
        if doc.append_from_file("res://assets/tiger/tiger-lod%d.glb" % lod,state)!=OK:
            quit(1)
            return
        var animal := doc.generate_scene(state,120.,false,false)
        root.add_child(animal)
        var source: MeshInstance3D = animal.find_children("*","MeshInstance3D")[0]
        var mesh := source.mesh
        var hide := mesh.surface_get_material(0) as BaseMaterial3D
        COAT.attach(hide,false,mesh)
        var shell := hide.next_pass as ShaderMaterial
        var roots: ImageTexture = shell.get_shader_parameter("rest_points")
        for step in range(1,6):
            if not shell or not shell.get_shader_parameter("flank_coat") or shell.get_shader_parameter("rest_points")!=roots or shell.render_priority!=step:
                quit(1)
                return
            shell.set_shader_parameter("chest_coat",false)
            if shell.get_shader_parameter("chest_coat")!=false:
                quit(1)
                return
            shell.set_shader_parameter("chest_coat",true)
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
        var throat := 0
        var shoulders := Vector2i.ZERO
        var chest_seams := 0
        var chest_uv := {}
        for i in v.size():
            var c := image.get_pixel(i%256,i>>8)
            var p := Vector3(c.r,c.g,c.b)
            if p!=v[i]:
                push_error("Rest position mismatch at vertex %d" % i)
                quit(1)
                return
            var neck := smoothstep(.38,.53,p.x)*(1.-smoothstep(.716,.83,p.x))*(1.-smoothstep(.10,.196,absf(p.z)))
            var arm := smoothstep(.215,.325,p.x)*(1.-smoothstep(.54,.65,p.x))*smoothstep(.125,.185,absf(p.z))
            var weight := maxf(arm,neck)*smoothstep(.26,.38,p.y)*(1.-smoothstep(.733,.817,p.y))
            if weight>.5:
                if neck>arm:
                    throat+=1
                elif p.z>0:
                    shoulders.x+=1
                else:
                    shoulders.y+=1
                if chest_uv.has(p) and chest_uv[p]!=uv[i]:
                    chest_seams+=1
                chest_uv[p]=uv[i]
            if p.x<=-.81 or p.x>=.69 or p.y<=.31 or abs(p.z)<=.086:
                continue
            count+=1
            if first.has(p) and uv[i]!=first[p]:
                seams+=1
            first[p]=uv[i]
        print("LOD ",lod," roots ",v.size()," flank vertices ",count," shared across UV cuts ",seams)
        print("chest LOD ",lod," neck ",throat," shoulders ",shoulders," UV duplicates ",chest_seams)
        if throat<10 or mini(shoulders.x,shoulders.y)<10:
            quit(1)
            return
        if count<250 or seams==0 or shell!=null:
            quit(1)
            return
        animal.free()
    quit()
