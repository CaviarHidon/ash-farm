"""Turn UE's numbered viewport frames into a silent H.264 preview using Blender 4.3."""
from pathlib import Path
import json
import struct
import bpy

root = Path(__file__).resolve().parents[2]
directory = root / "Saved/FaunaClip"
rows = json.loads((directory/"frames.json").read_text(encoding="utf8"))
names = [f"{row[0]:04}.png" for row in rows]
with (directory/names[0]).open("rb") as source:
    source.seek(16)
    width, height = struct.unpack(">II", source.read(8))
scene = bpy.context.scene
edit = scene.sequence_editor_create()
strip = edit.sequences.new_image("Main",str(directory/names[0]),1,1)
for name in names[1:]:
    assert (directory/name).is_file()
    strip.elements.append(name)
strip.frame_final_duration = len(rows)
scene.frame_start = 1
scene.frame_end = len(rows)
scene.render.fps = 24
scene.render.resolution_x = width - width % 2
scene.render.resolution_y = height - height % 2
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = str(root/"Docs/Fauna/Observation.mp4")
bpy.ops.render.render(animation=True)
print("FAUNA_VIDEO", len(rows), width, height)
