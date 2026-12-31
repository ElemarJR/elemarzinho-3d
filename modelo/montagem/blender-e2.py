"""Importa o GLB Fight, organiza o estúdio e monta as cinco poses na linha do tempo."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
pasta=Path(argv[0]).resolve()
revisao='E3' if '--e3' in argv else 'E2'
argv=[arg for arg in argv if arg!='--e3']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(pasta/'elemarzinho_alta.glb'),bone_heuristic='BLENDER')
s=bpy.context.scene
if 'Caneta'+revisao not in bpy.data.objects:
 raise ValueError('O GLB não corresponde à revisão '+revisao)
s.name=f'Elemarzinho • Fight {revisao}'
s.render.engine='CYCLES'
s.cycles.samples=int(argv[1]) if len(argv)>1 else 32
s.cycles.use_denoising=True
s.render.resolution_x=s.render.resolution_y=1024
s.render.resolution_percentage=100
s.render.fps=24
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('Preenchimento')

s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.435,.462,.562,1)
arm,=[o for o in s.objects if o.type=='ARMATURE']
assert len(arm.data.bones)==54
markers=[(181,'Surpresa',-1),(199,'Sorriso',-1),(315,'Impacto',-79),(589,'Mergulho',-34),(703,'Fecho',-12)]
s.frame_start=181;s.frame_end=703
for a in bpy.data.actions:a.use_fake_user=True
# As faixas importadas são preservadas, cada ação de estudo fica em seu quadro de origem.
for item in list(s.objects)+list(bpy.data.shape_keys):
 ad=item.animation_data
 if not ad:continue
 ad.action=None
 for track in ad.nla_tracks:
  track.mute=not track.name.startswith('Video')
  if track.mute:continue
  st=track.strips[0]
  st.frame_start=int(track.name[5:])
  st.frame_end=next((q-0.25 for q,_,_ in markers if q>st.frame_start),704)
  st.extrapolation='NOTHING'
 ad.use_nla=True
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('oculos_lentes'):
  o.visible_shadow=False
  o.hide_render=True
for mat in bpy.data.materials:
 if mat.name.startswith(('dentes','olho')):
  shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  if shader.inputs['Base Color'].is_linked:
   mat.node_tree.links.new(shader.inputs['Base Color'].links[0].from_socket,shader.inputs['Emission Color'])
   shader.inputs['Emission Strength'].default_value=.45 if mat.name.startswith('dentes') else .13
for n,loc,power,size,color in [
 ('Frontal',(0,-3.5,1.7),63,4.2,(1,.91,.90)),
 ('Principal',(-3,-2,4.8),163,4.0,(1,.84,.75)),('Refletor',(3,1.6,2.4),58,3.4,(.86,.90,1)),('Recorte',(1,2,4),144,3.2,(1,.78,.53))]:
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
 ob=bpy.data.objects.new(n,data);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
def frame(q,tag,ang):
 s.frame_set(q);bpy.context.view_layer.update()
 camera=bpy.data.cameras.new(tag);c=bpy.data.objects.new(tag,camera);s.collection.objects.link(c)
 camera.type='ORTHO';a=math.radians(ang)
 c.location=(5*math.sin(a),5*math.cos(a),.9)
 # Frente do GLB em +Z passa para -Y no Blender.
 c.location.y*=-1
 c.rotation_euler=(Vector((0,0,.9))-c.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update()
 inv=c.matrix_world.inverted()
 deps=bpy.context.evaluated_depsgraph_get()
 coords=[]
 for obj in s.objects:
  if obj.type!='MESH' or obj.hide_render or obj.name=='Icosphere':continue
  o=obj.evaluated_get(deps);tr=inv@o.matrix_world
  coords.extend(tr@v.co for v in o.data.vertices[:][::4])
 xs=[v.x for v in coords];ys=[v.y for v in coords]
 camera.ortho_scale=1.083*max(max(xs)-min(xs),max(ys)-min(ys))
 c.location+=c.rotation_euler.to_quaternion()@Vector(((max(xs)+min(xs))/2,(max(ys)+min(ys))/2,0))
 t=s.timeline_markers.new(tag,frame=q);t.camera=c
 return c
cameras=[frame(*k) for k in markers]
s.frame_set(199);s.camera=cameras[1]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.shading.color_type='TEXTURE'
  area.spaces.active.overlay.show_overlays=False
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(pasta/f'Elemarzinho-Fight-{revisao}.blend'),compress=True)
for i in [1,2,4,0,3]:
 q=markers[i][0]
 if len(argv)>2 and str(q) not in argv[2:]:continue
 s.frame_set(q);s.camera=cameras[i]
 s.render.filepath=str(pasta/('Blender-%d.png'%q))
 bpy.ops.render.render(write_still=True)
