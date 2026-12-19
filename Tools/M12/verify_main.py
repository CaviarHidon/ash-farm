"""Exercise M11/M12 in a rendered editor with Main open and PIE stopped.

ASHFARM_M12_EVIDENCE_DIR overrides Saved/M12. Set ASHFARM_M12_QUIT=1 in a
dedicated editor to exit after writing the report. No map assets are modified.
"""
import json
import math
import os
from pathlib import Path
import shutil
import traceback

import unreal


root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
# Reuse the same start/stop, check, actors and frame helpers as M08 through M10.
harness = (root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig")
exec(harness.split("def exercise():")[0])
output = Path(os.environ.get("ASHFARM_M12_EVIDENCE_DIR", root / "Saved/M12"))
report["screenshots"] = []
report["rejections"] = {}


def subsystem(world, cls):
    return next(s for s in unreal.ObjectIterator(cls) if s.get_outer() == world)


def screenshot(ui, name):
    yield from frames(8)
    output.mkdir(parents=True, exist_ok=True)
    source = project / "Saved/Greyline.png"
    previous = source.stat().st_mtime_ns if source.exists() else None
    ui.command("Capture")
    yield from until(lambda: source.exists() and source.stat().st_mtime_ns != previous
                     and source.stat().st_size > 1024, "capture " + name, 10)
    filename = name + ".png"
    shutil.copyfile(source, output / filename)
    report["screenshots"].append(filename)


def quotes(market):
    return {str(row.get_editor_property("resource_id")): row.get_editor_property("remaining_stock")
            for row in market.get_offers()}


def shelter_site(buildings, beds):
    # Keep the greenhouse outside the shelter for a three-way comparison:
    # greenhouse, nearby uncovered bed and the shelter itself.
    covered = beds[1].get_actor_location()
    for bed in [beds[0], *beds[2:]]:
        center = bed.get_actor_location()
        offsets = ((-640, 0), (640, 0), (0, -690), (0, 690), (-480, -480), (-480, 480))
        if bed.actor_has_tag("ProductionField"):
            offsets = ((-1100, 0), (1100, 0), (0, -940), (0, 940))
        for dx, dy in offsets:
            site = unreal.Vector(center.x + dx, center.y + dy, 0)
            if (math.hypot(site.x - covered.x, site.y - covered.y) > 900
                    and buildings.can_build("Shelter", site)):
                return site, bed
    raise AssertionError("No free space near a plain bed and outside the greenhouse radius")


def exercise():
    check("Main loaded", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world, pc, _, mode = yield from start()
    ui = pc.get_editor_property("terminal")
    state = unreal.GameplayStatics.get_game_state(world)
    ledger = pc.player_state
    warehouse, = actors(world, unreal.AshFarmWarehouse)
    stock = warehouse.get_inventory()
    market = subsystem(world, unreal.TradeSubsystem)
    disaster = subsystem(world, unreal.FarmDisasterSubsystem)
    beds = sorted(actors(world, unreal.PlantBed), key=lambda b: b.get_editor_property("bed_id"))
    pump, = actors(world, unreal.HandPump)
    station, = actors(world, unreal.TradeStation)
    mode.speed(1)
    check("opening balance", ledger.get_balance(), 500)
    initial = quotes(market)
    check("eleven configured Main offers", initial,
          {"Seed_Carrot": 8, "Seed_Cabbage": 6, "Wood": 12, "Water": 20,
           "Maw_Trophy": 0, "Scrap": 0,
           "Crop_Carrot": 0, "Crop_Cabbage": 0, "Crop_Potato": 0, "Crop_Corn": 0, "Crop_Beet": 0})

    # Use the actual terminal commands. Only one bed is harvested, so installing
    # a greenhouse afterwards must not end the session under M09's default rules.
    pc.select_farm_actor(beds[0])
    beds[0].apply_water(50)
    beds[0].set_editor_property("debug_growth_seconds", 10000)
    beds[0].debug_advance_growth()
    ui.command("Collect")
    check("delivered carrots", stock.get_quantity("Crop_Carrot"), 3)
    check("harvest cleared bed", beds[0].get_editor_property("current_plant") is None, True)
    check("station selection", pc.select_farm_actor(station), True)
    check("station opens trade", str(ui.get_page()), "Trade")
    # Exercise the Slate button bindings rather than dispatching the operation directly.
    ui.command("TestClick_Lot3")
    ui.command("TestClick_Sell_Crop_Carrot")
    check("sale / cash, warehouse, station", [ledger.get_balance(), stock.get_quantity("Crop_Carrot"),
                                             quotes(market)["Crop_Carrot"]], [530, 0, 3])
    ui.command("TestClick_Lot1")
    ui.command("TestClick_Buy_Seed_Carrot")
    check("purchase / cash, warehouse, station", [ledger.get_balance(), stock.get_quantity("Seed_Carrot"),
                                                  quotes(market)["Seed_Carrot"]], [518, 3, 7])
    yield from screenshot(ui, "trade")
    ui.command("Close")
    pc.select_farm_actor(beds[0])
    ui.command("Carrot")
    check("replanted same bed", str(beds[0].get_editor_property("current_plant").get_editor_property("crop_row")),
          "Carrot")
    check("seed consumed", stock.get_quantity("Seed_Carrot"), 2)
    check("no artificial harvest score from trading", state.get_editor_property("harvested"), 3)
    ui.command("TestClick_Trade")
    check("HUD opens trade", str(ui.get_page()), "Trade")

    def snapshot():
        return (ledger.get_balance(), stock.get_used_capacity(),
                {key: stock.get_quantity(key) for key in initial}, quotes(market))

    def reject(label, transaction, item, count):
        before = snapshot()
        check(label + " rejected", transaction(item, count), False)
        check(label + " unchanged", snapshot() == before, True)
        message = str(market.get_last_message()).strip()
        check(label + " feedback", bool(message), True)
        report["rejections"][label] = message

    reject("not accepted", market.sell, "Seed_Carrot", 1)
    reject("insufficient produce", market.sell, "Crop_Carrot", 1)
    capacity = stock.get_capacity()
    check("fill warehouse", stock.set_capacity(stock.get_used_capacity()), True)
    reject("full warehouse", market.buy, "Wood", 1)
    stock.set_capacity(capacity)
    money = ledger.get_balance()
    check("withdraw test balance", ledger.try_spend(money), True)
    reject("insufficient funds", market.buy, "Wood", 1)
    check("restore test balance", ledger.add_funds(money), True)
    check("buy remaining seeds", market.buy("Seed_Carrot", 7), True)
    ui.command("Close")
    ui.command("Trade")
    check("same-day reopening is not a refill", quotes(market)["Seed_Carrot"], 0)
    reject("sold out", market.buy, "Seed_Carrot", 1)
    yield from screenshot(ui, "sold-out")
    # Advance the actual M09 clock, not the calendar fields or a manual reset.
    carried = snapshot()[:3]
    day_seconds = mode.get_editor_property("day_seconds")
    mode.set_editor_property("day_seconds", 6.0)
    yield from until(lambda: state.get_editor_property("day") >= 2, "midnight", 20)
    mode.set_editor_property("day_seconds", day_seconds)
    check("second day", state.get_editor_property("day"), 2)
    check("daily restock", quotes(market), initial)
    check("midnight retains warehouse and money", snapshot()[:3] == carried, True)
    check("material purchase", market.buy("Wood", 1), True)
    check("wood purchase paid", [stock.get_quantity("Wood"), ledger.get_balance()], [13, 416])
    ui.command("Close")

    # No shelter yet. The greenhouse alone accounts for the damage difference.
    pc.select_farm_actor(beds[1])
    ui.command("Upgrade")
    check("greenhouse installed", stock.get_quantity("Wood"), 10)
    hp = disaster.get_durability
    check("ordinary bed exposed", disaster.get_damage_multiplier(beds[0], "AcidRain"), 1.0)
    check("greenhouse resists acid", disaster.get_damage_multiplier(beds[1], "AcidRain"), 0.0)
    pump_before = pump.get_durability()
    mode.set_editor_property("day_seconds", 16.0)
    yield from until(lambda: str(disaster.get_active_type()) == "AcidRain", "scheduled acid rain", 24)
    mode.set_editor_property("day_seconds", day_seconds)
    check("exposed bed damaged", hp(beds[0]), 76.0)
    check("protected bed intact", hp(beds[1]), 100.0)
    check("well damage", pump.get_durability(), pump_before - 24.0)
    check("well reports same durability", hp(pump), pump.get_durability())
    ui.command("TestClick_Defense")
    check("defense page", str(ui.get_page()), "Defense")
    yield from screenshot(ui, "acid-rain")
    ui.command("Close")
    mode.speed(0)
    left = disaster.get_minutes_left()
    yield from frames(8)
    check("paused hazard timer", disaster.get_minutes_left(), left)
    mode.speed(1)
    check("overlap refused", disaster.trigger("Sandstorm", 10), False)
    check("no second hit", hp(beds[0]), 76.0)
    pc.select_farm_actor(beds[0])
    ui.command("TestClick_Repair")
    check("manual repair and cost", [hp(beds[0]), stock.get_quantity("Wood")], [100.0, 9])
    ui.command("Repair")
    check("intact repair free of charge", stock.get_quantity("Wood"), 9)
    dispatch = subsystem(world, unreal.FarmDispatch)
    pc.select_farm_actor(beds[2])
    ui.command("Crew")
    ui.command("TestClick_JobRepair")
    check("worker repair queued", dispatch.count(), 1)
    mode.speed(4)
    yield from until(lambda: dispatch.count() == 0, "worker repair", 25)
    mode.speed(1)
    check("worker restored damaged bed", hp(beds[2]), 100.0)
    check("single worker repair payment", stock.get_quantity("Wood"), 8)
    check("successful worker job", state.get_editor_property("jobs"), 1)
    ui.command("Close")
    mode.set_editor_property("day_seconds", 16.0)
    yield from until(lambda: str(disaster.get_active_type()) == "None", "acid rain ends", 15)
    mode.set_editor_property("day_seconds", day_seconds)
    check("acid timer cleared", disaster.get_minutes_left(), 0)
    check("damage persists after weather clears", hp(beds[3]), 76.0)

    buildings = subsystem(world, unreal.FarmBuildingSubsystem)
    site, nearby = shelter_site(buildings, beds)
    shelter = pc.build_at(site, "Shelter")
    check("new shelter ready", hp(shelter), 100.0)
    nearby_before = hp(nearby)
    check("in shelter radius", disaster.get_damage_multiplier(nearby, "Sandstorm"), 0.0)
    check("sandstorm", disaster.trigger("Sandstorm", 20), True)
    check("shelter blocks sand", hp(nearby), nearby_before)
    check("shelter itself damaged", hp(shelter), 82.0)
    check("greenhouse sand reduction", hp(beds[1]), 91.0)
    disaster.end_disaster()
    original_growth = beds[0].get_growth_speed_multiplier()
    exposure = disaster.get_damage_multiplier(beds[0], "Radiation")
    check("radiation", disaster.trigger("Radiation", 40), True)
    check("temporary growth penalty", beds[0].get_plant_environment().get_editor_property(
        "soil_growth_multiplier"), original_growth * (1 - exposure * 0.5))
    ui.command("Defense")
    yield from screenshot(ui, "radiation")
    disaster.end_disaster()
    check("growth penalty removed", beds[0].get_plant_environment().get_editor_property(
        "soil_growth_multiplier"), beds[0].get_growth_speed_multiplier())
    check("still below victory threshold", str(state.get_editor_property("result")), "None")
    check("leave active hazard for teardown", disaster.trigger("AcidRain", 60), True)
    yield from stop()

    world, pc, _, mode = yield from start()
    market = subsystem(world, unreal.TradeSubsystem)
    disaster = subsystem(world, unreal.FarmDisasterSubsystem)
    check("new session offers", quotes(market), initial)
    check("new session account", pc.player_state.get_balance(), 500)
    check("new session hazards", str(disaster.get_active_type()), "None")
    check("new beds intact", [disaster.get_durability(b) for b in actors(world, unreal.PlantBed)], [100.0]*6)
    check("one station after restart", len(actors(world, unreal.TradeStation)), 1)
    ui = pc.get_editor_property("terminal")
    stock = actors(world, unreal.AshFarmWarehouse)[0].get_inventory()
    bed = next(b for b in actors(world, unreal.PlantBed) if b.get_editor_property("bed_id") == 4)
    pump = actors(world, unreal.HandPump)[0]
    tank = pump.get_current_water()
    ui.command("Trade")
    ui.command("TestClick_Buy_Water")
    check("stored can purchased", [stock.get_quantity("Water"), pc.player_state.get_balance()], [1, 496])
    ui.command("Close")
    pc.select_farm_actor(bed)
    bed.apply_water(100)
    ui.command("StoredWater")
    check("full bed rejects water without charge", stock.get_quantity("Water"), 1)
    bed = next(b for b in actors(world, unreal.PlantBed) if b.get_editor_property("bed_id") == 5)
    pc.select_farm_actor(bed)
    before = bed.get_moisture()
    ui.command("TestClick_StoredWater")
    check("stored can consumed once", stock.get_quantity("Water"), 0)
    check("stored can delivered", bed.get_moisture(), before + 25)
    check("pump water stays independent", pump.get_current_water(), tank)
    yield from stop()


def tick(_dt):
    if flow.gi_running:
        return
    try:
        next(flow)
        return
    except StopIteration:
        report["result"] = "PASS"
    except Exception:
        report.update(result="FAIL", error=traceback.format_exc())
        unreal.log_error(report["error"])
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    output.mkdir(parents=True, exist_ok=True)
    (output / "main-pie.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    unreal.log(f"AshFarm M12 Main PIE {report['result']} ({output})")
    if os.environ.get("ASHFARM_M12_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop the current PIE before starting M11/M12 verification")
flow = exercise()
handle = unreal.register_slate_post_tick_callback(tick)
