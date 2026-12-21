"""Launch the dry valley and street tour in Main with PIE stopped."""
from pathlib import Path
import unreal

path=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/"Tools/M04/Warehouse/preview_rooms.py"
exec(compile(path.read_text(encoding="utf-8-sig"),str(path),"exec"),
     {"__name__":"__main__","__file__":str(path),"dress_tour":True})
