import os; AQUI=os.path.dirname(os.path.abspath(__file__))
# Monta elemarzinho_jogo.glb: malhas prontas (*.npz) + texturas (tx/) + esqueleto, expressões e animações.
import sys; TAG='lo'; SAIDA=os.path.join(sys.argv[1] if len(sys.argv)>1 else AQUI+'/..','')
from anim import *
import os
def pbr(n,sss=0,spec=.5,coat=0):
    m=bpy.data.materials.new({'head':'pele_cabeca','arm':'pele_bracos','shirt':'camiseta','jeans':'jeans','upper':'tenis_couro','sole':'tenis_sola','eye':'olho'}[n]); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=spec
    def im(k,cs):
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AQUI+f'/tx/{TAG}_{n}_{k}.jpg',check_existing=True); i.image.colorspace_settings.name=cs; i.image.name=f'{m.name}_{k}'; return i
    t.links.new(im('col','sRGB').outputs[0],b.inputs['Base Color'])
    if n=='eye': b.inputs['Roughness'].default_value=.4; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02; return m
    nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(im('nrm','Non-Color').outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],b.inputs['Normal'])
    o=im('orm','Non-Color'); s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(o.outputs[0],s.inputs[0]); t.links.new(s.outputs[1],b.inputs['Roughness']); t.links.new(s.outputs[2],b.inputs['Metallic'])
    g=bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat'); g.nodes.new('NodeGroupInput')
    gn=t.nodes.new('ShaderNodeGroup'); gn.node_tree=g; t.links.new(s.outputs[0],gn.inputs[0])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); b.inputs['Subsurface Scale'].default_value=.012
    return m
import build,rig
base=build.materials
def mats():
    M={}
    for n,k in dict(head=dict(sss=.15,spec=.0),arm=dict(sss=.15,spec=.0),shirt=dict(spec=.05),jeans=dict(spec=.05),upper=dict(spec=.12),sole=dict(spec=.2),eye=dict(spec=.08,coat=0)).items(): M[n]=pbr(n,**k)
    import glasstex; glasstex.texture(); M.update(frame=glasstex.material('oculos_preto'),temple=glasstex.material('oculos_haste'),lens=mat('oculos_lente',(1,1,1),.02,0,Alpha=.05),metal=mat('metal',(.78,.77,.75),.22,1),lace=mat('cadarco',srgb('262629'),.85),teeth=__import__('toothtex').material(),tongue=mat('lingua',srgb('c4666a'),.35)); M['lens'].surface_render_method='BLENDED'
    return M
