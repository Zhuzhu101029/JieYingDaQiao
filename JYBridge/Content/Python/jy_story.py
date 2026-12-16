import math,json,traceback,time
from pathlib import Path
import unreal as u
from jy_gait import Gait, WALK
home=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
V=u.Vector
G=u.GameplayStatics
test=False
def note(s):
 with (home/'Run.txt').open('a',encoding='utf8') as f:print(s,file=f)
def loc(x,y,z):return V(x*100,-y*100,z*100)
def key(n):
 k=u.Key()
 k.set_editor_property('key_name',n)
 return k
keys={n:key(k) for n,k in [('E','E'),('1','One'),('2','Two'),('3','Three'),('R','R'),('F','F')]}
directions={k:key(k) for k in 'WASD'}
# x,y are approach points on the walkable side of each prop
places=[(0,-.83,'空戏台','穿过正门，走到素幕前'),(14.55,2,'东厢影箱','从戏台前右转，穿东侧门，找最里面的影箱'),(-12.52,.64,'父亲的书桌','沿中间的走道回到对面，找西厢案上的家书'),(-1.36,9.64,'幕后练功房','回正厅，沿戏台左边上木阶，从左后门下台'),(-11.92,10.03,'雕刻工坊','从练功房西门直走，穿过回廊进工坊'),(0,-.83,'灯下','原路回练功房，经南门上台，走左侧木阶回到台前')]
paths=[
 [(0,-.83)],
 [(0,-.23),(13.54,-.23),(13.54,1.85),(14.55,2)],
 [(13.54,1.85),(13.54,-.23),(-11.36,-.23),(-11.36,.64),(-12.52,.64)],
 [(-11.36,.64),(-11.36,-.23),(-5.65,-.23),(-5.65,3.74),(-6.74,4.25),(-6.74,5.93),(-4,5.93),(-4,8.88),(-1.36,8.88),(-1.36,9.64)],
 [(-1.36,8.88),(-4,8.88),(-4,10.48),(-11.25,10.48),(-11.25,9.94),(-11.92,9.94)],
 [(-11.25,9.94),(-11.25,10.48),(-4,10.48),(-4,8.88),(-4,5.93),(-6.74,5.93),(-6.74,4.25),(-5.65,3.74),(-5.65,-.23),(0,-.23),(0,-.83)]
]
beats=[
 (0,'幕布','小时候，我趴在台边看白蛇娘娘。散了戏，爹还在对着空幕排练。','E'),
 (0,'油灯','灯芯上结着黑痂。那天他张了张嘴，我只听清三个字。那盏灯……','E'),
 (1,'影箱','箱子底下压着没刻完的全家福。爷爷、爹、娘，还有我。','E'),
 (1,'半成品','我的衣袖只描了一半。得找一片能透光、又经得住刻的皮。','E'),
 (1,'选皮','1  薄得一碰就裂       2  匀净半透明       3  厚硬不透光','2'),
 (2,'未寄的信','吾儿，冷了添衣，饿了吃饭。家里都好。\n信封上是爹的字：“先不寄了，别扰他念书。”','E'),
 (2,'铜铃','我轻轻摇了摇。铃里空了，一声也没有。','E'),
 (2,'画稿','顺着轮廓描出我的衣袖。    1 肩      2 肘      3 袖口','123'),
 (3,'练功日记','儿已半年没回信了。许是忙。我把那盏油灯擦了三遍。亮不亮，都擦。','E'),
 (3,'戏本旁批','眼眉平，属忠诚。吾儿生得一副平眉，是个忠厚孩子。','E'),
 (3,'账本','初六，歇。初七，开锣，戏钱零。初八，歇。班里逢七歇锣，那天却破了例。','E'),
 (3,'镂刻','依次刻出三个透光孔。   2 衣襟      1 袖角      3 花心','213'),
 (4,'纸背','把账页对着光。背面藏着一行淡字。   “今日是吾儿生辰。”','E'),
 (4,'初七为何开锣','1  为收戏钱       2  为我庆生       3  为赶庙会','2'),
 (4,'双面上色','衣襟如朱砂，袖口如松叶，纹饰如秋谷。    1 红绿黄    2 绿黄红    3 黄红绿','1'),
 (4,'出水压平','从中心向两边压平翘起的皮面。    2 中央      3 右侧      1 左侧','231'),
 (5,'上签','依次固定三根竹签。    1 胸前      3 左手      2 右手','132'),
 (5,'点灯','我扶稳影人，伸手去点那盏灯。','E'),
 (5,'戏本末页','人散灯未灭，影在台犹存。儿，你什么时候回来，这盏灯，我都给你点着。','E'),
 (5,'收进书包','娘把那件皮影放进我手里。“带着吧。你爹说，这是家。”','E')]
