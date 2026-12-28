import os
from pathlib import Path
import shutil
base=Path('natural')
dest=Path('/private/tmp/fauna-webbuild')
Path('/private/tmp/fauna-web').mkdir(exist_ok=True)
dest.mkdir(exist_ok=True)
for f in [base/'project.godot',base/'field.tscn',*base.glob('*.gd'),*base.glob('*.gdshader'),*base.glob('*.png'),*base.glob("assets/*/*-lod"+os.environ.get("DETAIL","0")+".glb")]:
    target=dest/str(f.relative_to(base)).replace("-lod"+os.environ.get("DETAIL","0")+".glb","-lod0.glb")
    if f.suffix in ('.glb','.png'):
        target=target.with_suffix('.bin')
    target.parent.mkdir(exist_ok=True,parents=True)
    shutil.copy(f,target)
(dest/'export_presets.cfg').write_text("""[preset.0]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter="*.bin"
exclude_filter="*-lod1.bin,*-lod2.bin"
export_path=""
[preset.0.options]
variant/thread_support=false
html/canvas_resize_policy=1
html/focus_canvas_on_start=false
""")
p=dest/'project.godot'
p.write_text(p.read_text().replace('1152','1440').replace('=720','=900'))
p=dest/'field.gd'
s=p.read_text().replace('.glb"', '.bin"').replace('file+".png"', 'file+".bin"')
s=s.replace('doc.append_from_file(asset_path(index,lod),state)','doc.append_from_buffer(FileAccess.get_file_as_bytes(asset_path(index,lod)), "", state)')
s=s.replace('    index=available[0]\n    select()','''    index=available[0]
    select()
    capture.call_deferred()''')
