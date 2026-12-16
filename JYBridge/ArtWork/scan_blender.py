import bpy as b,json,traceback
from pathlib import Path
root=Path(__file__).resolve().parent.parent
art=root/'SourceArt/Scans'
out=root.parent/'制作/三维布景'
def log(v):
 with (root/'Saved'/'ScanBlend.txt').open('a',encoding='utf8') as f:print(v,file=f)
def process():
 (root/'Saved').mkdir(exist_ok=True)
 b.ops.wm.open_mainfile(filepath=str(out/'14-借影搭桥-院落定稿.blend'),load_ui=False,use_scripts=False)
 recipe=json.loads((art/'recipe.json').read_text(encoding='utf-8-sig'))
 log((len(b.data.objects),list(recipe)))
 for key,(src,scale,tint,blend) in recipe.items():
  m=b.data.materials[key]
  nt=m.node_tree;links=nt.links
  bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
  old=bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else None
  def node(name,x,y):
   n=nt.nodes.new('ShaderNode'+name);n.location=(x,y);return n
  bs.location=(530,120)
  for n in nt.nodes:
   if n.type=='OUTPUT_MATERIAL':n.location=(900,80)
  if old:old.node.location=(-530,620)
  uv=node('TexCoord',-1460,0)
  mult=node('VectorMath',-1200,0);mult.operation='SCALE'
  links.new(uv.outputs['UV'],mult.inputs[0]);mult.inputs['Scale'].default_value=scale
  def tex(s,y):
   n=node('TexImage',-845,y)
   im=b.data.images.load(str(art/('T_'+src+'_'+s+'.jpg')),check_existing=True)
   if s!='D':im.colorspace_settings.name='Non-Color'
   if not im.packed_file:im.pack()
   n.image=im;links.new(mult.outputs[0],n.inputs['Vector'])
   return n.outputs[0]
  d=tex('D',270);normal=tex('N',-485);arm=tex('ARM',-82)
  a=node('MixRGB',-270,290);a.blend_type='MULTIPLY';a.inputs[0].default_value=1.0
  links.new(d,a.inputs[1]);a.inputs[2].default_value=(*tint,1.)
  base=a.outputs[0]
  if blend and old:
   h=node('MixRGB',12,392);h.inputs[0].default_value=blend
   links.new(base,h.inputs[1]);links.new(old,h.inputs[2]);base=h.outputs[0]
  links.new(base,bs.inputs['Base Color'])
  sep=node('SeparateColor',-310,-60);links.new(arm,sep.inputs[0])
  links.new(sep.outputs[1],bs.inputs['Roughness'])
  # Translate prepacked DirectX normals to Blender's tangent orientation.
  split=node('SeparateColor',-501,-482);links.new(normal,split.inputs[0])
  sub=node('Math',-298,-538);sub.operation='SUBTRACT';sub.inputs[0].default_value=1
  links.new(split.outputs[1],sub.inputs[1])
  merge=node('CombineColor',-84,-440)
  for i in range(3):links.new(sub.outputs[0] if i==1 else split.outputs[i],merge.inputs[i])
  norm=node('NormalMap',170,-312);links.new(merge.outputs[0],norm.inputs['Color']);links.new(norm.outputs[0],bs.inputs['Normal'])
  nt.nodes.active=d.node
  log((key,m.users))
 for area in b.context.window_manager.windows[0].screen.areas:
  if area.type=='VIEW_3D':
   a=area.spaces.active;a.shading.type='WIREFRAME';a.overlay.show_overlays=True
   a.region_3d.view_location=(0,41,3.6);a.region_3d.view_distance=42
   from mathutils import Euler
   a.region_3d.view_rotation=Euler((1.34,0,.28)).to_quaternion()
 b.context.window_manager.windows[0].scene.view_settings.exposure=-.7
 b.ops.wm.save_as_mainfile(filepath=str(root/'Saved'/'RebuiltCourtyard.blend'),compress=True)
 log(('saved',b.data.filepath))
try:process()
except Exception:
 log(traceback.format_exc())
 raise
