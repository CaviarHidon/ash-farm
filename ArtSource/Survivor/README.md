# Greyline field surveyor

The new default is an original silver-haired traveller in a fitted blue tunic with a single mantle, gold edging, split tails, a slim braid and a hanging stone earring. Use **V** to see the outfit, **K** to wear or remove the spare respirator and **F** to switch to first person. The default face is uncovered. The console command `FarmMask` also switches the respirator.

The single skinned mesh has 89 joints and eight surfaces. The head, eyes, brows and ear jewellery follow the head joint. The clothing follows the driver's skeleton through transferred weights. The project keeps its first-person hands and seated motorcycle rider. Cloth simulation and facial animation are outside this model. Only the visible body is replaced, so the driver's animation blueprint, sockets and collision stay in use. Mask geometry has its own material section, excluded from baked contact shadows on the face.

Use `FarmCharacter SWAT` for the darker jacket and `FarmCharacter Astronaut` to restore the blue jacket. These are historical command names for two dyes on one character. Switching dye preserves the mask state. [Views in Main](../../Docs/NightWatch/Fieldbook.html#survivor).

## Sources

[MakeHuman](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md) explicitly releases these four source assets under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Original credits include Manuel Bastioni, Data Collection AB, Joel Palmius and Jonas Hauquier. The [source header](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj#L1-L13) records the release. The previous cropped and blended head in `head.json` is derived from the following files at that revision.

- [base.obj](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj)
- [asian-male-young.target](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/asian-male-young.target)
- [caucasian-male-young.target](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/caucasian-male-young.target)
- [caucasian-male-old.target](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/caucasian-male-old.target)

The current [face](../../Tools/Survivor/visage.py) is a new parametric mesh. Profile sections define the silhouette. The eyelash, iris, cornea and pupil follow the rounded surface between the lids. The retained MakeHuman crop was used as a dimensional guide for the upper skull and the optional [respirator](../../Tools/Survivor/respirator.py). The new head can be built without the crop. [Hair](../../Tools/Survivor/hair.py) and [clothing](../../Tools/Survivor/tailor.py) are generated locally. The project's Greyline linen provides the weave. The original Unreal mannequin supplies the bind pose and weight guide.

The art direction draws on the discussion of expression and hair contrast in the [Genshin Impact art team's design notes](https://genshin.hoyoverse.com/en/news/detail/8642). The artwork, game files, names and characters of that game are not included here.

## Rebuild

The game loads the saved assets in `Content/0_/Survivor`. Launching Main requires neither Blender nor a download.

1. To re-cut the head only, place the four files above under `Saved/Survivor` and run `python Tools/Survivor/extract_head.py` with NumPy. This only recreates the legacy dimensional guide. Skip this step for the current head.
2. Run [rig.py](../../Tools/Survivor/rig.py) in an idle UE 5.8 editor, or use its Python commandlet with `-AllowCommandletRendering -RenderOffscreen -d3d12`. The skeletal FBX exporter needs a rendering device. Keep the fitting guide in Saved.
3. Run `blender --background --factory-startup --python-exit-code 1 --python Tools/Survivor/assemble.py -- --portrait` with Blender 4.3.2. The four workbench previews are local to Saved. The FBX includes only the dressed mesh and the matching joint hierarchy. The guide is excluded.
4. In a fresh UE Python process run [import_asset.py](../../Tools/Survivor/import_asset.py) with the legacy FBX importer enabled. It saves a separate skeleton, binds all eight material slots and adds the alternative dye. UE may rebuild the FBX bind pose on import. Confirm the socket and appearance tests before using a re-export.
5. Run the [Main integration harness](../../Tools/Integration/verify_main.py) with `ASHFARM_INTEGRATION_SUITES=Survivor,NightWatch,MotorPool`. Verify the eyes, fingers, scarf, boots and sling in the captures, then check a shoulder view with the jetpack.