s=s.replace('        sheen.next_pass=preload("res://ear_light.gd").build(hide,sun,surface.mesh)', '''        sheen.next_pass=preload("res://ear_light.gd").build(hide,sun,surface.mesh,use_skin_levels)''')
s=s.replace('        preload("res://ear_light.gd").filter_skin(hide)','        if use_skin_levels: preload("res://ear_light.gd").filter_skin(hide)')
p.write_text(s+Path(__file__).with_name('capture.gd').read_text())
light=dest/'ear_light.gd'
light.write_text(light.read_text().replace('mesh: Mesh = null) -> ShaderMaterial:', 'mesh: Mesh = null, levels := true) -> ShaderMaterial:').replace('    filter_skin(material)', '    if levels: filter_skin(material)'))
# Use the same scene setup and pose function as the three draft previews.
for species in ['elephant','tiger','wild-dog']:
    src=Path(species+'-review/assets')/species/'preview.gd'
    code=src.read_text().split('func _process(')[0]
    code=code.replace('extends SceneTree','extends Node3D').replace('func _initialize():','func _ready():')
    code=code.replace('root.add_child','add_child').replace('quit(1)','get_tree().quit(1)')
    code=code.replace('.glb"', '.bin"').replace('doc.append_from_file(path, state)','doc.append_from_buffer(FileAccess.get_file_as_bytes(path), "", state)')
    code=code.replace('res://assets/'+species+'/sole_contact.gd','res://sole_contact.gd')
    code=code.replace('res://assets/'+species+'/mantle.gd','res://mantle.gd')
    code=code.replace('res://assets/'+species+'/field_light.gd','res://field_light.gd')
    code=code.replace('res://assets/elephant/ear_light.gd','res://ear_light.gd')
    code=code.replace('res://assets/tiger/canopy.gdshader','res://canopy.gdshader')
    code=code.replace('res://assets/tiger/cornea.gdshader','res://cornea.gdshader')
    if species=="wild-dog":
        code=code.replace("res://assets/wild-dog/footfall.gd","res://footfall.gd")
        if os.environ.get("DUST"):
            code=code.replace('"--dust" in OS.get_cmdline_user_args()', 'true')
        code=code.replace("res://assets/wild-dog/leg_depth.gd","res://leg_depth.gd")
        code=code.replace("res://assets/wild-dog/cornea.gdshader","res://dog_cornea.gdshader")
        shutil.copy(src.with_name("cornea.gdshader"),dest/"dog_cornea.gdshader")
    if species=="elephant":
        code=code.replace("res://assets/elephant/sole_dust.gd","res://sole_dust.gd")
        if os.environ.get("DUST"):
            code=code.replace('"--dust" in OS.get_cmdline_user_args()', 'true')
        code=code.replace('res://assets/elephant/cornea.gdshader','res://elephant_cornea.gdshader')
        shutil.copy(src.with_name('cornea.gdshader'),dest/'elephant_cornea.gdshader')
        code=code.replace('res://assets/elephant/sole_shade.gd','res://sole_shade.gd')
        if os.environ.get('SOLE_SHADE'):
            code=code.replace('"--sole-shade" in OS.get_cmdline_user_args()', 'true')
    code=code.replace('res://assets/tiger/tiger_pad.gd','res://tiger_pad.gd')
    if species=="tiger" and os.environ.get("CAT_PADS"):
        code=code.replace('"--paw-shade" in OS.get_cmdline_user_args()', 'true')
    if species=="tiger" and os.environ.get("CAT_COAT"):
        code=code.replace('"--coat" in OS.get_cmdline_user_args()', 'true')
        code=code.replace('res://mantle.gd','res://cat_mantle.gd')
        (dest/'cat_mantle.gd').write_text(src.with_name('mantle.gd').read_text().replace('mantle.gdshader','cat_mantle.gdshader'))
        shutil.copy(src.with_name('mantle.gdshader'),dest/'cat_mantle.gdshader')
    code=code.replace('res://assets/wild-dog/paw_shade.gd','res://paw_shade.gd')
    if species=="wild-dog" and os.environ.get("DOG_PADS"):
        code=code.replace('"--paw-shade" in OS.get_cmdline_user_args()', 'true')
    if species=="wild-dog" and os.environ.get("DOG_COAT"):
        code=code.replace('"--coat" in OS.get_cmdline_user_args()', 'true')
        code=code.replace('res://mantle.gd','res://dog_mantle.gd')
        (dest/'dog_mantle.gd').write_text(src.with_name('mantle.gd').read_text().replace('mantle.gdshader','dog_mantle.gdshader'))
        shutil.copy(src.with_name('mantle.gdshader'),dest/'dog_mantle.gdshader')
    if os.environ.get("LENS"):
        code=code.replace('"--perspective" in OS.get_cmdline_user_args()', 'true')
    if os.environ.get("FIELD_LIGHT"):
        code=code.replace('"--field-light" in OS.get_cmdline_user_args()', 'true')
    for flag in ['stance','blink']:
        start=code.index('    if "--check-'+flag)
        code=code[:start]+code[code.index('        return\n',start)+15:]
    if '--check-floor' in code:
        start=code.index('    if "--check-floor"')
        capture=code.index('    show_pose(0.0)',start)
        code=code[:start]+code[capture:]
        code=code.replace('root.get_texture()', 'get_viewport().get_texture()')
        shade='sole_shade' if species=='elephant' else 'pads'
        code=code.replace('    show_pose(0.0)',f"""    if JavaScriptBridge.eval("window.checkFloor", true):
        var missed := await check_floor({shade})
        JavaScriptBridge.eval("window.failures="+str(missed),true)
    show_pose(0.0)""")
    code=code.replace('    show_pose(0.0)','''    show_pose(0.0)
    var count=int(JavaScriptBridge.eval("window.count", true))
    for frame in count:
        show_pose((frame+1)/24., 1./24.)
        await RenderingServer.frame_post_draw
        JavaScriptBridge.eval("window.snap("+str(frame)+")",true)
''')
    (dest/(species+'.gd')).write_text(code)
p=dest/'field.gd'
p.write_text(p.read_text().replace('func _ready():','''func _ready():
    var choice=JavaScriptBridge.eval("window.mode",true)
    if choice in ["elephant","tiger","wild-dog"]:
        var spin=load("res://"+choice+".gd").new()
        add_child(spin)
        set_process(false)
        return'''))
# Run the draft eye visibility assertions on the WebGL viewport.
with p.open('a') as out:
    for name,short in [('elephant','elephant'),('tiger','tiger'),('wild-dog','dog')]:
        preview=Path(name+'-review/assets')/name/'preview.gd'
        mask=preview.read_text().split('func check_blink(')[1].split('    var source:')[1]
        mask=mask.split('    quit(0 if failures')[0]
        mask=mask.replace('root.get_texture()', 'get_viewport().get_texture()').replace('CLIPS[1]', 'ANIMALS[index][4]').replace('SPECIES,','"'+name+'",')
        out.write('\nfunc blink_'+short+'(model: Node3D) -> int:\n    var source:'+mask.replace('animal.find_children','model.find_children')+'    return failures\n')

shutil.copy(Path(__file__).with_name('legacy_step.gd'),dest/'legacy_step.gd')
shutil.copy(Path(__file__).with_name('before_root.gd'),dest/'before_root.gd')

