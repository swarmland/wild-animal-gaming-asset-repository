# African wild dog

*Lycaon pictus* · metre scale · [species reference](https://animals.sandiegozoo.org/animals/painted-dog-african-hunting-dog)

The Trot cycle covers 1.3 m in 0.8 s at 1.6250 m/s along +X. Listen runs for 3.2 s. Both clips are in place. Timing is an animation choice.

## Preview

Run from the project root with Godot 4.7.2. Choose 0, 1 or 2 for FAUNA_LOD.

```sh
FAUNA_LOD=0 godot --path . --script res://assets/wild-dog/preview.gd
```

[Watch the Godot turntable](turntable.mp4). The preview switches clips every four seconds and orbits the model. Use the embedded image setting in preview.gd for runtime loading. The default extraction path crashed in a standalone test.

## Checks and limits

LOD0 / LOD1 / LOD2 contain 35,404 / 16,796 / 9,796 triangles. Every edge had two incident faces after welding coincident positions. UVs stayed inside the unit square. Separate closed parts overlap at joints. Each file embeds base color and metallic-roughness maps.

Godot 4.7.2 loaded each GLB with GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED. Both clips moved and matched local bone poses at the seam across 31 samples per clip per LOD. For each foot, 101 samples over the 44% stance interval measured at most 2 mm longitudinal drift after adding travel and 0.67 mm height change across the three LODs. Measurements use joint transforms on flat ground.

The muzzle, hocks and ear bases need further contour work. Uneven terrain, full behavior coverage and the ten-instance benchmark remain open.

Original procedural meshes, rigs, animation and textures by myxoh with Codex, under the repository MIT license.
