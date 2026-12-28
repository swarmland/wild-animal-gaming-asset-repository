# Recording Wildlife Naturalist without desktop windows

Run from the animals workspace on this Mac. Use the Godot 4.7.2 binary with --headless for every native command, including exports and app tests. Its native headless display uses a dummy renderer. Capture pixels with the local Web export and a separate headless Chrome process. Playwright serves the local files through request interception. The large game package streams from a temporary loopback server on 127.0.0.1 with a per-run access token.

```sh
python3 headless/prepare.py
/Applications/Godot-4.7.2.app/Contents/MacOS/Godot --headless --path /private/tmp/fauna-webbuild --export-release Web /private/tmp/fauna-web/index.html
node headless/render.cjs show 720
ffmpeg -framerate 24 -i /private/tmp/cap-show/%04d.jpg -frames:v 720 -an -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart /private/tmp/show.mp4
```

The show uses all three highest-detail meshes from natural/assets. For one full turntable use elephant, tiger or wild-dog as the mode with 192 frames at 24 fps. The eye mode follows the elephant eye over 96 frames at 30 fps. Frame files live under /private/tmp/cap-MODE. Always limit the encoder to the number of frames requested. The capture script advances animation by the stated time step, independent of browser playback speed. Use separate native headless checks for pose sampling across all LODs. Web capture timings do not measure native GPU performance.

For close-up checks set DETAIL to 0, 1 or 2 before running prepare.py. Each diagnostic Web export places the selected GLBs in the LOD0 slots to keep the browser package small. Run the Web export again and use `node headless/render.cjs faces 8` for four angles per carnivore and both eye masks. Use the default DETAIL=0 again before recording the normal films.
Use scan or listen with 96 frames at 30 fps for a complete fixed-camera head turn at the exported detail level.

### Surface shading and contact tests

After rebuilding the geometry, prepare the vertex colors from this workspace root. The first pass samples six phases from each clip. The second casts twelve cosine-weighted rays per vertex per phase. The last writes an opaque normalized COLOR_0 stream into each GLB. Keep the geometry unchanged between these steps.

```sh
/Applications/Godot-4.7.2.app/Contents/MacOS/Godot --headless --path natural --script "$PWD/headless/light/poses.gd"
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup -t 2 --python-exit-code 1 --python headless/light/bake.py
python3 headless/light/apply.py
```

Use `node headless/render.cjs light 12` after each detail export to capture four lighting angles per animal, check planted-foot shadow coverage and run all three species' eye masks. Color modulation is enabled explicitly in the preview scripts because runtime GLTFDocument imports in this setup loaded the vertex channel without applying it.

Use `node headless/render.cjs coat 8` after each detail export for the tiger hip. Frames 0 through 3 show the stride, and 4 through 7 show LookAround from both sides and the rear. Save a copy of the baseline frames before changing the mesh. The next capture overwrites them.

Use `node headless/render.cjs muzzle 6` to inspect the wild dog during Listen. The first four views use the same pose. The last two follow the skull during the head turn so that the highlights on the nose can be compared.
Use `node headless/render.cjs bridge 6` to inspect the elephant forehead and upper trunk at six phases of EarFan from the front and both sides.

### Stride contact

From the workspace root run the native Godot binary with `--headless --path natural --script "$PWD/headless/pads.gd"` and then `python3 headless/pads.py`. The script samples 400 phases per stride. For each foot it prints the low vertex count, minimum height, maximum planted height, peak lift and maximum longitudinal slip in millimetres. The final measurement uses sole samples within 5 mm of the floor in the bind pose, with travel added back. Compare with the independent rigid sole check in each preview.

Capture a fixed-ground side view with `node headless/render.cjs walkfeet 192` or `node headless/render.cjs trotfeet 96`. Encoding these frames at 30 fps gives quarter-speed playback. Use `pads 8` for tiger toe close-ups.

### Tiger shoulder motion

Capture `scapula 8` for four phases from each side, or `stalkfeet 216` for a full stride at 120 samples per second. Encode at 30 fps for quarter speed. To test the torso, run the native headless project with `--script "$PWD/headless/scapula.gd"` followed by background Blender with `--python-exit-code 1 --python headless/scapula.py`. The test applies the two shoulder offsets before the bone transforms. It checks the torso and connected legs. It excludes the other components.

### Elephant ear surfaces

Run the native Godot binary with `--headless --path natural --script "$PWD/headless/ears.gd"` and background Blender with `--python-exit-code 1 --python headless/ears.py`. It checks both ear meshes independently for intersections between nonadjacent triangles and for continued overlap with the skull. At 120 Hz, the test also checks each ear against the torso at 192 walk and 384 ear fan poses. Capture `pinna 8` for front, rear and oblique inspection or `fan 96` for the full clip at 30 fps.

