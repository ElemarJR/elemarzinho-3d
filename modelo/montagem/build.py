import os; AQUI=os.path.dirname(os.path.abspath(__file__))
from rend import *; import cv2,sys
from t_all import glasses_front,lens,torus,rivet,join,mir,pobj,props
from props import *
def texmat(n,normal=1.0,spec=.5,sss=0,coat=0,col=None):
    m=bpy.data.materials.new('mat_'+n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=spec
    def im(k,cs):
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AQUI+f'/tex_{n}_{k}.png',check_existing=True); i.image.colorspace_settings.name=cs; return i
    c=im('col','sRGB'); t.links.new(c.outputs[0],b.inputs['Base Color'])
    if normal:
        nn=im('nrm','Non-Color'); nm=t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=normal; t.links.new(nn.outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],b.inputs['Normal'])
        r=im('rgh','Non-Color'); t.links.new(r.outputs[0],b.inputs['Roughness'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); b.inputs['Subsurface Scale'].default_value=.012
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02
    return m
def part(n,m,name=None,mirror=False):
    d=np.load(n+'_fin.npz'); v,f,uv=d['v'].copy(),d['f'],d['uv']
    if mirror: v[:,0]*=-1; f=f[:,::-1]; uv=uv[:,::-1]
    # px->world flips r : handedness flips -> reverse
    f=f[:,::-1]; uv=uv[:,::-1]
    fl=[tuple(dict.fromkeys(q)) for q in f.tolist()]
    me=bpy.data.meshes.new(name or n); me.from_pydata(P(v).tolist(),[],fl); l=me.uv_layers.new(name='UVMap')
    U=[]
    for q,qq,u in zip(fl,f.tolist(),uv): 
        mp={a:b for a,b in zip(qq,u)}; U+= [mp[a] for a in q]
    l.data.foreach_set('uv',np.array(U).ravel()); me.update(); o=bpy.data.objects.new(name or n,me); bpy.context.scene.collection.objects.link(o); me.shade_smooth(); me.materials.append(m); return o
def eyeball(s,m):
    na,nt=48,30; R=18.2; V=[];U=[];ti=np.arcsin(8.9/18.2)
    c=np.array([s*37.5,694.5,220.5]); th=np.linspace(0,np.pi,nt+1); 
    for t in th[1:-1]:
        r_=R+.28*np.clip(1-(t/ti)**2,0,1)
        for k in range(na): p=2*np.pi*k/na; V.append(c+r_*np.array([np.sin(t)*np.cos(p),-np.cos(t),-np.sin(t)*np.sin(p)])); U.append((.25+.5*(s>0)+.25*t/np.pi*np.cos(p),.5+.5*t/np.pi*np.sin(p)))
    V+= [c+[0,-R-.28,0],c+[0,R,0]]; U+=[(.25+.5*(s>0),.5),(.499+.5*(s>0),.5)]; F_=[]; q=len(V)
    for i in range(nt-2):
        for k in range(na): l=(k+1)%na; F_.append((i*na+k,(i+1)*na+k,(i+1)*na+l,i*na+l))
    for k in range(na): l=(k+1)%na; F_+= [(q-2,k,l),(q-1,(nt-2)*na+l,(nt-2)*na+k)]
    me=bpy.data.meshes.new('olho'); me.from_pydata(P(V).tolist(),[],F_); lay=me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv',np.array([U[l.vertex_index] for l in me.loops]).ravel())
    # winding check
    nrm=me.polygons[10].normal; 
    from mathutils import Vector
    if (Vector(P([V[me.polygons[10].vertices[0]]])[0])-Vector(P([c])[0])).dot(nrm)<0: me.flip_normals()
    o=bpy.data.objects.new('olho_'+('E' if s>0 else 'D'),me); bpy.context.scene.collection.objects.link(o); me.shade_smooth(); me.materials.append(m); return o
def mouth_parts(M):
    """teeth arcs + tongue"""
    from head import ML
    from sdf import smooth_pts
    def row(up):
        # half widths from the middle out; every tooth is a rounded block that follows the lip line
        W=[7.9,6.5,6.6,6.0,5.6] if up else [5.4,5.6,6.0,5.8,5.6]; cut=[0,.8,.25,1.5,2.4] if up else [0,.1,.3,.9,1.6]; H=13.5 if up else 9.0
        gx=np.linspace(0,36,200); gy=(660.6 if up else 664.2)+.0125*gx**2.0; gl=np.r_[0,np.cumsum(np.hypot(np.diff(gx),np.diff(gy)))]; Vs=[];Fs=[];Us=[];n0=0; s0=0.
        for i,wd in enumerate(W):
            wd=wd*(1. if up else .96)
            for sg in(-1,1):
                n=9; u=np.linspace(-1,1,n); s=s0+wd*(u*.485+.5); x=np.interp(s,gl,gx); y=np.interp(s,gl,gy); q=np.abs(u)
                e=(ML(np.zeros(n))-(np.interp(x,[0,36],[0,1])**2.2)*5.6)
                if up: lo=e+3.1-cut[i]-.55*q**4*1.6; hi=lo-H*(1-.03*i)
                else: hi=e-1.9+cut[i]+.35*q**4*1.4; lo=hi+H*(1-.04*i)
                th=2.6*(1-.42*q**3.0); y=y+.9*q**2.4
                p=np.c_[x*sg,y,(lo+hi)/2]; v_,f_=sweep(p,rrect(1,1,.34,4),(0,0,1),np.c_[th,(lo-hi)]); k=len(v_)//n if len(v_)%n==0 else None
                xx=(v_[:,0]*sg); uu=np.clip((np.interp(xx,gx,gl)-s0)/wd,0,1); top=np.interp(xx,x,hi); bot=np.interp(xx,x,lo); vv=np.clip((v_[:,2]-top)/(bot-top),0,1); vv=vv if up else 1-vv
                if sg<0: f_=[tuple(g[::-1]) for g in f_]
                Vs.append(v_); Us.append(np.c_[(i+.04+.92*uu)/6,1-(.02+.96*vv)]); Fs+=[tuple(a+n0 for a in g) for g in f_]; n0+=len(v_)
            s0+=wd+.12
        if up:   # gum: soft strip over the necks of the teeth
            x=np.linspace(-26,26,41); a=np.abs(x); y=np.interp(a,gx,gy)+.7; c=ML(np.zeros(41))-(np.interp(a,[0,36],[0,1])**2.2)*5.6-9.6
            v_,f_=sweep(np.c_[x,y,c],rrect(1,1,.4,4),(0,0,1),np.c_[3.4*np.ones(41),6.0-.02*a]); Vs.append(v_); Us.append(np.tile([[5.5/6,.5]],(len(v_),1))); Fs+=[tuple(p+n0 for p in g) for g in f_]
        return np.concatenate(Vs),Fs,np.concatenate(Us)
    def put(n,r_):
        o=pobj(n,r_[0],r_[1],M['teeth']); lay=(o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap')).data
        for l in o.data.loops: lay[l.index].uv=r_[2][l.vertex_index]
        return o
    o1=put('dentes_sup',row(True)); o2=put('dentes_inf',row(False))
    # tongue
    na,nt=24,14; V=[];F_=[]
    for i in range(nt+1):
        t=np.pi*i/nt
        for k in range(na): p=2*np.pi*k/na; V.append((15.5*np.sin(t)*np.cos(p),688-15.5*np.cos(t),299.0-4.0*np.sin(t)*np.sin(p)*(1-.25*np.exp(-(np.cos(p)*3)**2))))
    for i in range(nt):
        for k in range(na): l=(k+1)%na; F_.append((i*na+k,i*na+l,(i+1)*na+l,(i+1)*na+k))
    o3=pobj('lingua',V,F_,M['tongue']); return o1,o2,o3
def materials():
    M={n:texmat(n,**k) for n,k in dict(head=dict(sss=.18),arm=dict(sss=.18),shirt=dict(spec=.25),jeans=dict(spec=.25),upper=dict(),sole=dict()).items()}
    M['eye']=texmat('eye',0,.2,coat=.12); M['eye'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.3
    M.update(frame=mat('oculos_preto',(.0055,.0055,.0065),.16),lens=mat('oculos_lente',(1,1,1),.0,0,Alpha=.025),metal=mat('metal',(.78,.77,.75),.22,1),lace=mat('cadarco',srgb('262629'),.85),teeth=mat('dentes',srgb('f1ebdf'),.25),tongue=mat('lingua',srgb('c4666a'),.35))
    return M
def assemble():
    M=materials(); O={}
    O['cabeca']=part('head',M['head'],'cabeca'); O['camiseta']=part('shirt',M['shirt'],'camiseta'); O['calca']=part('jeans',M['jeans'],'calca')
    for n,b,m in(('braco','arm','arm'),('tenis','upper','upper'),('sola','sole','sole')):
        O[n+'_E']=part(b,M[m],n+'_E'); O[n+'_D']=part(b,M[m],n+'_D',True)
    for s in(-1,1): e=eyeball(s,M['eye']); O[e.name]=e
    O.update(props(M)); 
    for o in mouth_parts(M): O[o.name]=o
    import lidshell; lm=lidshell.material()
    for s in(-1,1): e=lidshell.make(s,lm); O[e.name]=e
    return O,M
V={'f':(0,(0,765,530),900,0,(700,1000)),'q':(35,(0,765,530),900,6,(700,1000)),'s':(90,(0,757,530),900,0,(700,1000)),'b':(180,(0,765,530),900,0,(700,1000)),'bq':(215,(0,765,530),900,8,(700,1000)),
 'hf':(0,(0,765,240),290,0,(900,900)),'hq':(35,(0,765,245),290,6,(900,900)),'hs':(90,(0,757,240),290,0,(900,900)),'ft':(35,(0,735,900),230,25,(900,900)),'hd':(50,(130,740,640),190,5,(900,900)),'mouth':(18,(0,655,275),110,4,(900,900)),'jb':(200,(0,765,680),240,5,(900,900)),'jf':(20,(0,765,690),240,5,(900,900)),'col':(20,(0,745,400),230,22,(900,900))}
def render(names,spp=48,pre='z'):
    for n in names:
        az,t,sc,el,res=V[n]; s=bpy.context.scene; s.cycles.samples=spp; s.render.resolution_x,s.render.resolution_y=res; cam(az,t,sc,el); shot(f'{pre}_{n}.png')
if __name__=='__main__':
    reset(); assemble(); stage((900,900),48); render(sys.argv[1:])
