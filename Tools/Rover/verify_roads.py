"""Main PIE rover regression. Run standalone or as the Roads integration suite."""
from pathlib import Path
import math
import sys
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root/"Tools/M07/verify_main.py").read_text(encoding="utf-8-sig").split("def exercise():")[0])
output = Path(os.environ.get("ASHFARM_ROADS_OUTPUT",root/"Saved/Roads"))
output.mkdir(exist_ok=True,parents=True)
report["routes"] = {}


def routes():
    # Coordinates in this generator are author XYZ cm. Swap XY once in run_leg.
    sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
    try:
        import ny_plan as plan
    finally:
        sys.path.pop(0)
    def street(p):
        return plan.world(*plan.metres(p))
    for label,a,b in [
        ("South gate road",(13,-12),(14,-12)),
        ("Brooklyn",(14,-12),(14,3)),
        ("Downtown",(7,3),(2,3)),
        ("Midtown to Harlem",(2,20),(2,31)),
        ("Queens JFK",(14,4),(30,4)),
        ("Bronx",(6,38),(15,38)),
        ("Broadway",plan.BROADWAY[0],plan.BROADWAY[-1]),
    ]:
        yield label,street(a),street(b)
    for name,(a,b,_) in plan.BRIDGES.items():
        yield "Bridge "+name,street(a),street(b)
    for name,(a,b) in plan.TUNNELS.items():
        yield "Tunnel "+name,street(a),street(b)
    # From the south gate cross street, through South Yard and down all
    # 93.2 m of the 04 approach. Reverse the same continuous run uphill.
    top,bottom = street((14,-12)),plan.APPROACH[0]
    yield "04 down",top,bottom
    yield "04 up",bottom,top
    # Measured starting elevation on the graded basin terrain, not basin.height.
    # Include the undulating 04 trail and the broken, crowned, old highway.
    yield "Basin 04 trail",plan.basin_world(-5630,3440,104),plan.basin_world(-12010,3300,386)
    yield "Basin highway",plan.basin_world(-4000,-5000,-34),plan.basin_world(-4000,3450,11)
    # Cross the four gates under the Regent. The plinth stands on sloping terrain.
    yield "Regent W-E",plan.basin_world(-1871,291,-1),plan.basin_world(2529,291,-9)
    yield "Regent S-N",plan.basin_world(329,-1909,-120),plan.basin_world(329,2491,80)


def run_leg(pc,car,name,first,last):
    a,b = (unreal.Vector(y,x,z) for x,y,z in (first,last))
    dx,dy = b.x-a.x,b.y-a.y
    length = math.hypot(dx,dy)
    ux,uy = dx/length,dy/length
    yaw = math.degrees(math.atan2(dy,dx))
    # Only reset the fixture between independent road segments. Within a leg
    # every centimetre comes from the same swept Drive() as keyboard driving.
    car.set_actor_location_and_rotation(a,unreal.Rotator(yaw=yaw,pitch=0.,roll=0.),False,True)
    p = a
    braking = False
    low = high = a.z
    peak = cross = 0.
    dt = .08
    for _ in range(math.ceil((length / 1100. + 10.) / dt)):
        speed = pc.get_rover_speed_kmh()/.036
        remaining = (b.x-p.x)*ux+(b.y-p.y)*uy
        braking |= remaining <= speed*speed/(2*1550.)+speed*dt
        car.drive(dt,0. if braking else 1.,0.,braking)
        p = car.get_actor_location()
        cross = max(cross,abs((p.x-a.x)*uy-(p.y-a.y)*ux))
        low,high = min(low,p.z),max(high,p.z)
        peak = max(peak,pc.get_rover_speed_kmh())
        if pc.get_rover_speed_kmh()==0.:
            break
    error = math.hypot(p.x-b.x,p.y-b.y)
    ok = error<180. and abs(p.z-b.z)<45. and cross<25. and peak>12. and not pc.get_rover_speed_kmh()
    if name.startswith("Tunnel "):
        ok &= -710.<low<-630.
    if name.startswith("04 "):
        ok &= high-low>9250.
    report["routes"][name] = {
        "passed":ok,"length_xy_m":round(length/100,2),"end_cm":[round(p.x),round(p.y),round(p.z)],
        "remaining_cm":round(error,1),"side_error_cm":round(cross,1),
        "z_range_cm":[round(low),round(high)],"peak_kmh":round(peak,1)}
    unreal.log("ROAD_06 "+name+" "+str(report["routes"][name]))
    return ok


def exercise():
    check("map",editor.get_editor_world().get_path_name(),"/Game/0_/Maps/Main.Main")
    world,pc,hud,mode = yield from start()
    unreal.GameplayStatics.set_global_time_dilation(world,1.)
    pawn = unreal.GameplayStatics.get_player_pawn(world,0)
    car = pc.get_rover()
    origin = car.get_actor_location()
    player = origin + unreal.Vector(0,200 if origin.x>0 else -200,127)
    pawn.set_actor_location(player,False,True)
    # A teleported walking capsule can still report its previous floor until
    # CharacterMovement ticks. The staging position is 30 cm above the apron.
    yield from frames(3)
    yield from until(lambda:pc.can_enter_rover(),"driver can board",12)
    yield from input_action(pc,"FarmRover")
    check("board in farm",pc.is_driving(),True)
    failed = []
    for name,first,last in routes():
        ok = run_leg(pc,car,name,first,last)
        if not ok:
            failed.append(name)
            for _ in range(7):
                car.drive(.2,0.,0.,True)
        elif name in ("04 down","Bridge Brooklyn","Tunnel Battery","Basin highway"):
            delta = pawn.get_actor_location() - car.get_actor_location()
            check(name+" driver follows",delta.length()<120.,True)
            pc.toggle_rover()
            check(name+" exits",pc.is_driving(),False)
            yield from frames(5)
            check(name+" stable landing",pc.can_enter_rover(),True)
            pc.toggle_rover()
            check(name+" boards",pc.is_driving(),True)
        yield
    check("all road segments",failed,[])
    yield from stop()


def tick(_dt):
    if flow.gi_running:
        return
    try:
        next(flow)
        return
    except StopIteration:
        report["result"]="PASS"
    except Exception:
        report.update(result="FAIL",error=traceback.format_exc())
        unreal.log_error(report["error"])
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    (output/"main-pie.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    unreal.log("ROADS_PIE "+report["result"])
    if os.environ.get("ASHFARM_ROADS_QUIT")=="1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop PIE before running")
flow = exercise()
handle = unreal.register_slate_post_tick_callback(tick)