### Direct video recording

To avoid accumulating temporary JPEGs, append `--video` to a recording command, for example `node headless/render.cjs show 720 --video`. It streams the frames to FFmpeg, checks sequence order and verifies the frame count with ffprobe before reporting success. Output is /private/tmp/film-MODE.mp4. The showcase and turntables use 24 fps. The other video modes use 30 fps. Use the regular mode for individual diagnostic images.

For the playable app's 0.36-second transition, append `-- blends` to both ear test commands. This selects eight evenly spaced starting phases in each direction, samples 45 poses at 120 Hz per switch and checks both ears at all three detail levels. The 4,320 samples include the first frame after the transition. The portable draft checker covers individual loops only.

Use `dogcoat 8` to examine the wild dog's outer thighs. The first four frames sample Trot at phases 0.09, 0.32, 0.52 and 0.82. The last four orbit Listen at phase 0.30. Run the same sequence at DETAIL=2, 1 and 0 to finish with the showcase assets loaded.

Use `tail 150 --video` to record Stalk followed by LookAround in real time. Use `tail 16` for eight views per clip. Run scapula.gd as above to sample poses, then `python3 headless/tail.py` to measure changes in centerline segment lengths. Use background Blender with `--python-exit-code 1 --python headless/tail_contact.py` to verify that each tail remains attached and avoids self-intersections. The scripts assume the tiger generator's ordering of the tail rings and the current joint layout.

Capture `trunk 16` for eight tip angles per behavior. After ears.gd, run `python3 headless/shaft.py` to measure centerline stretch and background Blender with `--python-exit-code 1 --python headless/trunk.py` to check the joined head, shaft and tusk clearance. For switches, run ears.gd and trunk.py with `-- blends`. The checker limits the tusk test to faces that reach below 1.72 m in the rest mesh, excluding the intended socket overlap.

Use `dogears 12` for four Trot and eight Listen angles. Run dogears.gd with the native headless project followed by dogears.py in background Blender. For the transition samples append `-- blends` to both commands. The checks use bone transforms for the ear shells and head. They exclude the eye and whisker morphs. Neck clearance applies only to triangles wholly above 0.93 m in the rest mesh.

Use `tigears 12` for four Stalk and eight LookAround angles. Run tigears.gd with the native headless project and then tigears.py in background Blender. Repeat with `-- blends` appended to both for the eight starting phases in each direction. The test checks skull contact, each ear against itself and the opposite ear, and neck clearance only for triangles wholly above 1.21 m in the rest mesh. It uses the skinned positions without facial or shoulder morphs.

Capture `nape 12` for four Stalk and eight LookAround views of the neck, crown and head turn. Frame 1 shows the crown from overhead. Frames 5 and 10 show the head-to-neck join in rotation.

The light test checks eight camera angles per behavior and detail level. A planted foot must land within two pixels per axis of a mask sample with alpha above 0.5 and contact weight above 0.4. The test also checks the upper silhouette for an opaque sample with low contact weight and compares each shadow morph weight to the visible mesh. This tests the shadow buffer before filtering. Inspect the final footage for residual blur or sliding.

Run `node headless/render.cjs focus 24` after each detail export. Each group of eight frames samples the camera move into the second behavior, starting at 6 seconds and advancing by 0.54 seconds. For two complete showcase films, `python3 headless/focus.py old.mp4 new.mp4` compares mean absolute luma differences between neighboring pixels in face and background crops at frames 229, 469 and 709. This measures local detail and depends on scene content. Inspect the crops and the move visually as well.

Use `chin 16` to inspect the wild dog from eight angles per behavior. Run Blender in background mode with `--python-exit-code 1 --python headless/fringe.py` to check the exported geometry. This script relies on the current vertex ordering of the facial loft and tufts. It checks each centerline at rest and verifies the head weights and fixed bases. It does not test strand intersections with neighboring tufts.

Use `load 32` to inspect each elephant foot through eight phases of Walk. Run Blender with `--background --factory-startup --python-exit-code 1 --python headless/loads.py` to check UV coverage, attachment of the plates, and triangle orientation as the two loading targets blend. The orientation test uses 17 interpolations on the unskinned mesh. Use the elephant preview's stance test for imported animation values.

