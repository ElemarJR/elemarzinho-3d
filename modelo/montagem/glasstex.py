"""glasses textured with the sheet's own acetate: front crop for front faces, profile crop for side faces"""
import os; AQUI=os.path.dirname(os.path.abspath(__file__))
import cv2,numpy as np,bpy
import proj
from proj import view,vdir,ref,F
from rend import S
FB=(190,175,231,92,4.4,0); SB=(640,180,175,82,5.8,420); N=1024
def grow(I,m):
    e=m.astype(F); A=I*e[...,None]; o=A.copy(); f=e.copy()
    for s in(.8,1.6,3,6):
        a=cv2.GaussianBlur(A,(0,0),s); b=cv2.GaussianBlur(e,(0,0),s); t=(f==0)&(b>.05); o[t]=a[t]/b[t][:,None]; f[t]=1
    o[f==0]=(15,14,14); return o
def texture():
    I=ref.astype(F); c,r=proj.cc,proj.rr; l=proj.lum; mx,mn=proj.mx,proj.mn; sat=mx-mn; eye=cv2.dilate(proj.eyeM.astype(np.uint8),proj.ker(3))>0
    fr=((l<44)|((sat<20)&(l<190)))&(np.abs(c-305.5)<92.5)&(r>182)&(r<258)&~eye; rf=np.zeros_like(fr)
    for x in(225.5,385.6): rf|=np.hypot(c-x,r-207.3)<3.4
    fr=cv2.morphologyEx(fr.astype(np.uint8),cv2.MORPH_CLOSE,proj.ker(1))>0; fr|=rf
    sd=((l<42)|((sat<16)&(l<95)))&(c>655)&(c<805)&(r>184)&(r<256)&(r<219+np.maximum(c-700,0)*.14+(c<694)*40)&~((c>663)&(c<678)&(r>193)&(r<245)); sd=cv2.morphologyEx(sd.astype(np.uint8),cv2.MORPH_OPEN,proj.ker(1))>0; rs=np.hypot(c-693.4,r-200.9)<3.3; sd|=rs
    T=np.full((N,N,3),14,np.uint8)
    for m,rv,(x0,y0,w,h,k,o) in((fr,rf,FB),(sd,rs,SB)):
        g=grow(I,m); L=(g@np.array((.114,.587,.299),F)); L=np.where(rv,L,L*(1-np.clip((g[...,2]-g[...,0]-9)/14,0,.85))); L=np.where(rv,L,np.minimum(L,150 if o==0 else 46)); L=np.where(m,L,np.minimum(L,17)); L=L[y0:y0+h,x0:x0+w]; L=cv2.resize(L,(int(w*k),int(h*k)),interpolation=cv2.INTER_CUBIC); L=np.maximum(cv2.GaussianBlur(L,(0,0),3.0),0)*.85+.15*L; L=L*(1+.35*np.clip((L-34)/30,0,1)); L=L+.5*(L-cv2.GaussianBlur(L,(0,0),5)); L=np.clip(L*.95-1,0,255); T[o:o+L.shape[0],:L.shape[1]]=np.stack([np.clip(L*1.03,0,255),L,L*.985],-1)
    cv2.imwrite('tx/oculos.png',T)
def material(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AQUI+'/tx/oculos.png',check_existing=True); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.32; b.inputs['Specular IOR Level'].default_value=.22; return m
def uvs(o,side):
    me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/S; q=np.c_[co[:,0],co[:,1]+765,960-co[:,2]]; uv=(me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
    def mp(p,B): x0,y0,w,h,k,o_=B; return np.c_[((p[:,0]+.5-x0)*k)/N,1-((p[:,1]+.5-y0)*k+o_)/N]
    uf=mp(view(q,'F'),FB); us=mp(view(q*np.c_[np.sign(q[:,0]),q[:,0]*0+1,q[:,0]*0+1],'S'),SB)
    for p in me.polygons:
        n=np.array((p.normal.x,p.normal.y,-p.normal.z)); f=n@np.array(vdir('F')); s=abs(n[0])
        for li in p.loop_indices:
            v=me.loops[li].vertex_index; uv[li].uv=(.5,.03) if side and f>.55 else us[v] if side or (s>.6 and f<.5) else uf[v] if f>.12 else (.5,.03)
