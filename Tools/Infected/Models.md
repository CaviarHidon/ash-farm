# Infected models

`sculpt.py` generates the adult characters in a shared standing pose. Each character has ten static meshes. The runtime rotates these parts at the neck, shoulders, elbows, hips and knees. The waist and both thighs attach to the actor independently so leaning the upper body leaves the legs in place.

| Variant | Recognition cues | Motion |
| --- | --- | --- |
| Walker | Weathered work jacket, reflective harness, asymmetric mineral growth | Stooped reach |
| Runner | Rust-red shell, swept crest, forearm spurs, narrow legs | Low forward sprint |
| Spitter | Split mandible, green throat and shoulder reservoirs, breathing tubes | Ranged attack |
| Brute | Reinforced helmet and jaw, interlocking plates, oversized gauntlets | Heavy swing |

## Rebuild

Run from the directory containing `AshFarm.uproject` with Blender on the path.

```powershell
blender -b --factory-startup --python-exit-code 1 -P Tools/Infected/build.py -- --preview
blender -b --factory-startup --python-exit-code 1 -P Tools/Infected/build.py
```

The first command poses the joints for a studio render in `Saved/InfectedStudio/Lineup.png`. The second writes 40 FBX files and `layout.json` in `ArtSource/Infected`. It validates the meshes, checks for degenerate triangles and verifies the foot soles meet the ground. Greyline materials are shared with the existing scene.

Use the UE 5.8 PythonScript commandlet to import the meshes. Set `UE_ROOT` to the directory containing the engine's `Engine` folder.

```powershell
$editor = Join-Path $env:UE_ROOT 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$project = (Resolve-Path 'AshFarm.uproject').Path
$script = (Resolve-Path 'Tools/Infected/import_infected.py').Path
& $editor $project -run=pythonscript "-script=$script" '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities' -unattended -NoP4 -NoLiveCoding -nullrhi
```

The importer verifies material assignments and part bounds. Look for `ASHFARM_INFECTED_READY 40 joint meshes`. The package names follow `/Game/0_/Combat/Infected/SM_<variant>_<part>`. The import does not place actors in the level.

## Rig and gameplay

The manifest uses centimetres and Unreal axes. +X points forward, +Y points right, and +Z points up. The FBX conversion reverses Blender's Y coordinate. The manifest contains absolute `pivot` positions from the feet and parent-relative `relative` offsets. A blank parent means the actor root. Use part names as keys because the FBX export order differs from the C++ enum order.

If the rig changes, update the joint table in `Source/AshFarm/Private/CityInfected.cpp` and verify the resulting stance, reach, floor contact and death pose in Main. The studio render is a pose check. In-game size, stride, aim and attack timing come from the game code.
