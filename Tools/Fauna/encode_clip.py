"""Encode the Frontier take, or set ASHFARM_FAUNA_SET to Original, Clans or Ranges."""
from pathlib import Path
import json
import os
import struct
import bpy

root = Path(__file__).resolve().parents[2]
edition = os.environ.get("ASHFARM_FAUNA_SET", "Frontier").casefold()
original = edition == "original"
directory = root / "Saved" / {"original":"FaunaClip", "clans":"ClanClip", "ranges":"RangesClip",
                              "frontier":"FrontierClip"}[edition]
destination = root / "Docs/Fauna" / ("" if original else edition.title())
destination.mkdir(parents=True, exist_ok=True)
rows = json.loads((directory/"frames.json").read_text(encoding="utf8"))
if not rows or [row[0] for row in rows] != list(range(len(rows))):
    raise RuntimeError(f"Incomplete capture in {directory}")
names = [f"{row[0]:04}.png" for row in rows]
sizes = set()
for name in names:
    with (directory/name).open("rb") as source:
        if source.read(8) != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError(f"Invalid captured frame {name}")
        source.seek(16)
        sizes.add(struct.unpack(">II", source.read(8)))
if len(sizes) != 1:
    raise RuntimeError(f"Viewport size changed during capture: {sizes}")
width, height = sizes.pop()
scene = bpy.context.scene
edit = scene.sequence_editor_create()
strip = edit.sequences.new_image("Main",str(directory/names[0]),1,1)
for name in names[1:]:
    strip.elements.append(name)
strip.frame_final_duration = len(rows)
scene.frame_start = 1
scene.frame_end = len(rows)
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.render.resolution_x = width - width % 2
scene.render.resolution_y = height - height % 2
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
if edition in ("clans", "frontier"):
    # PIE is captured offscreen. Re-cue the same WAV files using recorded state transitions.
    calls = {"Challenge":"S_MawWarn", "Bellow":"S_MawRoar", "Resonate":"S_VeilHum"}
    for i, row in enumerate(rows):
        if row[4] not in calls or (i and row[4] == rows[i-1][4]):
            continue
        path = root/"ArtSource/Fauna/Frontier/Calls"/(calls[row[4]] + ".wav")
        # Radiation starts 24 frames before the cut. Include the unrecorded
        # frames spent closing the guide and settling the next camera.
        start = i+1
        if row[4]=="Resonate" and i and row[3]!=rows[i-1][3]:
            skipped = max(0, round((row[2]-rows[i-1][2])*scene.render.fps) - 1)
            start -= 24 + skipped
        sound = edit.sequences.new_sound(row[4],str(path),2+list(calls).index(row[4]),start)
        sound.volume = .62
    scene.render.ffmpeg.audio_codec = "AAC"
    scene.render.ffmpeg.audio_mixrate = 48000
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = str(destination/"Observation.mp4")
bpy.ops.render.render(animation=True)
print("FAUNA_VIDEO", len(rows), width, height)
