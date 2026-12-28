from rend import *; import cv2,sys,pickle
from props import *
def glasses_front(th=8.0,bv=1.5):
    cu=bpy.data.curves.new('g','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2-bv; cu.bevel_depth=bv; cu.bevel_resolution=3; cu.offset=-bv
    L=outL+[(-x,y) for x,y in outL[-2::-1]]; B=[(-x,y) for x,y in outB[:0:-1]]+outB
    pts=L+B
    o=closed_spline(pts,300); inn=lens_ring(); inn2=inn*[-1,1]
    for p in(o,inn,inn2):
        s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True
        for i,q in enumerate(p): s.points[i].co=(q[0],q[1],0,1)
    ob=bpy.data.objects.new('g',cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); 
    v=np.array([x.co[:] for x in me.vertices]); f=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(ob)
    v=np.c_[v[:,0],wrapy(v[:,0],v[:,1])+th/2+v[:,2],v[:,1]]; return v,f
def lens(sg):
    r=lens_ring(); c=r.mean(0); V=[];F_=[]; n=len(r); K=8
    for k in range(K): 
        q=c+(r*1-c)*(1.012*(k+.0001)/(K-1)); V.append(np.c_[sg*q[:,0],wrapy(q[:,0],q[:,1])+3.6-1.5*(1-(k/(K-1))**2),q[:,1]])
    V=np.concatenate(V)
    for k in range(K-1):
        for i in range(n): j=(i+1)%n; F_.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    return V,F_
def torus(c,n,R,r,a=20,b=10,arc=1):
    n=np.array(n)/np.linalg.norm(n); u=np.cross(n,[0,1,0.3]);u/=np.linalg.norm(u);w=np.cross(n,u)
    t=np.linspace(0,2*np.pi,a,endpoint=False); p=np.array(c)+R*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w)
    a_=np.linspace(0,2*np.pi,b,endpoint=False); return sweep(p,np.c_[np.cos(a_),np.sin(a_)]*r,n,closed=True)
def rivet(c,n,r=2.6,h=1.0):
    n=np.array(n,float)/np.linalg.norm(n); pr=[(0.01,h*1.0),(r*.35,h*1.0),(r*.45,h*.55),(r*.6,h),(r*.85,h*.95),(r,h*.5),(r,-h)]
    u=np.cross(n,[0,.3,1]);u/=np.linalg.norm(u);w=np.cross(n,u);V=[];F_=[];m=24
    for q,z in pr:
        t=np.linspace(0,2*np.pi,m,endpoint=False); V.append(np.array(c)+n*z+q*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w))
    for k in range(len(pr)-1):
        for i in range(m): j=(i+1)%m; F_.append((k*m+i,(k+1)*m+i,(k+1)*m+j,k*m+j))
    return np.concatenate(V),F_
def join(parts):
    V=[];F_=[];o=0
    for v,f in parts: V.append(v);F_+=[tuple(i+o for i in q) for q in f];o+=len(v)
    return np.concatenate(V),F_
def mir(v,f): return np.asarray(v)*[-1,1,1],[tuple(q[::-1]) for q in f]
def pobj(n,v,f,m):
    me=bpy.data.meshes.new(n); me.from_pydata(P(v,n.startswith('oculos')).tolist(),[],[list(q) for q in f]); me.update(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); return o
def props(M):
    O={}
    gf=glasses_front(); O['oculos_armacao']=pobj('oculos_armacao',*gf,M['frame'])
    O['oculos_hastes']=pobj('oculos_hastes',*join([temple(-1),temple(1)]),M.get('temple',M['frame']))
    import glasstex
    if 'temple' in M: glasstex.uvs(O['oculos_armacao'],False); glasstex.uvs(O['oculos_hastes'],True)
    O['oculos_lentes']=pobj('oculos_lentes',*join([lens(1),lens(-1)]),M['lens'])
    rv=[]
    for s in(-1,1):
        x=s*80.8; r=207.0; y=float(wrapy(x,r)); rv.append(rivet((x,y,r),(-0.36*-s*-1,-1,0))); rv.append(rivet((s*95.5,697,208.0),(s,0,0),2.4))
    return O
    L,E=pickle.load(open('laces.pkl','rb')); la=[];ey=[]
    pr=rrect(3.0,5.6,1.45,4)[:, ::-1]
    for i,p in enumerate(L):
        q=smooth_pts(p,26); 
        if i>=4: q=q+[0,0,.6]
        la.append(sweep(q,pr if i<4 else pr*.85,(0,0,-1)))
    for c,n in E: ey.append(torus(np.array(c)+np.array(n)*.5,n,3.0,.85))
    la=join(la);ey=join(ey)
    O['cadarcos']=pobj('cadarcos',*join([la,mir(*la)]),M['lace']); O['ilhoses']=pobj('ilhoses',*join([ey,mir(*ey)]),M['metal'])
    return O
if __name__=='__main__':
    reset(); 
    M={'head':mat('s',srgb('d9997c'),.5),'shirt':mat('t',srgb('55555c'),.8),'arm':mat('a',srgb('d9997c'),.5),'jeans':mat('j',srgb('2a3350'),.8),'upper':mat('u',srgb('222225'),.45),'sole':mat('so',srgb('e8e4e0'),.5),
     'frame':mat('fr',(.006,.006,.007),.18),'lens':mat('le',(1,1,1),.02,0,Alpha=.08),'metal':mat('me',(.75,.74,.72),.25,1),'lace':mat('la',srgb('2a2a2d'),.8),'eye':mat('e',(.8,.8,.8),.1)}
    for n in ['head','shirt','arm','jeans','upper','sole']:
        d=np.load(n+'_raw.npz'); obj(n,d['v'],d['t'],M[n])
        if n in('arm','upper','sole'): obj(n+'2',d['v']*[-1,1,1],d['t'][:,::-1],M[n])
    props(M)
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=18.5*S,location=P([(s*37.5,694.5,220.5)])[0]); bpy.context.object.data.materials.append(M['eye']); bpy.context.object.data.shade_smooth()
    stage((620,900),16)
    for n,az,t,sc,el,res in(('f',0,(0,765,530),900,0,(620,900)),('s',90,(0,757,530),900,0,(620,900)),('q',40,(0,765,530),900,8,(620,900)),('b',180,(0,765,530),900,0,(620,900)),
        ('hf',0,(0,765,240),290,0,(640,640)),('hq',40,(0,765,240),290,8,(640,640)),('hs',90,(0,757,240),290,0,(640,640)),('ft',35,(0,735,900),260,28,(640,640)),('hd',60,(130,740,640),190,5,(640,640))):
        if len(sys.argv)>1 and n not in sys.argv[1:]: continue
        s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=res; cam(az,t,sc,el); shot(f'a_{n}.png')
