# City wildlife

Open **Fauna** in the English farm terminal. Select **Ground** or **Air**, choose **Members**, then choose an animal to observe. **Group** fits the family in the viewfinder. **Young**, **Side** and **Record** switch to the juvenile, reverse the camera and log a behavior. The list pins the active families while it is open. Close it before traveling to another habitat.

The range list shows the nearest habitat, compass direction, distance and activity window. The listed family is more likely to appear during that window. Approach the central park in Manhattan for six ground species, or look up from Greyline at dusk for the flight paths. Every group has two adults and one or two juveniles.

| Species | Example habitat | Most active | Field mark and behavior | Preview tag |
|---|---|---|---|---:|
| Railyard Raccoon | Harlem Commons | 17:30–06:30 | A dark mask and ringed tail. The leader scavenges after sunset. | 3570 |
| Mosaic Tortoise | Queens W Grove | 06:05–17:20 | Staggered shell plates. The head retracts when startled. | 3580 |
| Signal Hare | Central Glade | 04:50–11:15 | Long tipped ears and paired bounds. It detects a walker from 6.65 m. | 3590 |
| Cinder Boar | Central South Bank | 16:20–08:35 | Two ivory tusks and a mane. The snout digs at the end of a run. | 3600 |
| Wireback Porcupine | Central West | 18:10–07:45 | A hinged fan of two-tone quills lifts in defense. | 3610 |
| Sunfin Skink | Central Terrace | 08:05–17:00 | The long tail counters the body's sway. The jaw darts toward insects. | 3620 |
| Signal Jackdaw | Greyline East | 05:40–17:50 | A light collar and dark wings. The formation changes height twice per hour. | 3810 |
| Copper Bat | Southern Tracks | 18:00–05:30 | Ribbed wing membranes and short dives. | 3820 |
| Bell Tower Owl | Prospect West | 17:00–06:55 | Broad wings and a pale face. Long glides alternate with slow climbs. | 3830 |
| Forktail Swallow | North Gate Sky | 06:05–18:20 | Long tail streamers, fast wingbeats and sustained dives. | 3840 |

These are fictional descendants of urban wildlife. The [WildlifeNYC raccoon profile](https://www.nyc.gov/site/wildlifenyc/animals/raccoons.page) informed scavenging and the eye mask. [WildlifeNYC's account of bats](https://www.nyc.gov/site/wildlifenyc/animals/bats.page) informed the evening group dives. The [Cornell Lab barn owl guide](https://www.allaboutbirds.org/guide/Barn_Owl) informed the facial disc and quiet gliding. The models are generated from the project's own geometry code and Greyline materials.

## Population and combat

The new city species occupy 24 ground sites and 24 aerial sites. The previous 206 surveyed sites and eight farm families keep their original tags. Each new ground species has four sites and each new flyer has six. All share the existing cap of 24 animals across seven families. The scheduler checks every 0.75 game seconds, adds at most one incoming family per check after startup and keeps the existing 190 m arrival and 230 m departure distances.

The population manager samples living city titans each check. A ground leader within 46 m of a titan alarms the family. The porcupine and tortoise brace while other families run for cover. Flights within a 72 m horizontal radius break formation and climb. Extreme weather overrides ground defenses and sends young and adults to their refuge. These ten species are wildlife. Their meshes have no blocking collision, health rewards or damage drops.

## Verification

1. Run `python -B Tools/Fauna/ranges.py` from the checkout to regenerate and check the surveyed routes against the city geometry. The new family IDs span 3570–4040 in steps of ten.
2. Run the Unreal automation tests `AshFarm.Fauna.CityRanges` and `AshFarm.Fauna.CityWildlife` to check the population budget, schedules, flight or ground assignment and alarm responses.
3. In a dedicated rendered editor open `/Game/0_/Maps/Main`, stop PIE and run the following in the UE Python console.

```python
import unreal
from pathlib import Path
root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root / "Tools/Fauna/verify_city_wildlife.py").read_text(encoding="utf-8"))
```

The test starts PIE, loads two controlled rosters and checks the ten families, shared mesh references, materials, camera changes and journal entries. It saves sixteen PNG captures and `main-pie.json` in `Saved/CityWildlife`. Set `ASHFARM_WILDLIFE_QUIT=1` only if the dedicated editor should exit afterward. Use `Tools/Fauna/verify_main.py` for the longer natural rotation and complete site checks.
