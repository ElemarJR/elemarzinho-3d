import bpy,numpy as np,math
S=0.002
_ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); _g=lambda d,s:np.exp(-(d/s)**2)
def warp_delta(q,rigid=False):
    """art-directed reshaping of the head, in ficha pixels (paint/labels stay in the original space)"""
    x,y,r=q[:,0],q[:,1],q[:,2]; ax=np.abs(x); sx=np.sign(x); hd=_ss(354,343,r); d=np.zeros_like(q); fr=_ss(740,690,y); m=_ss(690,672,y)
    d[:,2]-=9.0*np.clip((788-y)/140,0,1.05)*(_ss(118,192,r)*hd if not rigid else 1)      # the sheet's front view is pitched ~3.7 deg; profile is the true shape
    if rigid: return d
    # cranium / forehead
    d[:,0]+=sx*1.4*_g(r-162,24)*np.minimum(ax/60,1); d[:,1]+=2.3*_g(r-146,24)*fr; d[:,1]-=.6*_g(r-190,10)*fr*_g(np.maximum(ax-30,0),25)
    d[:,0]+=sx*1.8*_g(r-128,24)*np.minimum(ax/40,1); d[:,1]+=4.8*_g(r-107,17)*_ss(778,812,y); d[:,1]-=1.5*_g(r-112,14)*_ss(770,745,y); d[:,1]-=(2.4*_g(r-318,10)+2.4*_g(r-335,10)*hd)*_ss(784,804,y)
    # brow line a touch higher
    d[:,2]-=1.2*_g(r-188,8)*_ss(12,18,ax)*_ss(80,70,ax)*fr
    # jaw: fuller at the mouth, tapering below
    d[:,0]+=sx*1.5*_g(r-295,11)*np.minimum(ax/50,1)*_ss(815,770,y); d[:,0]-=x*.030*_g(r-322,13)*hd*_ss(800,740,y); d[:,0]-=sx*3.9*_ss(304,336,r)*hd*np.minimum(ax/38,1)*_ss(800,740,y)
    # chin: lower and fuller front corner
    d[:,1]-=3.6*_g(r-322,14)*_g(x,30)*m; d[:,1]-=8.6*_ss(320,341,r)*hd*_g(x,34)*_ss(722,676,y); d[:,2]+=2.6*_g(r-320,10)*_g(x,28)*m
    # ear: lobe swings forward, as on the profile
    ea=_ss(86.5,91,ax)*_ss(752,764,y)*_ss(836,822,y); d[:,1]-=.8*ea*_ss(808,790,y); d[:,1]+=2.6*_g(r-233,13)*_ss(796,812,y)*ea; d[:,2]-=1.6*ea*_ss(262,240,r); lb=_ss(77,84,ax)*_ss(762,770,y)*_ss(818,806,y)*_ss(262,276,r)*_ss(312,298,r); d[:,2]-=1.6*lb; d[:,0]-=sx*2.0*lb; d[:,1]-=3.2*_ss(77,84,ax)*_ss(758,768,y)*_ss(802,782,y)*_ss(260,276,r)*_ss(312,298,r)
    # nose
    nz=_ss(674,660,y)*_g(ax,34)*(ax<34)
    d[:,2]+=6.4*_g(r-248,12)*nz*_g(np.maximum(ax-8,0),14); d[:,2]+=1.0*_g(r-267,6)*_g(x,7.5)*nz; d[:,1]-=.8*_g(r-246,6)*_g(x,10)*nz; d[:,1]+=(4.8*_g(r-235.5,8.5)+2.6*_g(r-217,10)-2.4*_g(r-241,4.5))*_g(np.maximum(ax-6,0),13)*_ss(700,684,y); d[:,1]-=1.6*_g(r-259,6)*_g(x,10)*nz; d[:,2]+=1.1*_g(r-265,5)*_g(x,12)*nz*_ss(660,646,y); d[:,2]+=2.2*_g(r-262,6)*_g(ax-18,7)*nz; d[:,2]-=1.0*_g(r-265,6)*_g(ax-19,6)*nz
    d[:,0]-=sx*np.minimum(ax,16)*.075*_g(r-256,11)*nz; d[:,1]+=3.0*_g(r-243,10)*_ss(6,17,ax)*_ss(34,22,ax)*_ss(686,672,y); d[:,1]-=1.6*_g(r-248,9)*_g(x,13)*nz; d[:,0]-=x*.17*_g(r-235,10)*_ss(686,668,y)*(ax<30)*_g(np.maximum(ax-14,0),8)
    d[:,1]+=8.2*_g(r-228,10)*_g(np.maximum(ax-5,0),14)*_ss(694,676,y)
    w=np.sqrt((ax-14)**2+(y-662)**2+(r-256.5)**2)+1e-6; k=.8*_g(w-9,5)*(ax>7); d[:,0]+=sx*(ax-14)/w*k; d[:,1]+=(y-662)/w*k; d[:,2]+=(r-256.5)/w*k
    d[:,2]+=3.0*_g(np.hypot((ax-19)/7.5,(r-259)/6.5),1)*_ss(686,676,y)
    # philtrum, lips, corners
    d[:,1]-=8.0*_g(r-278,11)*_g(np.maximum(ax-10,0),24)*m; d[:,1]-=2.4*_g(r-270,6)*_g(x,16)*m; d[:,1]-=1.6*_g(r-285,5)*_g(x,22)*m
    cn=_g(np.hypot(ax-37,r-286),9)*m; d[:,1]+=7.0*cn; d[:,2]+=1.4*cn
    d[:,2]+=1.9*_g(np.hypot(ax-20.5,r-226),6)*_ss(712,700,y)
    # eyes wrap around the head
    k=np.minimum(np.maximum(ax-35,0),21.0); em=_ss(84,57,ax)*_g(np.maximum(np.abs(r-220.5)-13,0),15)*_ss(742,712,y); d[:,1]+=(.0145*k*k+6.0*_g(np.maximum(np.abs(ax-37.5)-15,0),7))*em; d[:,2]+=.0030*k*k*em
    return d