Run `node headless/render.cjs stripes 16` for eight shoulder views in each tiger behavior at the exported LOD. Run the native headless scene with `--script "$PWD/headless/scapula.gd"` and then `python3 headless/stripe_motion.py natural`. The latter measures directional texture stretch on the same outer shoulder triangles in 60 skinned poses of each behavior, including both moving shoulder shapes. The 95th percentile pools all sampled triangles and poses within a clip. The generator applies the UV relaxation once, before writing the tiger GLBs.

The elephant blink check counts central iris pixels directly in the 1440 × 900 Web viewport. Use `eye 96 --video` at each detail level for a complete orbiting close-up of EarFan. Run Blender in background mode with `--python-exit-code 1 --python headless/lids.py` to check eyelid width, center travel and hair attachment across 21 closure weights.

Run `node headless/render.cjs gaze 24` to inspect both eyes at several angles, including closing and reopening. Use `gaze 192 --video` for a 96-frame orbit per species, tiger first. The Web blink masks use the full 1440 × 900 viewport. Run `python3 headless/margins.py natural/assets/tiger natural/assets/wild-dog` to check welded edges, UV areas, aperture taper, blink overlap and triangle orientation over 21 interpolation steps per gaze direction in bind pose.

Use `blender --background --factory-startup --python-exit-code 1 --python headless/rim.py` to verify the tiger and wild dog eyelid hairs. It checks each strand against the animated lids at 21 weights from fully open to shut. LOD2 omits individual hairs. Inspect the two eye corners in frames 0, 5 and 6 of `gaze 24` because a central blink mask cannot detect fur appearing at the ends of the aperture.

Use `plume 16` for eight views per behavior of the wild dog tail. Use `plume 120 --video` at 30 fps to capture Trot for 24 frames and Listen for 96. Run the headless project with `--script "$PWD/headless/plume.gd"` and then use Blender background mode on `headless/plume.py` for skinned attachment and segment stretch checks.

Run `grip 24` to view the elephant trunk tip from below and in profile. Use `grip 144 --video` for the two complete loops at 30 fps. The camera tracks the last joint so motion of the two gripping edges stays visible. Run Blender in background mode on `headless/grip.py` to check tip clearance at 21 weights per level.

Use `bib 16` for eight angles per tiger loop and `bib 150 --video` for one full Stalk and LookAround sequence. Run `python3 headless/bib_color.py natural/assets/tiger` with NumPy and FFmpeg for the chest seam measurements. The standalone draft also includes a skinned tuft attachment test.

Use `ruff 16` for front and side checks of the wild dog chest and `ruff 120 --video` to show both full loops. The draft includes a standalone Godot sampler and Blender checker for tuft contact and chest color differences across the foreleg UV seam.

Use `node headless/render.cjs swat 144 --video` after each Web export to view the elephant tail in profile and from behind. The camera follows 48 frames of Walk and 96 of EarFan. The draft’s check_tail.py reuses sample_ears.gd poses to measure brush swing and shaft stretch.

Use `node headless/render.cjs sniff 120 --video` for a head-relative study of the painted dog muzzle through Trot and Listen. Use `muzzle 6` for six stills. The draft preview verifies pulse counts and loop endpoints, and check_sniff.py tests the deformation and whisker attachments.

Use `node headless/render.cjs bars 150 --video` after Web export for 54 frames of Stalk and 96 of LookAround. Use `bars 16` for fixed angles. The tiger draft’s check_forelegs.py consumes the same hashed poses as check_throat.py.

Use `node headless/render.cjs ivory 144 --video` for a head-relative orbit around the elephant’s tusks during Walk and EarFan, or `ivory 16` for matching stills. The draft’s check_ears.py tests both sockets and the midsection texture using the existing ear pose files.

Use `node headless/render.cjs toes 120 --video` for the painted dog’s front paw during Trot and Listen. Use `toes 16` for front and hind paw stills. The draft includes a 400-sample option in sample_throat.gd for check_paws.py.

Use `node headless/render.cjs hocks 150 --video` for the tiger’s lower hind legs during Stalk and LookAround, or `hocks 16` for matching stills. The draft’s check_forelegs.py accepts `--hind` after the Godot pose directory.

Use `node headless/render.cjs haunch 150 --video` for 54 frames of Stalk followed by 96 of LookAround around the tiger’s hips. Use `haunch 16` for matched stills. Pass `--hip` after the pose directory to check_forelegs.py.

### Ground motion

Run Godot with `--headless --path natural --script "$PWD/headless/soil.gd"` from the workspace root to project four foot locations through 72 views per behavior per LOD and compare the reconstructed ground coordinates with expected travel. This checks the camera transform independently of the GLB stance tests.

