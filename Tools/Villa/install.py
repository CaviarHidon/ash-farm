"""Install the two streaming houses in Main. Requires only cooked-source assets."""
import os,sys,runpy
from pathlib import Path
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
scripts=root/"Tools/M04/Warehouse"
sys.path.insert(0,str(scripts))
import import_station as imp
import ny_maple,ny_villa
from ny_plan import world


def lamp(p,flux,r,k,shadows=False):
    x,y,z=p
    light=ue.ResidenceLamp()
    for name,v in dict(offset=ue.Vector(100*x,-100*y,100*z),lumens=float(flux),
                       radius=100.*r,kelvin=float(k),shadows=shadows).items():
        light.set_editor_property(name,v)
    return light


def maple_lights():
    specs=runpy.run_path(str(root/"Tools/Maple/install.py"))["lights"]()
    for name,(point,power,radius,temp) in specs.items():
        if name in ("Porch","Coach","Rear","PathL","PathR"):
            power*=.21
            temp+=360
        elif name in ("NightstandL","NightstandR","FloorLamp","LinenRail","Range","StudioDesk","Hearth"):
            power*=.29
            temp+=520
        else:
            power*=.195 if name in ("Kitchen","Bath","Vanity","Suite","Lounge","Hall","Pets","Linen") else .24
            temp+=1590
        yield lamp(point,power,radius,temp,name in ("Porch","Lounge","Kitchen","Suite","Table","Studio","Pets","Linen","Vanity"))


def villa_lights():
    f,u=ny_villa.FLOORS
    for pt,flux,r,k in [
        ((-3.1,-1.026,2.6),102,3,3290),((.15,12.91,2.60),66,2.67,3110),
        ((3.21,2.84,f+2.275),155,4.8,4290),((3.97,9.2,f+2.275),137,4.4,4120),
        ((-2.91,3.57,f+2.45),85,3.36,4530),((-.136,7.519,f+2.45),69,3.15,4130),
        ((-3.21,9.22,f+1.89),125,3.94,4390),((.12,6.326,u+2.45),92,3.34,4190),
        ((-2.12,3.17,u+2.55),102,3.33,4080),((2.32,2.97,u+2.53),151,4.42,4380),
        ((3.49,9.06,u+2.07),162,4.21,4350),((-4.30,8.84,u+2.45),91,3.49,4610),
        ((-.854,9.18,u+2.37),81,3.43,4220)]:
        yield lamp(pt,flux,r,k,True)
    for pt,flux,r,k in [
        ((1.47,.62,f+1.18),39,1.94,2810),((5.09,9.2,f+.57),38,2.20,2220),
        ((5.402,10.79,f+1.33),32,1.85,2800),((-2.40,.68,u+.95),36,1.81,2660),
        ((5.39,1.58,u+1.12),21,1.71,2820),((5.39,4.34,u+1.12),21,1.71,2820),
        ((1.14,7.53,u+1.68),31,1.85,2920),((1.14,10.14,u+1.68),31,1.85,2920)]:
        yield lamp(pt,flux,r,k)
    for x in (-4.45,-1.75):yield lamp((x,-7.81,1.19),33,1.75,2880)
    for x in (-4.38,-1.82):yield lamp((x,-4.16,.70),22,1.36,2780)


def place():
    level=ue.EditorLoadingAndSavingUtils.load_map(imp.MAIN)
    editor=ue.get_editor_subsystem(ue.EditorActorSubsystem)
    before=imp.main_actors()
    original=imp.farm_snapshot(before)
    assert original and level
    for name,site,door,lights,count in (("Villa",ny_villa,ny_villa.DOOR,villa_lights,14),
                                         ("Maple",ny_maple,1.65,maple_lights,13)):
        tag="Greyline"+name
        folder="/Game/0_/"+name
        e,n,h=world(site.X,site.Y,site.Z)
        pos=ue.Vector(n,e,h)
        old={a.get_actor_label():a for a in imp.main_actors() if a.actor_has_tag(tag)}
        def actor(key,cls):
            a=old.pop(name+key,None) or editor.spawn_actor_from_class(cls,pos,ue.Rotator(yaw=90))
            a.set_actor_label(name+key)
            a.set_folder_path("Greyline/New York/"+name)
            a.set_editor_property("tags",[tag])
            a.set_actor_location_and_rotation(pos,ue.Rotator(yaw=90),False,True)
            return a
        collision=actor("Collision",ue.StaticMeshActor).static_mesh_component
        collision.set_static_mesh(imp.load(folder+"/SM_"+name+"Collision"))
        collision.set_visibility(False)
        collision.set_collision_profile_name("BlockAll")
        collision.set_editor_property("cast_shadow",False)
        collision.set_editor_property("affect_distance_field_lighting",False)
        holder=actor("Residence",ue.StreetResidence)
        holder.get_editor_property("facade").set_static_mesh(imp.load("/Game/0_/Villa/SM_"+name+"Facade"))
        holder.set_editor_property("entrance",ue.Vector(door*100,0,0))
        assets=sorted(p.split(".")[0] for p in imp.LIB.list_assets(folder,False,False)
                      if p.startswith(folder+"/SM_"+name) and not p.split(".")[0].endswith(("Collision","Facade")))
        assert len(assets)==count,assets
        holder.set_editor_property("details",[imp.load(p) for p in assets])
        holder.set_editor_property("lamps",list(lights()))
        for a in old.values():
            assert name=="Maple" and a.get_actor_label().startswith("Maple")
            editor.destroy_actor(a)
        ue.log("VILLA_PLACED "+name+" "+str((len(assets),len(holder.get_editor_property("lamps")),pos)))
    assert original==imp.farm_snapshot(imp.main_actors())
    assert ue.EditorLoadingAndSavingUtils.save_map(level,imp.MAIN)
    ue.log("VILLA_SAVED")


if __name__=="__main__":
    if os.getenv("VILLA_PARTS"):
        runpy.run_path(str(root/"Tools/Villa/import_parts.py"))["bake"]()
    place()
    os.environ["ASHFARM_EXPEDITION_REPORT"]=str(root/"Saved/Villa/expedition.json")
    runpy.run_path(str(scripts/"verify_expedition.py"))["run"]()
