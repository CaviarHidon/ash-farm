"""Validate Main in a real Simulate session and capture three viewport images.

Launch UE with -ExecCmds="py <this file>" (not -ExecutePythonScript, which
automatically exits). Runtime tests never save the map or vendor assets.
Writes acceptance evidence to Docs/M03; leaves the editor open afterwards.
"""
import json
import math
import pathlib
import time
import traceback
import unreal

root = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
out = root / 'Docs' / 'M03'
images = out / 'Images'
images.mkdir(parents=True, exist_ok=True)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
state = {'phase': 0, 'started': time.monotonic(), 'steps': []}

def plant(bed):
    return bed.get_editor_property('current_plant')

def advance(bed, seconds):
    bed.set_editor_property('debug_growth_seconds', float(seconds))
    bed.debug_advance_growth()

def crop_mesh(bed):
    return next(c for c in bed.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'CropMesh')

def record(label, bed):
    p = plant(bed)
    mesh = crop_mesh(bed)
    asset = mesh.get_editor_property('static_mesh')
    state['steps'].append({
        'step': label, 'bed': bed.get_editor_property('bed_id'),
        'crop': str(p.get_editor_property('crop_row')) if p else None,
        'progress': p.get_progress() if p else None,
        'moisture': bed.get_moisture(),
        'mesh': asset.get_path_name() if asset else None,
        'receipts': state['receiver'].get_editor_property('accepted_batches'),
    })

def screenshot(name):
    path = images / name
    state['capture'] = path
    state['capture_time'] = time.monotonic()
    state['capture_epoch'] = time.time()
    state['capture_task'] = unreal.AutomationLibrary.take_high_res_screenshot(1440, 900, str(path))

def capture_ready():
    return (state['capture'].exists()
            and state['capture'].stat().st_mtime >= state['capture_epoch'] - 1
            and time.monotonic() - state['capture_time'] > 2)