After the Web export, `node headless/render.cjs soil 540 --video` captures six seconds per species at 30 fps with a direct switch from travel to rest at three seconds. Run `python3 headless/soil_motion.py Wildlife-Naturalist.mp4` on the full 1440 × 900, 24 fps showcase. It estimates ground detail retention over 31 pairs of frames per species by projecting foreground points four frames ahead and correlating horizontal high-pass luminance. The test assumes the showcase camera path and excludes the portrait transition.

Use `node headless/render.cjs earfur 120 --video` to follow the wild dog's right and left ear outlines through a camera sweep in Trot and Listen. `dogears 12` produces the matched stills. The wild dog draft includes check_ear_fur.py for testing hair attachment with sample_throat.gd output.

### White coat exposure

Run `node headless/render.cjs plume 120 --video` and `node headless/render.cjs earfur 120 --video` at each detail level. Pass the unscaled videos to `python3 headless/tail_highlights.py`. Use filenames containing earfur for the backlit view and plume for the tail view. The script counts pixels with all channels at least 250 in decoded RGB frames. It measures the entire tail view and a fixed 304 × 156 rectangle starting at (904, 256) in frame 67 of the ear view. The count can vary with the codec and includes the background. Use matched shots with the same encoder settings.

Use `node headless/render.cjs sweep 144 --video` for a frontal trunk study and `reach 144 --video` for a side view. Both show Walk for 48 frames and EarFan for 96 frames. These are in-place studies with a fixed camera. Use the field and stride clips to review ground motion. The elephant generator calls trunk_motion.py on fresh GLBs before the light bake. The draft’s check_ears.py measures tip travel and the delay between peak base and tip flexion.

Use `node headless/render.cjs padload 204 --video` to track a forepaw for 54 frames of Stalk, a hind paw for another 54 frames, then the forepaw for all 96 frames of LookAround. The close-up uses a smaller terrain tile for detail. Use the field and stride shots to judge forward travel. Run the draft’s sample_throat.gd with --paws and use check_paw_load.py in background Blender for full skinned heights.

### Eye reflections

Run `node headless/render.cjs glint 36` after each Web export. Save the capture directory before the next run. There are 12 images per animal in elephant, tiger, dog order. The six pairs for each animal cover three angles per eye, first open and then shut. For a control export, replace `hide.next_pass=sheen` with `hide.next_pass=null` in the **staging copy** of field.gd and re-export Web. Run `python3 headless/compare_glint.py CONTROL ENABLED` on the two image directories. The script counts pixels where at least one decoded channel differs by more than 8/255. Inspect the changed areas visually as well. Re-run prepare.py to restore the staged viewer after a control export.

For motion, use `eye 96 --video` for the elephant and `gaze 192 --video` for the tiger followed by the wild dog. The cornea shader uses the habitat plate as an approximation of the surroundings. It depends on this viewer's lighting and the species-specific texture atlas coordinates.

Use `load 48` for 12 still views per elephant foot or `load 192 --video` to follow each foot for one 48-frame Walk cycle. The camera tracks the foot horizontally. Ground travel is continuous within a shot even when the motion clip wraps. Run `python3 headless/heel_motion.py FILE.mp4` on the original 1440 × 900 capture to inspect adjacent frames near the wrap. The last shot follows a swinging foot and has substantial ground motion.

Use `node headless/render.cjs plates 192 --video` for the elephant forefoot and hind foot through Walk (48 frames each) and a moving view of the front nails in EarFan (96 frames). The camera tracks the foot horizontally. Use the three detail exports separately and synchronize by frame number. Run headless/loads.py in background Blender after rebuilding the meshes to verify the nail shells against their own pads.

### Guard hairs

Use `node headless/render.cjs mantle 384 --video` at each detail level. Each of the four shots is 96 frames long in Stalk, LookAround, Trot, Listen order. Each shot covers one full cycle, slowing the two traveling clips for inspection. The camera orbits the dorsal surface from opposite sides in the two behaviors. For the control render disable guard_enabled in the staged Web project and export again. Run `python3 headless/coat_luma.py CONTROL.mp4 ENABLED.mp4` for changes in mean brightness within a fixed crop. This measures large brightness jumps and cannot exclude local shimmer or motion aliasing.

Run Godot with `--headless --path natural --script "$PWD/headless/test_mantle.gd"` to check the G key, pass order and preservation of the eye effect and animation time. The guard hair shader is an optional five-pass effect for the tiger and dog only.

Use `node headless/render.cjs ribcage 216 --video` to record Trot and Listen from above followed by Listen from the side. Pair it with the 120-frame sniff capture by repeating frames 24–119 for the second Listen view.

