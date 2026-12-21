"""Probe both shells, lamps and async requests in the actual game world."""
import time
import json
import unreal as ue


def run(game,homes,pawn,move,output):
    checks=[]
    move.stop_movement_immediately()
    move.set_movement_mode(ue.MovementMode.MOVE_FLYING)
    for name,home in homes.items():
        door=home.get_actor_location()+ue.Vector(0,home.get_editor_property("entrance").x,0)
        for distance in (48,36.4,35.6,30.4,29.6,30.4,29.6,38.6,39.4):
            pawn.set_actor_location(door+ue.Vector(-100*distance,0,420),False,True)
            near=distance<=30
            requested=distance<=36 or distance==38.6
            since=time.monotonic()
            for i in range(1800):
                yield
                if i<8:continue
                if home.details_visible()==near and home.has_detail_request()==requested:break
                if time.monotonic()-since>30:break
            meshes=home.get_components_by_class(ue.StaticMeshComponent)
            lamps=home.get_components_by_class(ue.PointLightComponent)
            facade=home.get_editor_property("facade")
            active=home.details_visible()
            actual=round((door.x-pawn.get_actor_location().x)*.01,3)
            ok=(abs(actual-distance)<.1 and active==near and facade.is_visible()!=near
                and home.has_detail_request()==requested
                and len(meshes)-1==(len(home.get_editor_property("details")) if near else 0)
                and len(lamps)==(len(home.get_editor_property("lamps")) if near else 0)
                and all(c.is_visible() for c in meshes if c!=facade))
            checks.append(dict(home=name,distance=actual,detail=active,proxy=facade.is_visible(),
                               requested=home.has_detail_request(),meshes=len(meshes)-1,lamps=len(lamps),ok=ok))
            ue.log("VILLA_DISTANCE "+str(checks[-1]))
            (output/"streaming.json").write_text(json.dumps(checks,indent=2))
            assert ok,checks[-1]
