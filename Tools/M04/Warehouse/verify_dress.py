"""Run in a dedicated rendered Main editor. Set ASHFARM_DRESS_PASS=Before for a control."""
import os
from pathlib import Path
import sys
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
scripts = root/"Tools/M04/Warehouse"
look = (scripts/"verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
stage = os.getenv("ASHFARM_DRESS_PASS", "After")
output = root/"Saved/StreetDress"/stage


def exercise():
    sys.path.insert(0, str(scripts))
    try:
        from city_kit import HEADER, OUTPUT, ny_plan, ue
        from ny_views import RESIDENTIAL, INTERIORS, EXTERIORS
        from street_views import GROUPS
        views = {**RESIDENTIAL, **INTERIORS, **EXTERIORS}
        for group in GROUPS.values():
            views.update(group)
        views.update(FarmCourt=((646,-417,19),(612,-373,4)))
        for module in ("dress_facades","dress_buildings","dress_roads","dress_fixtures"):
            views.update(__import__(module).VIEWS)
    finally:
        sys.path.pop(0)
    output.mkdir(parents=True, exist_ok=True)
    check("Main", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world, pc, _, mode = yield from start()
    state = unreal.GameplayStatics.get_game_state(world)
    mode.speed(1)
    yield from until(lambda: state.get_editor_property("minute")>=361,"opening",90)
    check("six farm plots",len(actors(world,unreal.PlantBed)),6)
    sun, = [a.root_component for a in actors(world,unreal.DirectionalLight)
            if a.root_component.get_editor_property("atmosphere_sun_light_index")==0]
    owner, = unreal.GameplayStatics.get_all_actors_with_tag(world,"FarmStreetworks")
    parts = [m for m in owner.get_components_by_class(unreal.InstancedStaticMeshComponent)
             if not m.component_has_tag("FarmGlazing")]
    with OUTPUT.open("rb") as f:
        _, batches, count, panes = HEADER.unpack(f.read(HEADER.size))
    check("instances",sum(m.get_instance_count() for m in parts),count)
    check("batches",len(parts),batches)
    trade = [m for m in parts if m.static_mesh.get_name().startswith("SM_Trade")]
    counts=report["models"]={}
    for m in trade:
        key=m.static_mesh.get_name()
        counts[key]=counts.get(key,0)+m.get_instance_count()
    if stage!="Before":
        blocks=unreal.GameplayStatics.get_all_actors_with_tag(world,"GreylineTradeBlock")
        lamps=unreal.GameplayStatics.get_all_actors_with_tag(world,"GreylineTradeLight")
        check("shop threshold lights",len(lamps),20)
        check("valley actors",len(blocks),39)
        check("building collision",all(a.static_mesh_component.get_collision_enabled()!=unreal.CollisionEnabled.NO_COLLISION
                                        for a in blocks),True)
        for a in blocks:
            key=a.static_mesh_component.static_mesh.get_name()
            counts[key]=counts.get(key,0)+1
        for group in ("Road","Fixture","Block","Facade"):
            check(group+" in Main",any(n.startswith("SM_Trade"+group) for n in counts),True)
        rendered=trade+[a.static_mesh_component for a in blocks]
        check("materials",all(m.get_material(i) and m.get_material(i).get_name().startswith("M_Trade")
                              for m in rendered for i in range(m.get_num_materials())),True)
        check("source materials",all(a.static_mesh_component.get_material(i).get_name().startswith("M_TradeBlock")
              for a in blocks for i in range(a.static_mesh_component.get_num_materials())),True)
    yield from input_action(pc,"FarmFirstPersonView")
    pc.get_editor_property("terminal").set_visibility(unreal.SlateVisibility.COLLAPSED)
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    pawn.get_component_by_class(unreal.CharacterMovementComponent).set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    def pos(p):
        return unreal.Vector(*ue(ny_plan.world(*p)))
    targets = [(n,n,714) for n in ("NorthStreet","CityShopRow","Row","NorthCorner","Approach",
               "Junction","MachineRoof","Sidewalk","Grate","FarmCourt","Gatehouse","CityBendStreet")]
    targets += [("Dawn","NorthStreet",376), ("Dusk","NorthStreet",1055), ("Night","NorthStreet",1280),
                ("Storm","NorthStreet",716)]
    if stage!="Before":
        targets += [(n,n,839) for n in views if n.startswith("Trade") and n!="TradeAerial"]
        targets += [("ShopNight","TradeShops",1250),("ValleySunset","TradeValley",1045)]
    for name,view,minute in targets:
        eye,aim=views[view]
        p=pos(eye)
        pawn.set_actor_location(p-unreal.Vector(0,0,68),False,True)
        boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(p,pos(aim)),False,True)
        state.set_editor_property("minute",minute)
        if name=="Storm":
            disaster=next(s for s in unreal.ObjectIterator(unreal.FarmDisasterSubsystem) if s.get_outer()==world)
            check("storm started",disaster.trigger("Sandstorm",120),True)
        yield from frames(42)
        report["lighting"][name]=dict(minute=state.get_editor_property("minute"),
            sun=sun.get_editor_property("intensity"), angle=sun.get_editor_property("light_source_angle"))
        pc.get_editor_property("terminal").command("Capture")
        (root/"Saved/Greyline.png").replace(output/(name+".png"))
        unreal.log("DRESS_CAPTURE "+name)
        report["screenshots"].append(name)
        if name=="Storm":
            disaster.end_disaster()
    yield from stop()
    # StaticMeshEditorSubsystem refuses mesh data access while PIE is active.
    if stage!="Before":
        sm=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        manifest=json.loads((root/"ArtSource/Greyline/StreetDress/dress.json").read_text(encoding="utf8"))
        report["uv_channels"]={g["name"]:sm.get_num_uv_channels(
            unreal.EditorAssetLibrary.load_asset("/Game/0_/Streetworks/SM_"+g["name"]),0)
            for g in manifest["groups"] if g["name"].startswith("TradeBlock")}
        check("weathering UV",min(report["uv_channels"].values())>=2,True)


exec(look[look.index("def tick(_dt):"):])