Use `node headless/render.cjs dogshoulder 120 --video` for one Trot cycle and an orbit across the chest during Listen. Request 240 frames to repeat the pass with a neutral material for isolating geometry from texture artifacts.

### Exposure comparison

After the Web export for each detail level, run `node headless/render.cjs latitude 108`, then `python3 headless/latitude.py`. This mode saves PNG frames. The first 36 frames isolate the three animals on magenta. The next 36 use linear mapping without ground bounce or adjustments. The final 36 use the field settings. Each group contains six moving and six resting views per animal. Use the same export for all three passes.

### Interrupting a step

Run `node headless/render.cjs reverse 1080 --video` after preparing and exporting Web. The first 540 frames use the previous controller in legacy_step.gd. The next 540 repeat the same toggles with the current controller. Each animal has six seconds at 30 fps. The comparison uses frame 0 alongside frame 540, continuing through frames 539 and 1079.

Run `node headless/render.cjs joints 432 --video` to compare the previous interrupted swing timing (before_root.gd) to the updated controller. The 24 fps capture contains two blocks of three animals, each lasting 72 frames per animal. The request to stop comes halfway through the gait and is reversed after about 10% of the transition. Pair frame 0 with 216 and show at half speed.

### Tiger muzzle

Use `node headless/render.cjs planum 150 --video` for one 1.8-second Stalk followed by one 3.2-second LookAround. The head-relative camera starts in profile and circles the nose during LookAround. Set DETAIL at export time for each mesh. The 30 fps video covers the full loops without a duplicated final frame.

### Trunk folds

After baking `res://sources/elephant_eye.gd` with headless Godot in the natural project, run `python3 headless/repack_hide.py` from the workspace root to replace the three embedded hide maps without re-exporting mesh or animation data. The baker uses the original normal and roughness sheets and skull sampling data in /private/tmp. Export the Web build for each detail level. Run `node headless/render.cjs folds 144 --video` for the midsection and `node headless/render.cjs grip 144 --video` for the end of the trunk. Both capture 48 Walk frames and 96 EarFan frames at 30 fps.

For the tiger belly pass run `sh headless/bake_abdomen.sh` from the workspace root with tiger-review available. This reads the original per-level color maps at a387510 from Git and replaces the corresponding color maps in natural/assets/tiger. Use the matching geometry from that revision. Export Web again at each DETAIL, then run `node headless/render.cjs abdomen 150 --video`. The camera arcs under the belly over one Stalk and one LookAround. The two clips have 54 and 96 frames at 30 fps.

Run `python3 headless/inner.py` from the workspace root for the next tiger revision. This reads the per-level belly revision at 2546782 from tiger-review and generates the full replacement GLBs, including new inner shoulder charts. Do not run the earlier belly pass afterward. Capture `node headless/render.cjs axilla 150 --video` after each Web export. The camera crosses below the shoulders once per behavior.

For the tiger pads, run `python3 headless/sole.py` after the inner shoulder pass. This takes 3e4d47e from tiger-review as its source. Export Web at each DETAIL and run `node headless/render.cjs soles 204 --video` for the underfoot diagnostic, then `node headless/render.cjs padload 204 --video` for the same timing above ground.

For the wild dog sole revision run `python3 headless/dogsole.py` from the animals workspace. It reads e4631ab from wild-dog-review and refreshes all three dog meshes. For each Web export, use `node headless/render.cjs dogsoles 144 --video` for Trot on the front and hind feet and Listen on the front foot. The diagnostic camera looks up from below with the floor hidden. Use `node headless/render.cjs toes 120 --video` for the ground view.

For the elephant foreleg unwrap run `python3 headless/chest.py` from the workspace root. It reads the trunk-tip revision e508d56 from elephant-review and bakes both shoulder charts into each GLB. After each Web export, use `node headless/render.cjs chest 144 --video` for one full arc in each behavior.

For the rear leg unwrap run `python3 headless/hind.py` from the workspace root. It reads 93cdd29 from elephant-review, so it includes the foreleg revision. Use `node headless/render.cjs hind 144 --video` on each Web export for a rear arc in Walk and EarFan. Run both variants of check_chest.py in the elephant draft with fresh pose data.

For the outer tiger forelegs run `python3 headless/cuffs.py` from the workspace root with NumPy and FFmpeg. This uses the GLBs at b6a5ae3 in tiger-review. Export each level and run `node headless/render.cjs cuffs 150 --video` for a close pass over opposite sides during Stalk and LookAround.

