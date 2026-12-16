import sys,unreal as ue
from pathlib import Path
scripts=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()))/'Python'
if str(scripts) not in sys.path:sys.path.insert(0,str(scripts))
import jy_story
handle=jy_story.handle
def begin_play():
 ed=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
 if not ed.is_in_play_in_editor():ed.editor_request_begin_play()
begin_play()
