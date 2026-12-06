# Seven-spotted lady beetle

The adult *Coccinella septempunctata* has a 7.52 mm body, excluding its antennae. Each GLB contains the same 19-joint skeleton, embedded shell pigment and in-place `walk` clip. Select a detail level for your camera distance. LOD0 has 19,984 triangles, LOD1 has 7,304 and LOD2 has 3,360.

Import one GLB as a scene in Godot 4. Set the walk animation to linear looping in Advanced Import Settings. Move the parent along the beetle's forward axis (+X) during playback. The authored stroke spans approximately 1.1 mm during stance. Start at 2.5 mm/s and adjust travel speed for the terrain. In Godot 4.7.2, sampling 240 intervals per cycle at that speed gave 0.35–0.41 mm/s mean absolute fore-aft ankle drift during the near-ground phase (within 0.03 mm of minimum ankle height). All six ankles rose 0.50–0.52 mm per cycle at each detail level. The preview plays three cycles at reduced speed.

The shell shape and spots follow the [UC IPM identification reference](https://ipm.ucanr.edu/natural-enemies/sevenspotted-lady-beetle/). The leg joints and foot placement draw on the [ladybird walking study, figures 2 and 6](https://doi.org/10.3390/biomimetics9030184). The alternating leg groups and their timing are an authored approximation. Terrain contact requires the game to orient the parent to its surface.

All geometry, pigment, rig, animation and rendered frames are original to this contribution by myxoh. Released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Reference photographs are linked for comparison.