Rebuild the wild dog cheek tufts from 3347ebb in wild-dog-review with `python3 headless/temple.py`. Run `node headless/render.cjs temple 120 --video` after each Web export. The first 24 frames cover Trot from the negative Z side. The next 96 cover Listen from positive Z. Compare the lowest detail against the same capture at 3347ebb.

Run `python3 headless/rump.py` with NumPy and FFmpeg to rebuild the rear hide maps from 3a50a3d in elephant-review. After each Web export, record `hind 144 --video` for the leg and rump comparison and `swat 144 --video` to inspect the moving tail. The LOD2 comparison uses matched frames from 3a50a3d on the left.

Run `python3 headless/shoulder_join.py` to rebuild the tiger shoulder color patches using the f82d21b revision in tiger-review. Use NumPy and FFmpeg. After each Web export, use `cuffs 150 --video` for the outside and `axilla 150 --video` to pass beneath the chest. The LOD2 comparison crops both recordings to 1152 × 640 at (144, 0).

Run `python3 headless/clear_lid.py` to rebuild the wild dog upper lid and adjust the attachment points of its hairs from 28f5f86. Use `temple 120 --video` to compare both loops and `gaze 192 --video` for the full Listen eye sequence in the second half of the capture. Inspect frames 100 and 104 in the temple view, since a check at full closure misses the previous corneal breakthrough.

### Perspective captures

Set LENS=1 DUST=1 FIELD_LIGHT=1 CAT_COAT=1 CAT_PADS=1 DOG_COAT=1 DOG_PADS=1 SOLE_SHADE=1 when running prepare.py to reproduce the three standalone turntables. The playable field camera uses perspective by default. The older diagnostic close-ups keep their orthographic calibration. The light check uses perspective for ground projection and orthographic eye masks for the blink test.

For each DETAIL from 0 through 2, prepare and export Web, then run `node headless/render.cjs lens 414 --video` and `node headless/render.cjs light 12`. Save /private/tmp/film-lens.mp4 separately for each level. The 30 fps film contains 144 elephant frames, 150 tiger frames and 120 wild dog frames. Each species starts with its traveling loop and cuts to a second camera for the 96-frame stationary behavior. The 24 fps show uses the normal controller transitions. soil_motion.py now intersects the perspective view rays with Y=0 before applying forward travel and projecting the samples back into the second view.

For matched elephant Walk → EarFan → Walk ground views use `node headless/render.cjs soledust 480 --video` after the Web export at each DETAIL. Frames 0–239 hide the particles, then 240–479 repeat the same poses and camera with particles visible. The dog equivalent is `node headless/render.cjs dust 360 --video` with 180 frames per pass. Both run at 30 fps. DUST=1 enables the optional effects for the standalone previews.

For a paired tiger eye comparison, set CAT_FOCUS_BASE=1 when preparing the export and run `node headless/render.cjs catfocus 300 --video`. This isolates the two tiger GLBs to keep the Web package small. The first 150 frames show 104df7b and the second 150 the working copy. Each half covers Stalk (54 frames) and LookAround (96 frames). Rebuild without CAT_FOCUS_BASE for the all-species light tests and field showcase.

For the dog set DOG_FOCUS_BASE=1 during preparation and run `node headless/render.cjs dogfocus 252 --video`. This exports only the paired wild dog meshes. Each 126-frame half starts with six diagnostic masks at 0, ±0.22, ±0.42 and 0 radians. The next 24 frames cover Trot and the final 96 cover Listen. Run `python3 headless/iris_projection.py movie.mp4` on the raw 1440 × 900 video before cropping. It measures the visible bounding boxes of the projected central 22-texel discs. Rebuild without DOG_FOCUS_BASE before the light check and full showcase.

Run `node headless/render.cjs earshade 288 --video` for a matched perspective comparison of elephant shoulder lighting at each DETAIL. The first half restores the former directional shadow opacity and disables the moving blade shade. Each pass covers Walk (48 frames) and EarFan (96 frames). Run `python3 headless/ear_contrast.py movie.mp4` on the uncropped output for the opening patch comparison.

For the tiger tail, run `node headless/render.cjs ringfur 300 --video`. Compare frames 0–149 with the extra tail hairs disabled to 150–299 with them enabled. Each pass includes 54 frames of Stalk followed by 96 frames of LookAround. Use `python3 headless/tail_rim.py movie.mp4` on the raw 1440 × 900 output to check the upper range of the highlights on the terminal bands at the start of Stalk.

Run `python3 headless/tip_profile.py` after the scapula.gd sample. The script compares 4065b51 with the current LOD2 against LOD0 in the last 136 mm of the tail. To film the pair, prepare with TIP_BASE=1 DETAIL=2 and render `tailtip 300 --video`. Frames 0–149 use the previous GLB and 150–299 the revised one. With TIP_BASE unset, use `tailtip 150 --video` to record the current level only.

