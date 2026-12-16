"""One-shot PIE movement probe. Run from editor ExecCmds, never imported by player."""
import math, time, traceback
import unreal as ue
import jy_story as story
from pathlib import Path
def run_probe():
 ed=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
 out=story.home/'GaitProbe.txt'
 out.write_text('Starting PIE\n',encoding='utf-8')
 def log(*args):
  with out.open('a',encoding='utf-8') as f:print(*args,file=f)
 state={'phase':0,'t':None,'peak':0,'input':set(),'start':time.monotonic()}
 phases=[('walk',1.15,True),('stop',.5,False),('tap',.06,True),('gap',.065,False),('run',1.2,True),('turn',.45,True),('release',.6,False)]
 def finish(g):
  ue.unregister_slate_post_tick_callback(cb)
  if g and 'read_motion' in vars(g):
   del g.read_motion
   g.gait.reset()
   g.move.set_editor_property('max_walk_speed',story.WALK)
   g.move.stop_movement_immediately()
   g.p.set_actor_location(story.loc(0,-11.35,1.08),False,True)
   g.pc.set_control_rotation(ue.Rotator(roll=0,pitch=0,yaw=-90))
   g.foot=0
  log('probe detached')
 def probe(dt):
  g=story.game
  try:
   now=time.monotonic()
   if now-state['start']>75 or (g and g.end):
    log('timeout or gameplay exception');finish(g);return
   if not g or not g.played:return
   if state['t'] is None:
    state['t']=now
    g.read_motion=lambda:(state['input'],set())
    log('player',g.p.get_name(),'input',bool(ue.load_asset('/Game/Input/Actions/IA_Move')),bool(ue.load_asset('/Game/Input/IMC_Default')))
   name,duration,held=phases[state['phase']]
   t=now-state['t']
   v=g.p.get_velocity()
   speed=math.hypot(v.x,v.y)
   state['peak']=max(state['peak'],speed)
   if t>=duration:
    log(name,'peak=%.2f final=%.2f cap=%.2f y=%.2f'%(state['peak'],speed,g.move.get_editor_property('max_walk_speed'),g.p.get_actor_location().y))
    state['phase']+=1
    if state['phase']>=len(phases):
     finish(g);return
    state['peak']=0
    state['t']=now;t=0
    name,duration,held=phases[state['phase']]
   state['input']={'W'} if held else set()
   if held:g.p.add_movement_input(ue.Vector(0,-1,0),1.0,True)
   if name=='turn':g.pc.set_control_rotation(ue.Rotator(roll=0,pitch=0,yaw=-90+t*240))
  except Exception:
   log(traceback.format_exc());finish(g)
 cb=ue.register_slate_post_tick_callback(probe)
 if not ed.is_in_play_in_editor():ed.editor_request_begin_play()
run_probe()
