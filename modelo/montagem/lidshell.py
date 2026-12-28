"""stand-alone upper eyelids: a curved shell parked inside the lid, morphs down over the eye (eyeBlinkLeft/Right)"""
import os; AQUI=os.path.dirname(os.path.abspath(__file__))
import numpy as np,lids,cv2,bpy
from rend import P,S
NU,NS=37,17; WB=.2; BAND=.10; QV=np.r_[np.linspace(0,1-WB,NS-4),1-WB*np.array([.75,.5,.25,0])]; RS=20.9
def grid(s,k):
    """k=0 parked, k=1 closed -> px coords (NU*NS,3)"""
    ex,ey,er=s*37.5,694.5,220.5; u=np.linspace(-17.7,17.3,NU)[None]; q=QV[:,None]; R0=18.5
    rho=np.sqrt(np.maximum(R0**2-np.clip(u,-17.9,17.9)**2,18)); top,bot=lids.top(u),lids.bot(u); pt=np.arcsin(np.clip(-top/rho,-1,1)); pb=np.arcsin(np.clip(-bot/rho,-1,1))
    if k<0: pt=pt+.34*(-k); k=0
    a0=pt+.30; taper=1-.75*np.clip((np.abs(u)-11)/7,0,1); edge=(pt-.088*taper)*(1-k)+(pb+.03)*k; band=BAND*(.45+.55*taper); inn=edge+band; ph=np.where(q<1-WB,a0+(inn-a0)*q/(1-WB),inn-band*(q-(1-WB))/WB); r2=np.sqrt(RS**2-np.clip(u,-17.8,17.8)**2)
    return np.stack([ex+np.broadcast_to(u*s,ph.shape),ey-r2*np.cos(ph),er-r2*np.sin(ph)],-1).reshape(-1,3)
def texture():
    H=256; t=np.linspace(0,1,H)[:,None,None]; x=np.linspace(-1,1,H)[None,:,None]; ss=lambda a,b,v:(lambda z:z*z*(3-2*z))(np.clip((v-a)/(b-a),0,1))
    c=np.array((122,70,50.))*(1-ss(.0,.42,t))+np.array((178,106,78.))*ss(.0,.42,t); c=c+(np.array((160,94,70.))-c)*ss(.6,.9,t); c=c*(1-.24*ss(.55,1.,np.abs(x))-.05*np.abs(x)); c=c+(np.array((255,205,176.))-c)*.12*np.exp(-((t-.5)/.15)**2-(x/.45)**2)
    c=c+(np.array((46,27,22.))-c)*ss(1-WB-.02,1-WB+.05,t); c+=np.random.default_rng(2).normal(0,3.0,(H,H,1))
    cv2.imwrite('tx/palpebra.png',np.clip(c*.94,0,255).astype(np.uint8)[...,::-1])
def material():
    texture(); m=bpy.data.materials.new('palpebra'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AQUI+'/tx/palpebra.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.; return m
def make(s,m):
    v=grid(s,0); F=[]; 
    for j in range(NS-1):
        for i in range(NU-1): a=j*NU+i; F.append((a,a+1,a+NU+1,a+NU) if s<0 else (a,a+NU,a+NU+1,a+1))
    n='palpebra_'+('E' if s>0 else 'D'); me=bpy.data.meshes.new(n); me.from_pydata(P(v).tolist(),[],F); me.update(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    uv=me.uv_layers.new(name='UVMap').data
    for l in me.loops: j,i=divmod(l.vertex_index,NU); uv[l.index].uv=(i/(NU-1),1-QV[j])
    p=me.polygons[(NU-1)*7+14]
    if p.normal.y>0: me.flip_normals()
    me.shade_smooth(); me.materials.append(m); return o
def key(o,s):
    o.shape_key_add(name='Basis',from_mix=False); kb=o.shape_key_add(name='eyeBlink'+('Left' if s>0 else 'Right'),from_mix=False); kb.data.foreach_set('co',P(grid(s,1)).ravel()); kb.value=0
    kw=o.shape_key_add(name='eyeWide'+('Left' if s>0 else 'Right'),from_mix=False); kw.data.foreach_set('co',P(grid(s,-1)).ravel()); kw.value=0
