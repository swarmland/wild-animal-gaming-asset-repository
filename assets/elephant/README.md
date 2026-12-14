# African savanna elephant

*Loxodonta africana* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/elephant)

The Walk cycle covers 1.8 m in 1.6 s at 1.1250 m/s along +X. EarFan runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/elephant/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

## Checks and limits

LOD0 / LOD1 / LOD2 contain 23,448 / 12,356 / 7,932 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square. Separate closed parts overlap at joints. Each file embeds base color and metallic-roughness maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 31 samples per clip per LOD. For each foot, 101 samples over the 68% stance interval measured at most 1.83 mm longitudinal drift after adding travel and 0.43 mm height change across the three LODs. Measurements use joint transforms on flat ground.

Ear shape, skin folds and trunk attachment need further sculpting. Uneven terrain, full behavior coverage and the ten-instance benchmark remain open.

Original procedural meshes, rigs, animation and textures by myxoh with Codex, under the repository MIT license.
