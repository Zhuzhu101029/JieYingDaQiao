import unreal as u, math,time,traceback
import jy_story as s
def walk():
 g=s.game
 assert g and g.played and not g.end and g.i==0
 path=s.home/'WalkScans.log'
 path.write_text('PIE gameplay test, walking the actual route.\n',encoding='utf8')
 def log(*args):
  with path.open('a',encoding='utf8') as f:print(*args,file=f)
 def shot(tag):
  log('Shot',tag)
  u.SystemLibrary.execute_console_command(g.w,'HighResShot 2' if tag in ('entry','wall',0,1,2,3,4,'pose') else 'Shot')
 class Run:
  place=-1
  start=time.monotonic()
  stall=0
  best=100
  clock=0
  stored=set()
  def reset(self):
   self.clock=0;self.stall=0;self.best=100
  def tick(self,dt):
   try:
    if s.game is not g or g.end:raise Exception('session interrupted')
    dt=min(.2,dt)
    if time.monotonic()-self.start>360:raise Exception('timeout')
    if g.i==20:
     assert g.show=='live' and len(g.parts)==20 and 'clip' in self.stored
     g.advance('R')
     log('PASS',20,'replay',g.i,'position',g.p.get_actor_location())
     u.unregister_slate_post_tick_callback(cb);return
    idx,title,line,seq=s.beats[g.i]
    p=g.p.get_actor_location()
    if self.place!=idx:
     self.place=idx;self.route=list(s.paths[idx]);self.reset()
    self.clock+=dt
    if idx==0 and 'entry' not in self.stored:
     if self.clock>.75:
      shot('entry');self.stored.add('entry');self.reset()
     return
    if self.route:
     x,y=self.route[0]
     d=s.distance(p,x,y)
     if d<(.092 if abs(x+4)<.1 else .14):
      g.move.stop_movement_immediately();self.route.pop(0);self.reset()
      if not self.route:log('route',idx,'position',str(p))
      return
     if d<self.best-.025:self.best=d;self.stall=0
     else:self.stall+=dt
     if self.stall>6 or not 62<p.z<198:raise Exception(('blocked',idx,x,y,str(p)))
     dx=(x-p.x/100)/d;dy=(-y-p.y/100)/d
     yaw=math.degrees(math.atan2(dy,dx))
     if idx==0 and 5.16<d<5.55 and 'wall' not in self.stored:
      g.pc.set_control_rotation(u.Rotator(roll=0,pitch=0,yaw=-32))
      g.move.stop_movement_immediately()
      if not hasattr(self,'hold'):self.hold=0
      self.hold+=dt;self.stall=0
      if self.hold>1.2:shot('wall');self.stored.add('wall')
      return
     g.pc.set_control_rotation(u.Rotator(roll=0,pitch=-4,yaw=yaw))
     g.p.add_movement_input(s.V(dx,dy,0),min(1,d*2.8),True)
     return
    if g.show=='clip' and g.et>.85 and 'clip' not in self.stored:
     shot('clip');self.stored.add('clip')
    if g.show!='off' and (g.show!='live' or g.et<3.0):return
    if idx not in self.stored:
     yaw,pitch=[(-90,3),(-85,-42),(104,-30),(-145,-28),(-129,-27),(-90,5)][idx]
     g.pc.set_control_rotation(u.Rotator(roll=0,pitch=pitch,yaw=yaw))
     if self.clock>1.6:shot(idx);self.stored.add(idx);self.reset()
     return
    if g.show=='live' and 'pose' not in self.stored:
     shot('pose');self.stored.add('pose');self.reset();return
    if self.clock<.39:return
    assert s.distance(p,*s.places[idx][:2])<1.5
    g.advance(seq[g.j]);self.reset()
   except Exception:
    log(traceback.format_exc());u.unregister_slate_post_tick_callback(cb)
 r=Run()
 cb=u.register_slate_post_tick_callback(r.tick)
walk()