For matched wild dog nasal shading run `node headless/render.cjs dogleather 240 --video`. Frames 0–119 turn off nose_sheen. The following 120 repeat Trot and Listen with it enabled. Run `python3 headless/nose_sheen.py movie.mp4` on the raw video for frontal nostril samples and brightening in the upper muzzle region.

Prepare with CHIN_BASE=1 and each DETAIL, then run `node headless/render.cjs jawtrim 240 --video`. The first half uses 6be0893 with jaw_underfur disabled. The second half uses current meshes and shading. Both cover 24 Trot frames and 96 Listen frames. Rebuild without CHIN_BASE before the full showcase and light tests.

For the elephant tail comparison, prepare each DETAIL with SWING_BASE=1 to include the a1def85 reference. Export Web and run `node headless/render.cjs brushswing 288 --video`. The first 144 frames show the reference and the next 144 show the revision, each with 48 Walk and 96 EarFan frames at 30 fps. Omit SWING_BASE when rebuilding the full showcase.

For the tiger lower legs, prepare each DETAIL with CAT_COAT=1, CAT_PADS=1, FIELD_LIGHT=1 and SOLE_SHADE=1. Export Web and run `node headless/render.cjs shinfur 300 --video`. The two halves use matching camera paths and phases with shin_coat off then on. Each 30 fps half covers 54 frames of Stalk followed by 96 of LookAround. The camera moves from the hocks to the wrists halfway through LookAround.

For the tiger hock shape comparison set BEND_BASE=1 with DETAIL=2. Export Web and run `node headless/render.cjs hockshape 300 --video` to record ff75f93 and the current LOD2 in sequence. Unset BEND_BASE and use 150 frames for each of the two higher levels. Each 30 fps run contains Stalk then LookAround.

For wild dog whiskers prepare each DETAIL with DOG_COAT=1, DOG_PADS=1, FIELD_LIGHT=1 and SOLE_SHADE=1. Export Web and run `node headless/render.cjs vibrissae 240 --video` for matching 120-frame off/on clips, each with Trot for 24 frames then Listen for 96. Run `node headless/render.cjs strandtest 32` and save /private/tmp/cap-strandtest under a separate directory per level. Use the three directories in order as inputs to check_whisker_filter.py.

For tiger whiskers use CAT_COAT=1, CAT_PADS=1, FIELD_LIGHT=1 and SOLE_SHADE=1 per DETAIL. Export Web, then run `node headless/render.cjs catwhisk 300 --video` for paired 150-frame clips. The first 54 frames in each half show Stalk and the following 96 show LookAround. Capture `node headless/render.cjs catstrand 32` for the dark-background test. Copy /private/tmp/cap-catstrand into one directory per level before changing DETAIL. Pass the directories in order to the tiger's check_whisker_filter.py.

For elephant forelegs use FIELD_LIGHT=1, SOLE_SHADE=1, LENS=1 and DUST=1 per DETAIL. Export Web and run `node headless/render.cjs armhide 288 --video`. Each half follows one foreleg during Walk for 48 frames and the opposite foreleg during EarFan for 96. Crop 900 × 900 from the center of each frame and stack the halves left to right for check_foreleg_hide.py.

For the wild dog cornea prepare each DETAIL with FIELD_LIGHT=1, DOG_COAT=1, DOG_PADS=1, DUST=1, LENS=1 and SOLE_SHADE=1. Export Web and run `node headless/render.cjs doggloss 240 --video`. Crop the central 544 × 320 pixels of each frame. Stack the first 120 frames on the left and the second 120 on the right for check_cornea_light.py. Each half shows 24 Trot frames then 96 Listen frames.

### Foreground occlusion in the plain turntables

Use the same flags as the films. Repeat at DETAIL=1 and DETAIL=2, then restore DETAIL=0 for normal recordings.

```sh
DUST=1 DETAIL=0 FIELD_LIGHT=1 LENS=1 CAT_COAT=1 CAT_PADS=1 DOG_COAT=1 DOG_PADS=1 SOLE_SHADE=1 python3 headless/prepare.py
/Applications/Godot-4.7.2.app/Contents/MacOS/Godot --headless --path /private/tmp/fauna-webbuild --export-release Web /private/tmp/fauna-web/index.html
for animal in elephant tiger wild-dog; do
    node headless/render.cjs "$animal" 1 --check-floor || exit 1
done
```

