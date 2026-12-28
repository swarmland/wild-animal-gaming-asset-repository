set -e
for i in 0 1 2;do
python3 - "$i" <<'PY'
import json,sys,subprocess,pathlib
raw=subprocess.check_output(['git','-C','tiger-review','show','a3875102966213b139aa0357a2a04a210bed9c49:assets/tiger/tiger-lod'+sys.argv[1]+'.glb'])
e=20+int.from_bytes(raw[12:16],'little')
g=json.loads(raw[20:e])
b=g['bufferViews'][g['images'][0]['bufferView']]
s=e+8+b['byteOffset']
pathlib.Path('/private/tmp/base-ab.png').write_bytes(raw[s:s+b['byteLength']])
PY
/Applications/Godot-4.7.2.app/Contents/MacOS/Godot --headless --path natural --script res://sources/abdomen.gd -- /private/tmp/base-ab.png /private/tmp/tiger-belly-color.png >/private/tmp/abbake.log 2>&1 || { head /private/tmp/abbake.log;exit 1; }
if grep ERROR /private/tmp/abbake.log;then exit 1;fi
python3 headless/repack_belly.py "$i"
done

