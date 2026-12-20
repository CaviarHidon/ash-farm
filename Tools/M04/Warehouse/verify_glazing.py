"""Exercise per-pane hits, streaming and the player's actual H binding in rendered Main PIE."""
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
look = (root / "Tools/M04/Warehouse/verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
output = root / "Saved/Glazing"


def exercise():
    output.mkdir(parents=True, exist_ok=True)
    world, pc, _, mode = yield from start()
    mode.speed(1)
    state = unreal.GameplayStatics.get_game_state(world)
    yield from until(lambda: state.get_editor_property("minute") >= 361, "opening")
    yield from frames(30)
    state.set_editor_property("minute", 695)
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    boom = pawn.get_component_by_class(unreal.SpringArmComponent)
    windows = next(s for s in unreal.ObjectIterator(unreal.FarmWindowSystem) if s.get_outer() == world)
    check("clean session", windows.broken_count(), 0)
    yield from input_action(pc, "FarmStrikeWindow")
    check("no damage in overhead mode", windows.broken_count(), 0)
    yield from input_action(pc, "FarmFirstPersonView")
    check("first person", pc.is_first_person(), True)
    pawn.get_component_by_class(unreal.CharacterMovementComponent).set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    ui = pc.get_editor_property("terminal")
    ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
    vec = unreal.Vector
    failures = []

    def expect(label, actual, expected=True):
        unreal.log(f"GLAZING_CHECK {label} {actual} expected {expected}")
        try:
            check(label, actual, expected)
        except AssertionError:
            failures.append(label)

    def pose(eye, aim):
        p = vec(*eye)
        pawn.set_actor_location(p - vec(0, 0, 68), False, True)
        boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(p, vec(*aim)), False, True)
        yield from frames(35)

    def photo(name):
        yield from frames(2)
        ui.command("Capture")
        (root / "Saved/Greyline.png").replace(output / (name + ".png"))
        report["screenshots"].append(name)

    def probe(center):
        p = vec(*center)
        return windows.strike(p - vec(14, 14, 0), p + vec(14, 14, 0), pawn, True)

    def blocks_pawn(center):
        p = vec(*center)
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world, p-vec(14,0,0), p+vec(14,0,0), "Pawn", False, [pawn], unreal.DrawDebugTrace.NONE, False)
        return bool(hit and hit.to_dict()["blocking_hit"])

    def smash(name, eye, aim, adjacent):
        yield from pose(eye, aim)
        if name == "House":
            ui.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
            yield from frames(8)
            yield from photo("Prompt")
            ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
            expect("intact pane blocks Pawn", blocks_pawn(aim))
        yield from photo(name + "Intact")
        before = windows.broken_count()
        expect(name + " center", probe(aim))
        yield from input_action(pc, "FarmStrikeWindow")
        yield from photo(name + "Impact")
        expect(name + " one hit", windows.broken_count(), before + 1)
        expect(name + " gone", probe(aim), False)
        expect(name + " neighbor", probe(adjacent))
        if name == "House":
            expect("missing pane no longer blocks Pawn", blocks_pawn(aim), False)
            expect("neighbor still blocks Pawn", blocks_pawn(adjacent))
        yield from frames(75)
        yield from photo(name + "Broken")

    home = (-2929, 2803, 154.5)
    yield from smash("House", (-3170, 2775, 168), home, (-2929, 2864.33, 154.5))
    for label, center in [
        ("greenhouse", (-5890, -3111, 216.25)), ("gallery", (2818, -1276, 415.5)),
        ("command", (3126, 2564, 1684)), ("archive", (3080, -299.5, 747)),
        ("mill", (3205, 1157.5, 223)), ("lab", (-7255, 2882.5, 142.5)),
    ]:
        expect(label, probe(center))
    yield from pose((-6330, -3370, 185), (-5890, -3111, 216.25))
    yield from photo("Greenhouse")
    station = actors(world, unreal.AshFarmWarehouse)[0]
    shell = next(c for c in station.get_components_by_class(unreal.StaticMeshComponent)
                 if c.component_has_tag("Shell"))
    def station_point(x, y, z):
        p = unreal.MathLibrary.transform_location(shell.get_world_transform(), vec(x, y, z))
        return p.x, p.y, p.z

    shell_pane = station_point(-894, 294, 322.25)
    expect("warehouse", probe(shell_pane))
    yield from pose(station_point(1220, -395, 335), station_point(894, -290.5, 328))
    yield from photo("StationGlass")
    # Each legacy warehouse door or partition has an enclosing movement blocker.
    import struct
    stream = (root / "Content/0_/Glazing/Windows.bin").read_bytes()
    tags = ("Shell","Roof","PeopleDoor","DispatchWindows","SeedRoomEnvelope","SeedRoomDoor","SeedServiceDoor")
    parts = {t: next(c for c in station.get_components_by_class(unreal.StaticMeshComponent)
                     if c.component_has_tag(t)) for t in tags}
    for x,y,z,a,b,c,d,e,f,kind,n,m,style in struct.iter_unpack("<9f4B", stream[8:]):
        if kind < 16:
            continue
        tag = tags[kind-16]
        transform = parts[tag].get_world_transform()
        for i in range(n):
            u = (i+.5)/n-.5
            v = vec(x+u*a, y+u*b, z)
            normal = vec(0, 19, 0) if abs(a)>abs(b) else vec(19, 0, 0)
            start_pt, end_pt = [unreal.MathLibrary.transform_location(transform, p)
                                for p in (v-normal, v+normal)]
            # The gridded inspection light sits on the outside of a solid
            # door leaf. The inside ray must stop at the panel behind it.
            if tag == "PeopleDoor":
                expect("inspection light backing", windows.strike(start_pt, end_pt, pawn, True), False)
                start_pt, end_pt = end_pt, start_pt
            expect(f"{tag} {v}", windows.strike(start_pt, end_pt, pawn, True))
    city = (6992.2, -3066.65, 562)
    other = (6992.2, -2914.55, 562)
    yield from smash("City", (6690, -3090, 541), city, other)
    expect("wall occludes", windows.strike(vec(6750, -2914.55, 0), vec(6994, -2914.55, 566), pawn, True), False)
    yield from pose((6760, -3680, 164), (7016.9, -3722.5, 170))
    yield from photo("ShopGlass")
    expect("shop", probe((7016.9, -3722.5, 178.5)))
    yield from pose((6830, -3190, 182), (7010, -3325, 202))
    yield from photo("BrickDetail")
    yield from smash("Empire", (86791.4, -41326, 173.8), (87061.4, -41229, 186), (87061.4, -41344, 186))
    expect("distant sector released", probe(other), False)
    yield from pose((78143, 8942, 1100), (79683, 8744, 1090))
    yield from photo("CityGables")
    yield from pose((169753, -39776, 1400), (170869, -39984, 1170))
    yield from photo("CityDormers")
    yield from smash("Attic", (172563, -40527, 1160),
                     (172339.5, -40501.4, 1087.2), (172335.5, -40440.4, 1087.2))
    roof = (-71344, 19916, -9975.5)
    sky = (-71344, 20042, -9703)
    yield from pose(sky, roof)
    yield from photo("Clerestory")
    expect("clerestory", windows.strike(vec(*sky), vec(*roof) + vec(0, -5, -12), pawn, True))
    for name, eye, aim in [
        ("EndTower", (-87104.8,-3708.9,-7108.4), (-86806.4,-3740.4,-7108.4)),
        ("ServiceBay", (-69990,28741,-10054.3), (-69990,28441,-10054.3)),
        ("Fanlight", (-76549.1,-8065.6,-9622.4), (-76587.2,-8363.2,-9622.4)),
    ]:
        yield from pose(eye, aim)
        yield from photo(name)
        expect(name, windows.strike(vec(*eye), vec(*aim)+(vec(*aim)-vec(*eye))*.056, pawn, True))
    yield from pose((6660, -3090, 471), city)
    expect("still gone on return", probe(city), False)
    expect("reloaded neighbor", probe(other))
    expect("farm damage persists", probe(home), False)
    expect("previews cause no damage", windows.broken_count(), 4)

    # Every added shelter light is a separate solid pane. Sample all centres
    # with a short perpendicular ray, including shattered gaps in the roofs.
    import math
    stream = (root / "Content/0_/Streetworks/Districts.bin").read_bytes()
    magic, _, _, n = struct.unpack_from("<4sIII", stream)
    check("street schedule", magic.decode(), "AFS2")
    check("street glass present", n > 0, True)
    lights = list(struct.iter_unpack("<9f", stream[-36*n:]))

    def ray(row, collision=False):
        x,y,z,a,b,c,d,e,f = row
        p = vec(x,y,z)
        normal = (b*f-c*e, c*d-a*f, a*e-b*d)
        step = vec(*normal)*(12/math.hypot(*normal))
        if not collision:
            return windows.strike(p-step, p+step, pawn, True)
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,p-step,p+step,"Pawn",False,[pawn],unreal.DrawDebugTrace.NONE,False)
        return bool(hit and hit.to_dict()["blocking_hit"])

    expect("all added panes hittable",sum(ray(q) for q in lights),n)
    expect("all added panes initially block",sum(ray(q,True) for q in lights),n)
    # Keep a four-pane sample on one shelter. Switch camera sides to avoid
    # hitting the intact rear wall when targeting an overhead light.
    for rear in lights:
        if rear[8]<213.4:
            continue
        near=[q for q in lights if math.dist(rear[:3],q[:3])<460]
        backs=[q for q in near if q[8]>213.4]
        side=[q for q in near if 1<q[8]<213.4]
        tops=[q for q in near if q[8]==0]
        if len(backs)>=2 and tops and side:
            break
    else:
        raise AssertionError("No complete shelter section")
    for name,q in (("BusBack",backs[0]),("BusEnd",side[0]),("BusTop",tops[0])):
        x,y,z,a,b,c,*_ = q
        k = 176/math.hypot(a,b)
        eye = (x+49,y+68,z+143) if name=="BusTop" else (x-b*k,y+a*k,z+27)
        yield from pose(eye,(x,y,z))
        yield from photo(name+"Intact")
        before = windows.broken_count()
        yield from input_action(pc,"FarmStrikeWindow")
        yield from photo(name+"Impact")
        expect(name+" single hit",windows.broken_count(),before+1)
        expect(name+" gone",ray(q),False)
        expect(name+" open",ray(q,True),False)
        expect(name+" adjacent",ray(backs[-1]) and ray(backs[-1],True))
        yield from frames(72)
        yield from photo(name+"Broken")
    expect("all unbroken street lights retained",sum(ray(q) for q in lights),n-3)
    yield from stop()
    check("all probes", failures, [])


exec(look[look.index("def tick(_dt):"):])