def P(v,rigid=False):
    v=np.asarray(v,float).reshape(-1,3); k=v[:,2]<355
    if k.any(): v=v.copy(); v[k]+=warp_delta(v[k],rigid)
    return np.c_[v[:,0],v[:,1]-765,960-v[:,2]]*S
def Pinv(co):
    co=np.asarray(co,float)/S; w=np.c_[co[:,0],co[:,1]+765,960-co[:,2]]; q=w.copy(); k=w[:,2]<355
    if k.any():
        for _ in range(12): q[k]=w[k]-warp_delta(q[k])
    return q
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,v,faces,mat=None,smooth=True,flip=True):
    me=bpy.data.meshes.new(name); me.from_pydata(P(v).tolist(),[],(np.asarray(faces)[:,::-1] if flip else np.asarray(faces)).tolist()); me.validate(); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.shade_smooth()
    if mat: me.materials.append(mat)
    return o
def mat(name,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def srgb(h): 
    c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def stage(res=(700,700),spp=24,bg=(.94,.92,.89)):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=4
    s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*bg,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    def area(loc,e,size,tgt=(0,0,1)):
        l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; o=bpy.data.objects.new('a',l); s.collection.objects.link(o); o.location=loc
        from mathutils import Vector; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area((-1.2,-2.6,3.0),55,1.4); area((2.4,-2.2,1.6),20,2); area((.6,2.6,2.6),45,1.6)
def cam(az,tgt,scale,el=0,persp=False):
    """az 0 = front, 90 = character's left side (as in ficha)"""
    from mathutils import Vector
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    a=math.radians(az); e=math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    T=Vector(P([tgt])[0]); o.location=T+d*6; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    if persp: c.lens=85; o.location=T+d*(scale*S*85/36)
    else: c.type='ORTHO'; c.ortho_scale=scale*S
    s.camera=o; return o
def shot(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