if os.environ.get('JOWL_BASE') or os.environ.get('HIDE_BASE'):
    import subprocess
    level=os.environ.get('DETAIL','0')
    original=subprocess.check_output(['git','-C','elephant-review','show',('8c3fe12' if os.environ.get('HIDE_BASE') else 'c031e7a')+':assets/elephant/elephant-lod'+level+'.glb'])
    (dest/'assets/elephant/elephant-lod9.bin').write_bytes(original)
if (os.environ.get('RIM_BASE') or os.environ.get('LOBES_BASE') or os.environ.get('PEND_BASE') or os.environ.get('SWING_BASE')):
    import subprocess
    level=os.environ.get('DETAIL','0')
    original=subprocess.check_output(['git','-C','elephant-review','show',('bcbd5d7' if os.environ.get('RIM_BASE') else '68d5553' if os.environ.get('LOBES_BASE') else 'a1def85' if os.environ.get('SWING_BASE') else '5959057')+':assets/elephant/elephant-lod'+level+'.glb'])
    (dest/'assets/elephant/elephant-lod9.bin').write_bytes(original)
preset=dest/'export_presets.cfg'
exclude='*tiger-lod0.bin,*wild-dog-lod0.bin' if (os.environ.get('JOWL_BASE') or os.environ.get('HIDE_BASE') or (os.environ.get('RIM_BASE') or os.environ.get('LOBES_BASE') or os.environ.get('PEND_BASE') or os.environ.get('SWING_BASE'))) else '*elephant-lod9.bin'
preset.write_text(preset.read_text().replace('*-lod2.bin','*-lod2.bin,'+exclude))

if os.environ.get('STRIPE_BASE'):
    import subprocess
    (dest/'assets/tiger/tiger-lod0.bin').write_bytes(subprocess.check_output(['git','-C','tiger-review','show','f7ec907:assets/tiger/tiger-lod0.glb']))

if os.environ.get('PITCH_BASE') or os.environ.get('WING_BASE') or os.environ.get('PAD_BASE') or os.environ.get('ARCH_BASE') or os.environ.get('CAT_FOCUS_BASE') or os.environ.get('TIP_BASE') or os.environ.get('BEND_BASE'):
    import subprocess
    level=os.environ.get('DETAIL','0')
    original=subprocess.check_output(['git','-C','tiger-review','show',('2656228' if os.environ.get('PITCH_BASE') else '15b4c25' if os.environ.get('WING_BASE') else '6829e61' if os.environ.get('PAD_BASE') else '5e4b4d7' if os.environ.get('ARCH_BASE') else 'ff75f93' if os.environ.get('BEND_BASE') else '4065b51' if os.environ.get('TIP_BASE') else '104df7b')+':assets/tiger/tiger-lod'+level+'.glb'])
    (dest/'assets/tiger/tiger-lod9.bin').write_bytes(original)
else:
    preset.write_text(preset.read_text().replace('*-lod2.bin','*-lod2.bin,*tiger-lod9.bin'))
if os.environ.get('WING_BASE') or os.environ.get('PAD_BASE') or os.environ.get('CAT_FOCUS_BASE') or os.environ.get('TIP_BASE') or os.environ.get('BEND_BASE'):
    preset.write_text(preset.read_text().replace('*-lod2.bin','*-lod2.bin,*wild-dog-lod0.bin,*elephant-lod0.bin'))

if os.environ.get('FLAG_BASE') or os.environ.get('THROAT_BASE') or os.environ.get('STEADY_BASE') or os.environ.get('DOG_TIP_BASE') or os.environ.get('DOG_FOCUS_BASE') or os.environ.get('CHIN_BASE'):
    import subprocess
    level=os.environ.get('DETAIL','0')
    original=subprocess.check_output(['git','-C','wild-dog-review','show',('cd36329' if os.environ.get('FLAG_BASE') else 'a8362fd' if os.environ.get('THROAT_BASE') else '1209597' if os.environ.get('STEADY_BASE') else 'bc6bd0f' if os.environ.get('DOG_TIP_BASE') else '6be0893' if os.environ.get('CHIN_BASE') else 'e37cddd')+':assets/wild-dog/wild-dog-lod'+level+'.glb'])
    (dest/'assets/wild-dog/wild-dog-lod9.bin').write_bytes(original)
else:
    preset.write_text(preset.read_text().replace('*-lod2.bin','*-lod2.bin,*wild-dog-lod9.bin'))
if os.environ.get('FLAG_BASE') or os.environ.get('THROAT_BASE') or os.environ.get('STEADY_BASE') or os.environ.get('DOG_FOCUS_BASE') or os.environ.get('CHIN_BASE'):
    preset.write_text(preset.read_text().replace('*-lod2.bin','*-lod2.bin,*tiger-lod0.bin,*elephant-lod0.bin'))