build.materials=mats
if TAG=='lo':
    R_={'cabeca':.36,'camiseta':.34,'calca':.36,'braco_E':.28,'braco_D':.28,'tenis_E':.35,'tenis_D':.35,'sola_E':.8,'sola_D':.8,'cadarcos':.35,'ilhoses':.3,'oculos_rebites':.5,'olho_E':.9,'olho_D':.9,'lingua':.6,'oculos_lentes':.3}
    ob=rig.bind; ok=rig.addkeys
    def seamverts(o):
        me=o.data; uv=me.uv_layers.active
        if uv is None: return np.zeros(0,int)
        u=np.zeros(len(me.loops)*2); uv.data.foreach_get('uv',u); u=u.reshape(-1,2); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); lo=np.full((len(me.vertices),2),9.); hi=-lo; np.minimum.at(lo,vi,u); np.maximum.at(hi,vi,u); return np.nonzero((hi-lo).max(1)>2e-4)[0]
    def bind(o,arm,w):
        ob(o,arm,w); r=R_.get(o.name)
        if r:
            m=o.modifiers.new('d','DECIMATE'); m.ratio=r; m.use_collapse_triangulate=True
            sv=seamverts(o); k0=np.zeros(len(o.data.vertices))
            if o.name!='cabeca' and len(sv):
                g=o.vertex_groups.new(name='_d'); al=np.setdiff1d(np.arange(len(k0)),sv); g.add(al.tolist(),1.0,'REPLACE'); g.add(sv.tolist(),0.0,'REPLACE'); m.vertex_group='_d'; m.vertex_group_factor=1.0
            if o.name=='cabeca':
                # keep eyelids / mouth dense
                g=o.vertex_groups.new(name='_d'); x,y,r_=Pinv(np.array([q.co[:] for q in o.data.vertices])).T
                k=np.maximum(gs(np.hypot(np.abs(x)-37.5,r_-220),24)*(y<705),gs(np.hypot(x*.55,r_-291),26)*(y<700)); 
                for lv in np.unique(np.round(k,1)): g.add(np.nonzero(np.round(k,1)==lv)[0].tolist(),float(0 if lv>=.6 else 1-lv*.92),'REPLACE')
                g.add(sv.tolist(),0.0,'REPLACE')
                m.vertex_group='_d'; m.vertex_group_factor=1.0
            bpy.context.view_layer.objects.active=o; o.modifiers.move(len(o.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='d'); o.data.shade_smooth()
            if '_d' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['_d'])
    rig.bind=bind
    def addkeys(o,D):
        px=Pinv(np.array([q.co[:] for q in o.data.vertices]))
        if o.name=='cabeca':
            gl,gu=o.vertex_groups['_lo'].index,o.vertex_groups['_up'].index; sd_=np.zeros(len(px))
            for q in o.data.vertices:
                for g in q.groups:
                    if g.group==gl: sd_[q.index]+=g.weight
                    if g.group==gu: sd_[q.index]-=g.weight
            D=shapes(px,sd_)
        elif o.name=='dentes_sup': D={'jawOpen':np.c_[0*px[:,0],0*px[:,0],4.2+0*px[:,0]],'mouthFunnel':np.c_[-.50*px[:,0],9-.0035*px[:,0]**2,-5.0+0*px[:,0]]}
        else: D={'jawOpen':jaw_rot(px,14.0)*(.97 if o.name=='dentes_inf' else .85),'mouthFunnel':np.c_[(-.50 if o.name=='dentes_inf' else -.3)*px[:,0],9-.0035*px[:,0]**2,(11 if o.name=='dentes_inf' else 1)+0*px[:,0]]}
        ok(o,D)
    rig.addkeys=addkeys
reset(); O,M,arm=rig.full()
tri=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in O.values()); print('TRIS',tri,'VERTS',sum(len(o.data.vertices) for o in O.values()),'BONES',len(arm.data.bones))
bake_anims(O,arm)
name=SAIDA+('elemarzinho_alta.glb' if TAG=='hi' else 'elemarzinho_jogo.glb')
bpy.ops.export_scene.gltf(filepath=name,export_format='GLB',export_animation_mode='NLA_TRACKS',export_image_format='AUTO',export_apply=False,export_yup=True,export_morph=True,export_morph_normal=True,export_try_sparse_sk=True,export_skins=True,export_influence_nb=4,export_force_sampling=True,export_optimize_animation_size=True,export_tangents=False,export_extras=False,export_cameras=False,export_lights=False)
import fixanim; fixanim.fix(name,ANIM); fixanim.check(name)
import luta; luta.glb(name)
print('GLB',os.path.getsize(name)/1e6)
if TAG=='hi':
    stage((1080,1350),96); cam(18,(0,765,520),980,3); 
    for tr in arm.animation_data.nla_tracks: tr.mute=tr.name!='Parado'
    for o in O.values():
        if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
            for tr in o.data.shape_keys.animation_data.nla_tracks: tr.mute=tr.name!='Parado'
    s=bpy.context.scene; s.frame_start=0; s.frame_end=150; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=SAIDA+'elemarzinho.blend',compress=True); luta.blend(SAIDA+'elemarzinho.blend',name); print('BLEND',os.path.getsize(SAIDA+'elemarzinho.blend')/1e6)
