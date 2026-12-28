"""small atlas: five teeth (middle to back), each with its own shading"""
import os; AQUI=os.path.dirname(os.path.abspath(__file__))
import numpy as np,cv2,bpy
def texture():
    H,W=256,128; O=[]; ss=lambda a,b,v:(lambda z:z*z*(3-2*z))(np.clip((v-a)/(b-a),0,1)); v=np.linspace(0,1,H)[:,None,None]; u=np.linspace(-1,1,W)[None,:,None]
    for i,k in enumerate((1.,.975,.93,.83,.70)):
        c=np.array((246,239,226.))*np.ones((H,W,1)); c=c+(np.array((226,206,186.))-c)*.75*ss(.55,.05,v); c=c*(1-.26*ss(.66,1.,np.abs(u))**1.3); c=c*(1-.07*ss(.93,1.,v)); c=c+(np.array((255,253,248.))-c)*.55*np.exp(-((u+.18)/.26)**2-((v-.62)/.2)**2); O.append(c*k*np.array((1,.99+.01*k,.96+.04*k)))
    O.append(np.ones((H,W,1))*np.array((196,96,92.)))
    cv2.imwrite('tx/dente.png',np.clip(np.hstack(O),0,255).astype(np.uint8)[...,::-1])
def material():
    texture(); m=bpy.data.materials.new('dentes'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AQUI+'/tx/dente.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35; b.inputs['Specular IOR Level'].default_value=.15; return m
