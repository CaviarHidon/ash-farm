"""Import the quarter in the full editor (-ExecutePythonScript) and update Main."""
import json
import os
from pathlib import Path
import sys
import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station
from station_geometry import NEAR_PARTS

FOLDER = ROOT/"ArtSource/Homestead"
ASSETS = station.PACKAGE+"/Homestead"
LAYOUT = json.loads((FOLDER/"layout.json").read_text(encoding="utf-8"))
EDITOR = ue.get_editor_subsystem(ue.EditorActorSubsystem)


def xyz(p):
    x,y,z = p
    return ue.Vector(y,x,z)


def materials(groups):
    return {k:station.load(station.PACKAGE+"/Materials/M_"+k)
            for k in sorted({key for part in groups for key in part["materials"]})}


def import_all():
    if os.environ.get("ASHFARM_QUARTER_MAP_ONLY"):
        return {g["name"]:station.load(ASSETS+"/SM_"+g["name"]) for g in LAYOUT["groups"]}
    if not os.environ.get("ASHFARM_QUARTER_ONLY"):
        parts = json.loads((station.ART/"Export/station.json").read_text(encoding="utf-8"))["groups"]
        legacy = [part for part in parts if part["name"] in NEAR_PARTS]
        station.import_meshes(legacy, materials(legacy), smooth=True)
        scenery = [part for part in station.basin_spec()["groups"]
                   if part["name"] in ("Road","Windbreak","Outcrops","Scrub")]
        station.import_meshes(scenery,materials(scenery),scenery=True)
    groups=LAYOUT["groups"]
    return station.import_meshes(groups, materials(groups), source=FOLDER, folder=ASSETS, smooth=True)


def install():
    mesh_api = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    if not mesh_api or not EDITOR:
        raise RuntimeError("Open the full editor with -ExecutePythonScript to verify UCX hulls")
    meshes = import_all()
    for g in LAYOUT["groups"]:
        n = mesh_api.get_convex_collision_count(meshes[g["name"]])
        if n != g["hulls"]:
            raise RuntimeError("Collision mismatch on %s, expected %d, found %d"%(g["name"],g["hulls"],n))
    world = ue.EditorLoadingAndSavingUtils.load_map(station.MAIN)
    actors = station.main_actors()
    original = station.farm_snapshot(actors)
    if (not world or len([a for a in actors if isinstance(a,ue.PlantBed)])!=6 or
            len([a for a in actors if isinstance(a,ue.AshFarmWarehouse)])!=1):
        raise RuntimeError("Unexpected farm layout")
    placed = set()
    def place(name,kind,pos,yaw=0):
        label="GL_Quarter_"+name
        matches=[a for a in actors if a.get_actor_label()==label]
        if len(matches)>1 or (matches and not isinstance(matches[0],kind)):
            raise RuntimeError("Actor conflict: "+label)
        rot = ue.Rotator(yaw=yaw)
        actor=matches[0] if matches else EDITOR.spawn_actor_from_class(kind,xyz(pos),rot)
        actor.set_actor_label(label)
        actor.set_folder_path("Greyline/Homestead")
        actor.set_actor_location_and_rotation(xyz(pos),rot,False,True)
        placed.add(label)
        return actor
    for part in LAYOUT["groups"]:
        name=part["name"]
        actor=place(name,ue.StaticMeshActor,part["pivot"],90)
        comp=actor.static_mesh_component
        comp.set_static_mesh(meshes[name])
        if name in ("HomeFit","HomeDetails"):
            actor.set_editor_property("tags",["DwellingFixtures"])
        comp.set_collision_profile_name("BlockAll" if part["hulls"] else "NoCollision")
        if name.endswith(("Glass","Details")):
            comp.set_editor_property("cast_shadow",False)
        if name.endswith(("Fit","Details","Rack")):
            comp.set_editor_property("ld_max_draw_distance",5200.)
    for l in LAYOUT["lights"]:
        a=place(l["name"],ue.PointLight,l["loc"])
        comp=a.get_component_by_class(ue.PointLightComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        comp.set_editor_property("intensity_units",ue.LightUnits.LUMENS)
        comp.set_editor_property("use_temperature",True)
        comp.set_editor_property("cast_shadows",False)
        for key,v in dict(temperature=l["kelvin"],intensity=l["lumens"],source_radius=9,
                          attenuation_radius=l["radius"],max_draw_distance=4000,
                          max_distance_fade_range=750,volumetric_scattering_intensity=.32).items():
            comp.set_editor_property(key,float(v))
        if l["switched"]:
            a.set_editor_property("tags",["DwellingLamp"])
    for key in ("Display","Bedside"):
        a=place(key,ue.GreylineConsole,LAYOUT["markers"][key])
        a.set_editor_property("residence", key=="Bedside")
    if station.farm_snapshot(station.main_actors())!=original:
        raise RuntimeError("Farm actors changed, refusing to save Main")
    if not ue.EditorLoadingAndSavingUtils.save_map(world,station.MAIN):
        raise RuntimeError("Could not save Main")
    ue.EditorLoadingAndSavingUtils.load_map(station.MAIN)
    saved=station.main_actors()
    if station.farm_snapshot(saved)!=original or not placed.issubset({a.get_actor_label() for a in saved}):
        raise RuntimeError("Main failed reload check")
    ue.log("HOMESTEAD_INSTALLED actors=%d"%len(placed))


if __name__=="__main__":
    install()
