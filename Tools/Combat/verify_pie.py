"""Rendered PIE vertical-slice check. Never saves Main; quits only in dedicated editor."""
import json, os, traceback
from pathlib import Path
import unreal

root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
look=(root/'Tools/M04/Warehouse/verify_look.py').read_text(encoding='utf-8-sig')
exec(look.split('\ndef exercise():')[0])
out=root/'Saved/Combat'
report={'checks':{},'result':'RUNNING'}

def ok(label,value):
    report['checks'][label]=value
    if not value: raise AssertionError(label)

def exercise():
    out.mkdir(parents=True,exist_ok=True)
    world,pc,_,mode=yield from start()
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    ok('game pawn',pawn is not None)
    yield from input_action(pc,'FarmExploreView')
    caches=[a for a in actors(world,unreal.ExpeditionCache) if a.get_actor_label().startswith('CombatCache_')]
    ok('two expedition caches',len(caches)>=2)
    cache=next(a for a in caches if 'CityWestSupply' in a.get_actor_label())
    pawn.set_actor_location(cache.get_actor_location()+unreal.Vector(-120,0,68),False,True)
    yield from frames(8)
    ok('select cache',pc.select_farm_actor(cache))
    ok('collect city cache',pc.interact_with_selected())
    kit=pc.get_expedition_loadout()
    ok('pawn loadout',kit is not None)
    ok('rifle equipped',kit.has_rifle())
    ok('city ammo loaded',kit.get_ammo()>=30)
    ok('water in pack',kit.get_carry_quantity('Water')==5)
    ok('wood in pack',kit.get_carry_quantity('Wood')==4)
    ok('carrot seeds in pack',kit.get_carry_quantity('Seed_Carrot')==2)

    population=actors(world,unreal.BasinPopulation)[0]
    ok('maw preview',population.preview_families([11]))
    maw=next((a for a in actors(world,unreal.BasinAnimal) if a.get_species()=='Maw' and a.is_leader()),None)
    ok('maw leader spawned',maw is not None)
    pawn.set_actor_location(maw.get_actor_location()-unreal.Vector(620,0,0)+unreal.Vector(0,0,68),False,True)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(pawn.get_actor_location()+unreal.Vector(0,0,68),maw.get_actor_location()+unreal.Vector(0,0,110)),False,True)
    yield from frames(10)
    initial=maw.get_combat_health()
    for _ in range(16):
        pc.fire_expedition_rifle()
        yield from frames(4)
    ok('maw took rifle damage',maw.get_combat_health()<initial or maw.is_defeated())
    for _ in range(20):
        if maw.is_defeated(): break
        pc.fire_expedition_rifle(); yield from frames(4)
    ok('maw defeated',maw.is_defeated() or not maw.is_valid())
    trophies=[a for a in actors(world,unreal.ExpeditionCache) if a.get_actor_label().startswith('Maw_Trophy_')]
    ok('one trophy cache',len(trophies)==1)
    trophy=trophies[0]
    if trophy.is_valid():
        pawn.set_actor_location(trophy.get_actor_location()+unreal.Vector(-120,0,68),False,True)
        yield from frames(8)
        pc.select_farm_actor(trophy); pc.interact_with_selected(); yield from frames(2)
    ok('trophy in pack',kit.get_carry_quantity('Maw_Trophy')==1)
    warehouses=actors(world,unreal.AshFarmWarehouse)
    ok('warehouse exists',len(warehouses)>0)
    warehouse=warehouses[0]
    pawn.set_actor_location(warehouse.get_actor_location()+unreal.Vector(280,0,68),False,True)
    yield from frames(8)
    pc.select_farm_actor(warehouse); pc.interact_with_selected(); yield from frames(2)
    stock=unreal.GameplayStatics.get_game_instance(world).get_subsystem(unreal.AshFarmInventorySubsystem)
    ok('trophy deposited',stock.get_quantity('Maw_Trophy')==1)
    ok('pack trophy cleared',kit.get_carry_quantity('Maw_Trophy')==0)
    report['result']='PASS'
    yield from stop()

exec(look[look.index('def tick(_dt):'):])