def finish(error=None):
    if error:
        state['result'] = 'FAIL'
        state['error'] = error
        unreal.log_error(error)
    else:
        state['result'] = 'PASS'
        unreal.log('ASHFARM_M03_SIMULATE_PASS')
    report = {k: v for k, v in state.items() if k in ('result', 'error', 'steps', 'reloaded', 'bed_count', 'engine')}
    (out / 'simulate-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    state['phase'] = 99

def tick(dt):
    try:
        if state['phase'] == 99:
            # A local marker lets the verification runner close its own editor.
            if (root.parent / 'AshFarm-work' / 'm03-editor-exit').exists():
                unreal.unregister_slate_post_tick_callback(state['handle'])
                unreal.SystemLibrary.quit_editor()
            return
        if time.monotonic() - state['started'] > 480:
            raise RuntimeError('M03 Simulate validation timed out')
        if state['phase'] == 0:
            unreal.EditorLoadingAndSavingUtils.load_map('/Game/0_/Maps/Main')
            level.editor_play_simulate()
            state['phase'] = 1
        elif state['phase'] == 1 and editor.get_game_world():
            world = editor.get_game_world()
            beds = sorted(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlantBed), key=lambda a: a.get_editor_property('bed_id'))
            receivers = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.M03HarvestReceiver)
            pumps = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.HandPump)
            assert len(beds) == 6 and len(receivers) == 1 and len(pumps) >= 1
            assert unreal.PlantBed.get_total_count() == 6
            assert isinstance(plant(beds[0]), unreal.CarrotPlant)
            assert isinstance(plant(beds[1]), unreal.CabbagePlant)
            assert all(plant(b) is None for b in beds[2:])
            state.update(beds=beds, receiver=receivers[0], pump=pumps[0], bed_count=6, engine=unreal.SystemLibrary.get_engine_version())
            for bed in beds:
                bed.set_actor_tick_enabled(False)
            bed = beds[2]
            assert bed.plant_seed('Carrot')
            original = plant(bed)
            assert not bed.plant_seed('Cabbage') and plant(bed) == original
            assert not bed.harvest(receivers[0])
            bed.set_editor_property('moisture', 0.0)
            advance(bed, 20)
            assert plant(bed).get_progress() == 0
            record('dry_growth_paused', bed)
            assert pumps[0].press_pump() == 30 and pumps[0].press_pump() == 30
            assert pumps[0].water_bed(bed, 25) == 25
            advance(bed, 10)
            assert plant(bed).get_progress() > 0 and bed.get_moisture() < 25
            record('watering_resumed_growth', bed)
            positions = [b.get_actor_location() for b in beds]
            center = unreal.Vector(sum(p.x for p in positions)/6, sum(p.y for p in positions)/6, sum(p.z for p in positions)/6 + 30)
            span = max(max(p.x for p in positions)-min(p.x for p in positions), max(p.y for p in positions)-min(p.y for p in positions), 600)
            distance = span * 0.9
            location = center + unreal.Vector(distance, -distance, distance * 1.1)
            delta = center - location
            rotation = unreal.Rotator(pitch=math.degrees(math.atan2(delta.z, math.hypot(delta.x, delta.y))), yaw=math.degrees(math.atan2(delta.y, delta.x)), roll=0)
            unreal.EditorLevelLibrary.set_level_viewport_camera_info(location, rotation)
            level.editor_set_game_view(True)
            state['phase'] = 2
            state['wait_until'] = time.monotonic() + 8
        elif state['phase'] == 2 and time.monotonic() >= state['wait_until']:
            screenshot('01_seedlings.png')
            state['phase'] = 3
        elif state['phase'] == 3 and capture_ready():
            bed, other = state['beds'][2:4]
            bed.set_editor_property('moisture', 100.0)
            advance(bed, 10000)
            assert plant(bed).is_mature()
            assert crop_mesh(bed).get_editor_property('static_mesh').get_name() == 'SM_Prop_Carrot_01_L'
            assert other.plant_seed('Cabbage')
            other.set_editor_property('moisture', 100.0)
            advance(other, 10000)
            assert plant(other).is_mature()
            assert crop_mesh(other).get_editor_property('static_mesh').get_name() == 'SM_Prop_Cabbage_01_L'
            record('carrot_mature', bed)
            record('cabbage_mature', other)
            screenshot('02_mature_crops.png')
            state['phase'] = 4
        elif state['phase'] == 4 and capture_ready():
            bed = state['beds'][2]
            receiver = state['receiver']
            original = plant(bed)
            assert not bed.harvest(None)
            receiver.set_editor_property('accept_harvest', False)
            assert not bed.harvest(receiver) and plant(bed) == original and original.is_mature()
            assert receiver.get_editor_property('accepted_batches') == 0
            record('delivery_rejected_crop_retained', bed)
            receiver.set_editor_property('accept_harvest', True)
            assert bed.harvest(receiver) and plant(bed) is None
            assert crop_mesh(bed).get_editor_property('static_mesh') is None
            yield_ = receiver.get_editor_property('last_accepted_yield')
            assert str(yield_.item_id) == 'Crop_Carrot' and yield_.amount == 3
            record('carrot_delivered_bed_cleared', bed)
            assert not bed.harvest(receiver) and receiver.get_editor_property('accepted_batches') == 1
            assert not bed.plant_seed('UnknownCultivar') and plant(bed) is None
            assert bed.plant_seed('Cabbage') and plant(bed).get_progress() == 0
            bed.set_editor_property('moisture', 100.0)
            advance(bed, 10000)
            assert bed.harvest(receiver)
            yield_ = receiver.get_editor_property('last_accepted_yield')
            assert str(yield_.item_id) == 'Crop_Cabbage' and yield_.amount == 2
            assert receiver.get_editor_property('accepted_batches') == 2
            record('same_bed_cabbage_cycle_delivered', bed)
            screenshot('03_harvested_bed.png')
            state['phase'] = 5
        elif state['phase'] == 5 and capture_ready():
            level.editor_request_end_play()
            state['phase'] = 6
        elif state['phase'] == 6 and not level.is_in_play_in_editor():
            assert unreal.PlantBed.get_total_count() == 0
            world = unreal.EditorLoadingAndSavingUtils.load_map('/Game/0_/Maps/Main')
            assert world
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            beds = [a for a in actors if isinstance(a, unreal.PlantBed)]
            assert len(beds) == 6 and all(plant(b) is None for b in beds)
            assert all(b.get_editor_property('plant_config_table') for b in beds)
            receiver = next(a for a in actors if isinstance(a, unreal.M03HarvestReceiver))
            assert receiver.get_editor_property('accepted_batches') == 0
            state['reloaded'] = True
            finish()
    except Exception:
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
        finish(traceback.format_exc())

state['handle'] = unreal.register_slate_post_tick_callback(tick)