def prompt(w,t):
 u.SystemLibrary.print_string(w,t,True,False,u.LinearColor(1,.8,.41,1),.6,'JYStory')
def distance(p,x,y):return math.hypot(p.x/100-x,-p.y/100-y)
def guide(p,idx):
 route=[places[idx-1][:2] if idx else (0,-11.35)]+paths[idx]
 px,py=p.x/100,-p.y/100
 best=1e6
 for i,((a,b),(x,y)) in enumerate(zip(route,route[1:])):
  dx,dy=x-a,y-b
  t=max(0,min(1,((px-a)*dx+(py-b)*dy)/(dx*dx+dy*dy+.000001)))
  d=math.hypot(px-a-dx*t,py-b-dy*t)
  if d<=best:best=d;seg=i;frac=t
 ahead=1.1 if best<1.55 else .05
 for j in range(seg,len(route)-1):
  x,y=route[j];xx,yy=route[j+1];length=math.hypot(xx-x,yy-y)
  if length*(1-frac)>ahead:
   t=frac+ahead/length;return (x+t*(xx-x),y+t*(yy-y))
  ahead-=length*(1-frac);frac=0
 return route[-1]

class Bridge:
 def __init__(self,w,pc,player):
  self.pc=pc;self.p=player;self.w=w
  self.i=self.j=0;self.msg='';self.tt=0;self.near=-1;self.end=False;self.since=0;self.cooldown=0
  self.move=player.get_component_by_class(u.CharacterMovementComponent)
  self.gait=Gait()
  self.move.set_editor_property('max_walk_speed',WALK)
  self.move.set_editor_property('max_acceleration',810.0)
  self.move.set_editor_property('braking_deceleration_walking',1480.0)
  self.guide=G.get_all_actors_with_tag(w,'Guide')[0]
  self.lantern=G.get_all_actors_with_tag(w,'Lantern')[0].get_component_by_class(u.PointLightComponent)
  self.stage=G.get_all_actors_with_tag(w,'JY_Courtyard')[0].get_component_by_class(u.StaticMeshComponent)
  self.slot=next(i for i,s in enumerate(self.stage.static_mesh.static_materials) if str(s.material_slot_name)=='Silk')
  self.cold=self.stage.get_material(self.slot)
  self.lit=u.load_asset('/Game/JY/Finish/M_GlowCloth')
  self.cam=G.get_player_camera_manager(w,0)
  self.held=set()
  self.played=False
  u.SystemLibrary.execute_console_command(w,'r.ExposureOffset -1.76')
  for line in ('r.MotionBlurQuality 0','r.DepthOfFieldQuality 0','r.ScreenPercentage 100','r.BloomQuality 2','r.Tonemapper.Sharpen 0.62','r.AmbientOcclusionLevels 2','r.MaxAnisotropy 16','r.Streaming.PoolSize 640','r.MipMapLODBias -0.35'):
   u.SystemLibrary.execute_console_command(w,line)
  self.stage.set_mobility(u.ComponentMobility.MOVABLE)
  self.route=[]
  self.wait=0
  note(('attached',str(player.get_actor_location()),str(self.slot),str(self.lit),test))
  self.cam.start_camera_fade(1,1,.1,u.LinearColor(0,0,0,1),False,True)
  self.pc.set_ignore_move_input(True)
  self.silk=self.cold
  self.film=u.load_asset('/Game/JY/Finish/M_Movie')
  self.movie=u.load_asset('/Game/JY/Film/StagePlayer')
  self.texture=u.load_asset('/Game/JY/Film/StageFilm')
  self.texture.set_media_player(self.movie)
  self.audio={k:u.load_asset('/Game/JY/Audio/'+k) for k in ('Page','Lamp','Box','Cut','Foot','Music')}
  self.foot=0;self.musicAt=0
  self.axes=json.loads((home/'SourceArt/skin.json').read_text())
  self.parts={k:G.get_all_actors_with_tag(w,k)[0] for k in self.axes}
  self.show='off';self.et=0;self.phase=0
  self.light(False)
  camera=self.p.get_component_by_class(u.CameraComponent)
  if camera:camera.set_field_of_view(76.0)
  u.SystemLibrary.execute_console_command(w,'fov 76')
  note(('hfov',self.cam.get_fov_angle()))
 def read_motion(self):
  held={k for k,v in directions.items() if self.pc.is_input_key_down(v)}
  pressed={k for k,v in directions.items() if self.pc.was_input_key_just_pressed(v)}
  return held,pressed
 def update_gait(self):
  if not self.played or self.show in ('wait','clip','start') or self.i>=len(beats) or G.is_game_paused(self.w):
   self.gait.reset()
   speed=WALK
  else:
   held,pressed=self.read_motion()
   speed=self.gait.update(held,time.monotonic(),self.pc.get_control_rotation().yaw,pressed)
  if abs(self.move.get_editor_property('max_walk_speed')-speed)>.001:
   self.move.set_editor_property('max_walk_speed',speed)
 def sound(self,n,vol=1):
  if self.audio[n]:G.play_sound2d(self.w,self.audio[n],vol)
 def light(self,on):
  self.movie.close()
  for a in self.parts.values():a.set_actor_hidden_in_game(True)
  self.stage.set_material(self.slot,self.silk)
  self.lantern.set_intensity(102 if on else 25)
  self.show='off';self.et=0;self.phase=0
  if on:
   self.show='wait'
   self.move.stop_movement_immediately()
   self.pc.set_ignore_move_input(True)
   self.pc.set_ignore_look_input(True)
   self.gait.reset()
   pos=self.cam.get_camera_location()
   aim=math.degrees(math.atan2(-340-pos.y,-pos.x))
   tilt=math.degrees(math.atan2(206-pos.z,math.hypot(340+pos.y,pos.x)))
   self.pc.set_control_rotation(u.Rotator(roll=0,pitch=tilt,yaw=aim))
   self.movie.set_looping(False)
   ok=self.movie.open_file(str(home/'Content/Movies/FamilyHD.mp4').replace(chr(92),'/'))
   note(('open video',ok))
 def animate(self,dt):
  self.et+=dt
  if self.show=='wait':
   if self.movie.is_ready():
    self.movie.play()
    self.stage.set_material(self.slot,self.film)
    self.show='clip';self.et=0
    note(('projecting',str(self.movie.get_duration()),str(self.movie.get_video_track_dimensions(0,0))))
   elif self.et>6:
    note('Video unavailable');self.show='start'
  if self.show=='clip':
   if (not self.movie.is_playing() and self.et>1) or self.et>11:self.show='start'
  if self.show=='start':
   self.stage.set_material(self.slot,self.lit)
   self.movie.close()
   for a in self.parts.values():a.set_actor_hidden_in_game(False)
   self.pc.set_ignore_move_input(False)
   self.pc.set_ignore_look_input(False)
   self.et=0;self.show='live';note('puppets live')
  if self.show!='live':return
  t=math.tau*self.et/10
  for n,(x,y,h,i,part) in self.axes.items():
   s=1 if i<2 else -1
   x0,_,h0,_,_=self.axes['Pup%d_Hip'%i]
   hip=s*1.72*math.sin(t*(i+1)+i)
   r=math.radians(hip)
   angle=hip+s*(.59 if part=='Arm' else .5)*{'Hip':0,'Neck':(6+2*i)*math.sin(t*(i+2)+i*.82),'Arm':(19-i*2)*math.sin(t*(i+1)+.6*i)+[4,9,-6,8][i],'Boot':7*math.sin(t*(i+2)+i),'Heel':-5*math.sin(t*(i+2)+i)}[part]
   X=x0+(x-x0)*math.cos(r)+(h-h0)*math.sin(r)
   Z=h0-(x-x0)*math.sin(r)+(h-h0)*math.cos(r)
   o=self.parts[n]
   o.set_actor_location_and_rotation(loc(X,y,Z),u.Rotator(roll=0,pitch=-angle,yaw=0),False,True)
 def advance(self,k):
  if self.i==len(beats):
   if k=='R':
    self.i=self.j=0;self.near=-1;self.msg='';self.light(False)
    self.move.stop_movement_immediately()
    self.gait.reset()
    self.foot=0
    self.p.set_actor_location(loc(0,-11.35,1.08),False,True)
    self.pc.set_control_rotation(u.Rotator(roll=0,pitch=0,yaw=-90))
   return
  idx,title,line,seq=beats[self.i]
  if not k:return
  if k!=seq[self.j]:
   self.msg='再想一想。';self.tt=1.3;return
  self.sound('Lamp' if title=='点灯' else 'Box' if title=='影箱' else 'Cut' if len(seq)>1 else 'Page',.72)
  self.msg='';self.j+=1
  if self.j==len(seq):
   if title=='点灯':self.light(True)
   self.j=0;self.i+=1
   note(('step',self.i,title))
 def tick(self,dt):
  self.update_gait()
  self.since+=dt
  p=self.p.get_actor_location()
  if self.since>=self.musicAt:
   self.musicAt=self.since+24.8;self.sound('Music',.47)
  if self.show!='off':
   self.animate(dt)
   if self.show!='live' or self.et<2.8:return
  down={n for n,k in keys.items() if self.pc.is_input_key_down(k) or self.pc.was_input_key_just_pressed(k)}
  press=next(iter(down-self.held),'');self.held=down
  if not self.played:
   if self.since<10 and press!='E':
    story='从大学赶回来的那晚，我见了父亲最后一面。\n他张了张嘴。我俯下身，只听清三个字。\n“那盏灯……”\n如今我又推开了戏班的门。幕布还挂着，灯灭了。'
    prompt(self.w,'借影搭桥    /    E 跳过\n\n'+story[:int(self.since*10)])
    return
   self.played=True
   self.cam.start_camera_fade(1,0,.85,u.LinearColor(0,0,0,1),False,False)
   self.pc.set_ignore_move_input(False)
   note('Intro finished')
   press=''
  if self.i>=len(beats):
   prompt(self.w,'借影搭桥    ·    终\n我没有留下。可这一次，我是带着“家”走的。\n这盏灯，和这个家，他都给我留着。     R 重新开始')
   self.advance(press)
   return
  idx,title,line,seq=beats[self.i]
  x,y,name,hint=places[idx]
  d=distance(p,x,y)
  if idx!=self.near:
   self.near=idx;self.guide.set_actor_location(loc(x,y,1.44),False,True)
   self.wait=0;self.route=list(paths[idx]);self.best=999;self.stuck=0
  hdr='借影搭桥    /    '+str(idx+1)+'  '+name+'    ·    '+title
  self.tt-=dt
  vel=self.p.get_velocity()
  if self.move.is_moving_on_ground():self.foot+=math.hypot(vel.x,vel.y)*dt
  stride=92 if self.gait.running else 78
  if self.foot>stride:self.foot%=stride;self.sound('Foot',.51 if self.gait.running else .42)
  tx,ty=guide(p,idx) if d>1.5 else (x,y)
  self.guide.set_actor_location(loc(tx,ty,.32+(.7 if abs(tx)<5 and 3.5<ty<7.7 else 0)),False,True)
  if d>1.5:
   heading=math.degrees(math.atan2(-ty*100-p.y,tx*100-p.x))
   da=(heading-self.pc.get_control_rotation().yaw+180)%360-180
   direction='向前' if abs(da)<22 else '身后' if abs(da)>140 else '右侧' if da>0 else '左侧'
   prompt(self.w,hdr+'\n'+hint+'    '+direction+'   %.1f 米'%d+'\nWASD 行走    同一键双击按住跑步    鼠标转向    E 调查')
  else:
   tip='E 继续' if seq=='E' else '主键盘数字选择' if len(seq)==1 else '依次按数字键     '+str(self.j)+' / '+str(len(seq))
   prompt(self.w,hdr+'\n'+line+'\n'+tip+('     '+self.msg if self.tt>0 else ''))
   self.advance(press)
game=None
def tick(dt):
 global game
 try:
  w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
  if not w or 'Playhouse' not in w.get_name():
   if game:game.movie.close()
   game=None;return
  pc=G.get_player_controller(w,0);p=G.get_player_character(w,0)
  if not p or not pc:return
  if not game or game.w!=w or game.p!=p:game=Bridge(w,pc,p)
  if not game.end:game.tick(min(.2,dt))
 except Exception:
  note(traceback.format_exc())
  if game:
   game.end=True
   game.pc.reset_ignore_move_input()
   game.pc.reset_ignore_look_input()
  else:u.unregister_slate_post_tick_callback(handle)
handle=u.register_slate_post_tick_callback(tick)
note('Player ready')