Each preview samples 16 poses across its two loops, with three renders per pose. The one output frame signals the end of the test. Inspect the Floor lines for opaque sample counts, changes to those samples and visible shading on the floor. The first two controls use a neutral and a green cover over the shadow pass to identify opaque parts of the model. Partially transparent fur and the softness of the ground shadows need separate visual checks.

### Elephant skin filtering

With the regular turntable settings, run `node headless/render.cjs temples 288 --video` after each export. The first 144 frames disable the skin filter in the Web test harness, then the same Walk and EarFan camera paths repeat with the filter enabled. Check the Skin levels log for 0 and 10 on both maps. To assemble the paired clip for the elephant checker use the following command.

```sh
ffmpeg -i /private/tmp/film-temples.mp4 -filter_complex 'crop=1200:530:120:180,split[a][b];[a]trim=end_frame=144,setpts=PTS-STARTPTS[c];[b]trim=start_frame=144,setpts=PTS-STARTPTS[e];[c][e]hstack' -crf 14 -pix_fmt yuv420p -movflags +faststart /private/tmp/skin-comparison.mp4
python3 elephant-review/assets/elephant/check_filter.py /private/tmp/skin-comparison.mp4
```

### Upper ear comparison

Add RIM_BASE=1 to the standard prepare.py flags and export again. Run `node headless/render.cjs rimroll 288 --video`. This loads the previous elephant model from bcbd5d7 in the LOD9 slot and the revised one in LOD0. The second 144 frames repeat the camera path with the revised model. Crop each half to 1200 by 740 at (120,80) and stack horizontally. Omit RIM_BASE and export normally before capturing the showcase or other species.

### Tiger back and stripe comparison

Use the standard turntable export with CAT_COAT=1. Run `FILM_CRF=11 node headless/render.cjs saddle 300 --video`. Each half starts with 54 Stalk frames and continues with 96 LookAround frames. The second half enables both the dorsal fur shader filter and smaller skin texture levels. The camera tracks the upper back from behind during Stalk and from ahead during LookAround. Use the central crop to exclude the upper limit of the background plate.

```sh
ffmpeg -i /private/tmp/film-saddle.mp4 -filter_complex 'crop=1200:620:120:178,split[a][b];[a]trim=end_frame=150,setpts=PTS-STARTPTS[c];[b]trim=start_frame=150,setpts=PTS-STARTPTS[e];[c][e]hstack' -crf 14 -pix_fmt yuv420p -movflags +faststart /private/tmp/saddle-pair.mp4
python3 tiger-review/assets/tiger/check_saddle.py /private/tmp/saddle-pair.mp4
```

### Wild dog coat along the spine

Use the standard turntable settings, including DOG_COAT=1. Run `FILM_CRF=11 node headless/render.cjs dogridge 240 --video`. Each half contains 24 Trot and 96 Listen frames, with the camera moving from a rear angle to a view toward the hip over the shoulder. The second half adds the new texture levels and shortens the raised fur near the spine. Check the log for eleven levels on both color and normal maps.

```sh
ffmpeg -i /private/tmp/film-dogridge.mp4 -filter_complex 'crop=1200:840:120:30,split[a][b];[a]trim=end_frame=120,setpts=PTS-STARTPTS[c];[b]trim=start_frame=120,setpts=PTS-STARTPTS[e];[c][e]hstack' -crf 14 -pix_fmt yuv420p -movflags +faststart /private/tmp/ridge-pair.mp4
python3 wild-dog-review/assets/wild-dog/check_ridge.py /private/tmp/ridge-pair.mp4
```

### Elephant hind leg close-ups

For each DETAIL value from 0 to 2 prepare the field scene with FIELD_LIGHT=1, DUST=1 and LENS=1. Run `FILM_CRF=11 node headless/render.cjs shinwrinkle 288 --video` after export. Each half has 48 Walk and 96 EarFan frames. The first disables the hind leg overlay, the second enables it. Crop each view to 1140×800 at (150,50) and stack the halves horizontally in time sync for check_hind_hide.py. The camera tracks opposite legs in Walk and EarFan.

The capture process rejects Godot script and shader errors and uncaught page exceptions even if the expected frame count arrives.

### Wild dog lower leg coat

Use the field export with DOG_COAT=1, DOG_PADS=1 and DUST=1. Capture `FILM_CRF=11 node headless/render.cjs wristflow 288 --video` at each DETAIL level. Each 144-frame half contains one front and one rear Trot cycle, then the front and rear views of Listen. The first half disables wrist_flow. Crop both halves to 860×690 at (290,90) and stack horizontally in time sync for check_wrist_flow.py.
