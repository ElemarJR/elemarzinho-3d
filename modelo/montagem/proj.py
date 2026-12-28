"""project the character sheet (front / profile / back) onto the part textures, with visibility and colour calibration"""
import os; AQUI=os.path.dirname(os.path.abspath(__file__))
import sys,os,json,struct,ctypes,cv2,numpy as np,time
from scipy.ndimage import map_coordinates
import scipy.sparse as sp
from paint import lib,F,ss,g,noise,lids,ML
from rend import P,S
zlib=__import__('rapido').abrir('zb'); E0=.0646; ref=cv2.imread(AQUI+'/../ficha.png'); UP=4
def world(v): w=P(v)/S; return np.c_[w[:,0],w[:,1]+765,960-w[:,2]]
def view(q,k,e=None):
    """q: warped px coords -> (u,row,depth) for view k"""
    x,y,r=q.T; e=E0 if e is None else e; wz=960-r
    if k=='F': return np.c_[305.5+x, 237-((wz-723)*np.cos(e)-(790-y)*np.sin(e)), -y*np.cos(e)+wz*np.sin(e)]
    if k=='B': return np.c_[1225-x, 237-((wz-723)*np.cos(e)-(y-740)*np.sin(e)), y*np.cos(e)+wz*np.sin(e)]
    if k=='S': return np.c_[y,r,x]
def vdir(k,e=E0): return dict(F=(0,-np.cos(e),-np.sin(e)),B=(0,np.cos(e),-np.sin(e)),S=(1,0,0))[k]
def glb(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=20+n+8; T={}
    def acc(i,dt,c):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(b,dt,a['count']*c,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            v=acc(p['attributes']['POSITION'],'<f4',3)/S; ct=j['accessors'][p['indices']]['componentType']; f=acc(p['indices'],{5121:'u1',5123:'<u2',5125:'<u4'}[ct],1).reshape(-1,3).astype(int)
            T[nd['name']]=(np.c_[v[:,0],765-v[:,2],960-v[:,1]].astype(float),f)
    return T
def zbuf(T,k,e):
    W,H=1536*UP,1024*UP; z=np.full((H,W),-1e9,F)
    for n,(v,f) in T.items():
        if 'oculos' in n: continue
        q=view(v,k,e)*[UP,UP,1]; t=np.ascontiguousarray(q[f].astype(F)); zlib.zb(t.ctypes.data_as(ctypes.c_void_p),len(t),W,H,z.ctypes.data_as(ctypes.c_void_p))
    return z
# ---- sheet segmentation
R_,G_,B_=[ref[...,i].astype(int) for i in(2,1,0)]; mx,mn=ref.max(2).astype(int),ref.min(2).astype(int); lum=(.299*R_+.587*G_+.114*B_)
bg=np.zeros((1026,1538),np.uint8); im_=ref.copy()
for sd in((5,300),(460,500),(640,120),(900,600),(1000,300),(1450,600),(440,860),(960,860),(1020,900)): cv2.floodFill(im_,bg,sd,(0,0,0),(5,)*3,(5,)*3,4|cv2.FLOODFILL_MASK_ONLY|(1<<8))
bg=bg[1:-1,1:-1]>0; bg|=(mn>236)&(mx-mn<16)
skin=(~bg)&(R_-B_>34)&(lum>52)&(np.arange(1024)[:,None]<725)
rr,cc=np.mgrid[0:1024,0:1536]
eyeF=(np.abs(rr-224)<42)&(((np.abs(cc-305.5)<114))|((cc>655)&(cc<800)&(rr<262)))&((mx-mn<36)|(lum<60))
eyeF&=~((rr<197)&(lum>62)&(R_-B_>18)); eyeF&=~((rr<192)&(R_-B_>9)&(cc<420))
eyeF&=~((cc>700)&(rr>219+(cc-700)*.14))
ker=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
eyeD=cv2.dilate(cv2.morphologyEx(eyeF.astype(np.uint8),cv2.MORPH_OPEN,ker(1)),ker(4))>0; eyeD&=~((rr<197)&(~(cv2.dilate(eyeF.astype(np.uint8),ker(2))>0))); eyeD|=(cc>659)&(cc<682)&(rr>186)&(rr<251)
ncc,lab_,st_,_c=cv2.connectedComponentsWithStats(eyeF.astype(np.uint8)); eyeM=np.zeros_like(eyeF)
for i in range(1,ncc):
    x0,y0,w0,h0,a0=st_[i]
    if 60<a0<900 and w0<48 and 205<y0+h0/2<238 and x0<420 and min(abs(x0+w0/2-268),abs(x0+w0/2-343))<12: eyeM|=lab_==i
print('olhos',eyeM.sum()); eyeO=cv2.dilate(eyeM.astype(np.uint8),ker(1))>0; fo=cv2.morphologyEx((eyeF&~(cv2.dilate(eyeM.astype(np.uint8),ker(2))>0)).astype(np.uint8),cv2.MORPH_OPEN,ker(1)); ncc,lab_,st_,_c=cv2.connectedComponentsWithStats(fo); fo=np.isin(lab_,[i for i in range(1,ncc) if st_[i][4]>60]).astype(np.uint8); frameM=np.where(rr>238,cv2.dilate(fo,ker(6)),np.where((rr<200)&(cc<700),cv2.dilate(fo,ker(2)),np.where(cc>700,cv2.dilate(fo,ker(5)),cv2.dilate(fo,ker(3)))))>0; frameM|=(cc>659)&(cc<682)&(rr>186)&(rr<251); frameM&=~((rr>246)&(np.abs(cc-305.5)<33)); frameM|=(cv2.dilate(fo,ker(6))>0)&(np.abs(cc-305.5)<13)&(rr>200)&(rr<224)
neutral=(~bg)&(mx-mn<40)&(lum<150)&(rr>325)&(rr<632)&(R_-B_<30)
shirt=cv2.morphologyEx(cv2.morphologyEx(neutral.astype(np.uint8),cv2.MORPH_OPEN,ker(1)),cv2.MORPH_CLOSE,ker(3))>0; shirt&=(~bg)&(rr<625)&~((R_-B_>55))
jean=(~bg)&(rr>608)&(rr<918)&(~shirt)&~((R_-B_>38)&(lum>125)); jean=cv2.morphologyEx(jean.astype(np.uint8),cv2.MORPH_OPEN,ker(2))>0
jean&=~cv2.dilate((skin&(rr>430)).astype(np.uint8),ker(1)).astype(bool); jean&=~((rr>888)&(B_<R_+4)); jean=cv2.morphologyEx(jean.astype(np.uint8),cv2.MORPH_CLOSE,ker(4))>0; jean&=~shirt&~bg
shoe=(~bg)&(rr>875)&(rr<952)&~jean&(lum<150)&(mx-mn<45); shoe=cv2.morphologyEx(cv2.morphologyEx(shoe.astype(np.uint8),cv2.MORPH_CLOSE,ker(3)),cv2.MORPH_OPEN,ker(2))>0; shoe&=~bg&~jean
hm=(skin&(rr<400)).astype(np.uint8); cn_,_=cv2.findContours(cv2.morphologyEx(hm,cv2.MORPH_CLOSE,ker(2)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(hm,[c for c in cn_ if cv2.contourArea(c)>800],-1,1,-1); hm=(hm>0)&~shirt
HM=hm
def underlay():
    global frameM
    fm0=frameM; frameM=fm0|((cv2.dilate(fm0.astype(np.uint8),ker(4))>0)&(cc>692)&(cc<758)&(rr>205)&HM)
    try: return underlay_()
    finally: frameM=fm0
def underlay_():
    # skin behind the frame and temples, rebuilt from both sides (brow hair is not a source)
    browM=(rr>168)&(rr<203)&(((np.abs(np.abs(cc-305.5)-42)<34))|((cc>655)&(cc<715)))&(lum<150); I=ref.copy(); O=[]
    for ex in(np.zeros_like(browM),cv2.dilate(browM.astype(np.uint8),ker(2)).astype(bool)):
     m=(frameM|eyeO|ex|(cv2.dilate(HM.astype(np.uint8),ker(1))==0)).astype(np.uint8); w=(1-m).astype(F); A=I*w[...,None]; o=A.copy(); fl=w.copy()
     for s in(1.5,3,6,12,25,50):
        a=cv2.GaussianBlur(A,(0,0),s); b=cv2.GaussianBlur(w,(0,0),s); t=(fl==0)&(b>.12); o[t]=a[t]/b[t][:,None]; fl[t]=1
     O.append(np.where(m[...,None]>0,cv2.GaussianBlur(o,(0,0),1.2 if not ex.any() else 2.0),I))
    up_=np.zeros((1024,1536),F); fr_=frameM.astype(np.uint8); acc=np.zeros((1024,1536),F)
    for i in range(1,1024): acc[i]=np.where(fr_[i]>0,acc[i-1]+1,0)
    up_=(ss(3.0,1.2,acc)*(rr<212))[...,None]; o=O[0]*up_+O[1]*(1-up_); gr=np.random.default_rng(3).normal(0,1,(1024,1536)).astype(F); gr=cv2.GaussianBlur(gr,(0,0),.8)*5
    fe=frameM|eyeO; al=np.where((rr>236)&(cc<420),cv2.GaussianBlur(fe.astype(F),(0,0),2.2),np.where(cc>655,cv2.GaussianBlur(fe.astype(F),(0,0),2.4),cv2.GaussianBlur(fe.astype(F),(0,0),1.0)))[...,None]; dn=lambda I,k: np.roll(I,k,0); fs=frameM.astype(F); shd=np.clip(cv2.GaussianBlur(np.maximum(dn(fs,2),dn(fs,4)),(0,0),1.8),0,1)*(cc<420)*ss(270,262,rr)*np.where(rr>232,0.,np.where(np.abs(cc-305.5)<11,.62,.5)); shd=cv2.GaussianBlur(shd.astype(F),(0,0),1.5); return (((o+gr[...,None])*al+np.where(fe[...,None],o,I)*(1-al))*(1-shd[...,None]*np.array((.40,.34,.22),F))).astype(F)
MASK=dict(head=hm&~eyeD,arm=skin&(rr>430),shirt=shirt,jeans=jean,upper=shoe)
def source(n):
    m=MASK[n].astype(np.uint8); m=cv2.erode(m,ker(2)) if n=='arm' else m; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,ker(1)); I=ref.copy()
    if n=='head': I=underlay(); m=HM.astype(np.uint8)
    # grow colours outwards from the eroded mask
    e=cv2.erode(m,ker(1 if n in('head','arm') else 2)); e=np.where((rr>328)&(n=='head'),cv2.erode(m,ker(3)),e).astype(np.uint8); A=I.astype(F)*e[...,None]; w=e.astype(F); o=A.copy(); fl=w.copy()
    for s in(1.2,2.5,5,12,30):
        a=cv2.GaussianBlur(A,(0,0),s); b=cv2.GaussianBlur(w,(0,0),s); t=(fl==0)&(b>.02); o[t]=a[t]/b[t][:,None]; fl[t]=1
    out=cv2.distanceTransform((1-m).astype(np.uint8),cv2.DIST_L2,5); val=np.where((rr>318)&(n=='head'),ss(42,30,out),ss(10,6,out) if n in('head','arm') else ss(3.6,1.4,out)).astype(F)
    if n=='head': inn=cv2.distanceTransform((~eyeO).astype(np.uint8),cv2.DIST_L2,5); val=ss(3.5,1.5,cv2.distanceTransform((1-(HM|eyeO)).astype(np.uint8),cv2.DIST_L2,5)) if False else val; val*=1
    big=cv2.resize(o,None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC); big=big+.55*(big-cv2.GaussianBlur(big,(0,0),2.2)); big=np.clip(big,0,255)
    for k,(a,b) in dict(F=(0,560),S=(560,1010),B=(1010,1536)).items():
        fn=f'gain_{n}_{k}.npy'
        if os.path.exists(fn): gn=np.load(fn); big[:,a*UP:b*UP]*=cv2.resize(gn,(1536*UP,1024*UP),interpolation=cv2.INTER_LINEAR)[:,a*UP:b*UP]
    pk=big.max(2); big*=np.minimum(1,251/np.maximum(pk,1))[...,None]
    return np.clip(big,0,255).astype(F),cv2.resize(val,None,fx=UP,fy=UP,interpolation=cv2.INTER_LINEAR)
def samp(I,u,r): return map_coordinates(I,[np.clip((r+.5)*UP-.5,0,1024*UP-1),np.clip((u+.5)*UP-.5,0,1536*UP-1)],order=1)
def project(q,nn,src,Z,pitch,shared,hdp=False):
    big,val=src; sg=np.where(q[:,0]<0,-1.,1.); C=np.zeros((len(q),3),F); W=np.zeros(len(q),F); hd=hdp; ax,y,r=np.abs(q[:,0]),q[:,1],q[:,2]; qs,ns=q*np.c_[sg,sg*0+1,sg*0+1],nn*np.c_[sg,sg*0+1,sg*0+1]
    dF,dS,dB=[(n_*vdir(k,pitch)).sum(1) for k,n_ in(('F',nn),('S',ns),('B',nn))]
    if hd:
        fl_=np.interp(r,[238,250,280],[58,48,40]); nose=ss(36,30,ax)*ss(694,684,y)*ss(212,220,r)*ss(275,268,r)*(1-ss(660,666,y)*ss(236,242,r)*ss(.10,.28,dF)); face=ss(fl_+12,fl_,ax)*ss(726,708,y)*ss(184,194,r)*ss(312,300,r); Nn=(ax-89.2)*.974-(y-768)*.225+np.maximum(r-236,0)*.2; ear=ss(-6.5,-3.5,Nn)*ss(80,85,ax)*ss(748,755,y)*ss(834,824,y)*ss(208,214,r)*ss(300,293,r)
        qf=ss(95,91,ax)*ss(.22,.45,dF)*ss(274,262,r)*ss(.70,.45,dS)*ss(768,759,y); lbf=ss(272,277,r)*ss(778,772,y)
    else: qf=face=ear=lbf=nose=np.zeros(len(q))
    hand=ss(612,626,r) if shared else np.zeros(len(q))
    for k,d in(('F',dF),('S',dS),('B',dB)):
        p=view(qs if k=='S' else q,k,pitch); z=samp(Z[k],p[:,0],p[:,1]); p[:,0]+=(4.0*ear*ss(777,770,y)*ss(260,268,r)*ss(.05,.45,dF) -4.2*ss(648,668,y)*ss(36,33,ax)*ss(684,676,y)*ss(238,246,r)*ss(276,270,r) if k=='S' and hd else 0); 
        tol=1+3*ear*(k=='S')+1.2*face*(k=='F')+4*hand; vis=ss(4.0*tol,1.8*tol,z-p[:,2])
        if k=='F': w=np.where(face>0,(1-face)*1.8*np.clip(d,0,1)**2.2*ss(.08,.28,d)+face*3*ss(-.18,.02,d),1.8*np.clip(d,0,1)**2.2*ss(.08,.28,d) if hd else 1.8*np.clip(d,0,1)**(2.4 if CUR=='shirt' else 1.4)*ss(0,.12,d)+.03*(d>-.25))*(1-.9*nose*ss(.60,.86,dS)*ss(.50,.24,dF))*(1-.96*ear*(1-qf)*(1-np.maximum(ss(.58,.34,dS)*ss(.28,.55,dF)*ss(774,782,y),0*lbf)))
        elif k=='S': w=(np.clip(d,0,1)**2*(1+1.4*ss(.45,.15,dB)) if CUR=='shirt' else np.clip(d,0,1)**3*(1-ss(.18,.40,dB)*ss(745,730,r) if CUR=='jeans' else 1))*ss(.10,.32,d)*(1-face*ss(.02,.16,dF))+nose*1.6*ss(.60,.86,d)*ss(.50,.24,dF); w=np.maximum(w*(1-ear*ss(.5,.25,d)*ss(.3,.6,dF)),ear*(1-.9*qf)*ss(-.2,.05,d)*(1-.93*np.maximum(ss(.58,.34,d)*ss(.28,.55,dF)*ss(774,782,y),0*lbf)))
        else: w=(.7*np.clip(d,0,1)**4 if hd else 1.3*np.clip(d,0,1)**(2.4 if CUR=='shirt' else 1.4)*ss(0,.12,d)+.03*(d>-.25))*np.where(hd,ss(.10,.32,d),1)*(1-ear*ss(.08,.25,dS))
        if shared and k=='S': w=w*(1-hand+hand*4*ss(.22,.52,d))
        if shared and k=='B': w=w*(1-hand+hand*2.2*ss(.15,.55,d))
        if shared and k=='F': w=w*(1-hand+hand*2.2*ss(.15,.55,d))
        if k=='S' and CUR in('shirt','jeans'): sl_=ss(93,100,ax)*ss(505,495,r); w=w*(sl_+(1-sl_)*samp(AF,p[:,0],p[:,1]))
        w=(w*vis*samp(val,p[:,0],p[:,1])).astype(F); i=w>1e-4
        for c in range(3): C[i,c]+=w[i]*samp(big[...,2-c],p[i,0],p[i,1])
        W+=w
    return C/np.maximum(W,1e-6)[:,None],W
def rasta(uv,f,A,N):
    T=np.ascontiguousarray(np.concatenate([np.concatenate([np.concatenate([uv[:,k],A[f[:,k]]],1)[:,None] for k in t],1) for t in((0,1,2),(0,2,3))]).astype(F)); o=np.zeros((N,N,6),F); m=np.zeros((N,N),np.uint8)
    lib.rast(T.ctypes.data_as(ctypes.c_void_p),len(T),N,o.ctypes.data_as(ctypes.c_void_p),m.ctypes.data_as(ctypes.c_void_p)); return o,m>0
def headpost(QP,NP,out,b,x,y,r,lm,gl,rt_,tn,cv_):
    s1=lambda I,u,r_:map_coordinates(I,[np.clip(r_,0,1023),np.clip(u,0,1535)],order=1); pS_=view(QP*np.c_[np.sign(QP[:,0]),QP[:,0]*0+1,QP[:,0]*0+1],'S'); pF_=view(QP,'F'); sd_=np.abs(NP[:,0]); ax_,yy,rr_=np.abs(QP[:,0]),QP[:,1],QP[:,2]
    zz=ss(82,50,ax_)*ss(742,690,yy)*ss(204,226,rr_)*ss(318,280,rr_)*ss(.30,.85,sd_)*ss(660,664,pS_[:,0]+30*(rr_>222)); rt3=np.stack([np.clip(s1(gl[...,2-c],pS_[:,0],pS_[:,1])/np.maximum(s1(gl[...,2-c],pF_[:,0],pF_[:,1]),20),.8,1.5) for c in range(3)],1); zz=zz*(1-ss(11,16,ax_)*ss(40,34,ax_)*ss(240,246,rr_)*ss(274,268,rr_)*(yy<690)); out=out*(1+(rt3-1)*(.72*zz*(1-ss(38,44,ax_)*ss(232,240,rr_)*ss(325,300,rr_))*(1-ss(40,34,ax_)*ss(694,684,yy)*ss(212,220,rr_)*ss(275,268,rr_)))[:,None])
    dS_=(NP*np.c_[np.sign(QP[:,0]),QP[:,0]*0+1,QP[:,0]*0+1])@np.array(vdir('S')); dF_=NP@np.array(vdir('F')); fh_=ss(196,184,rr_)*ss(120,132,rr_)*ss(765,735,yy)*ss(.12,.3,sd_); fh_=np.maximum(fh_,ss(38,44,ax_)*ss(86,78,ax_)*ss(232,240,rr_)*ss(325,300,rr_)*ss(742,732,yy)*ss(.12,.3,sd_)); wS_=np.clip(dS_,0,1)**3; wF_=1.8*np.clip(dF_,0,1)**2.2; bf_=.85*wS_/(wS_+.45*np.clip(dF_,0,1)**3+1e-3); out=out*np.clip(rt3,.88,1.28)**(((bf_-wS_/(wS_+wF_+1e-3))*fh_)[:,None]); nm_=ss(36,30,ax_)*ss(694,684,yy)*ss(212,222,rr_)*ss(262,254,rr_); a_=ss(.60,.86,dS_)*ss(.50,.24,dF_)*(1-ss(660,666,yy)*ss(236,242,rr_)*ss(.10,.28,dF_)); c3=np.clip(dS_,0,1)**3; be=.9*c3/(c3+.8*np.clip(dF_,0,1)**3+1e-3); rl=np.clip(rt3,.85,1.4); out=out*rl**((be-a_)*nm_)[:,None]
    pS=view(QP*np.c_[np.sign(QP[:,0]),QP[:,0]*0+1,QP[:,0]*0+1],'S'); ax_,yy,rr_=np.abs(QP[:,0]),QP[:,1],QP[:,2]
    nz=ss(34,29,ax_)*ss(688,680,yy)*ss(228,236,rr_)*ss(268,262,rr_)*ss(.55,.80,np.abs(NP[:,0])); RR=map_coordinates(rt_,[np.clip((pS[:,1]+.5)*UP-.5,0,1024*UP-1),np.clip((pS[:,0]+.5-560)*UP-.5,0,450*UP-1)],order=1); out=out*(1+(RR-1)*nz*0)[:,None]
    er2=(1-ss(.30,.50,dS_)*ss(778,768,yy))*ss(.25,.50,dF_)*ss(.95,.70,dS_)*ss(228,242,rr_)*ss(284,268,rr_)*ss(742,750,yy)*(yy<812)*ss(84.5,87.5,ax_)*ss(104,99,ax_); er2=er2*0
    wg=ss(20,24,ax_)*ss(42,37,ax_)*ss(228,238,rr_)*ss(272,264,rr_)*ss(648,654,yy)*ss(688,680,yy); cz=ss(.10,.55,cv_)*wg*ss(.42,.12,dF_); out=out*(1-cz[:,None]*np.array((.20,.38,.44)))
    gp=np.array([(669.6,239),(669.0,246),(667.0,250.5),(662.5,254.0),(655.5,256.4),(649,257.6)],float); dg=np.full(len(out),99.)
    zi=np.nonzero(wg>0)[0]; qg=pS_[zi][:,:2]; dg_=np.full(len(zi),99.)
    for i in range(len(gp)-1): e_=gp[i+1]-gp[i]; t_=np.clip(((qg-gp[i])@e_)/(e_@e_),0,1); dg_=np.minimum(dg_,np.linalg.norm(qg-gp[i]-t_[:,None]*e_,axis=1))
    dg[zi]=dg_; wz=np.exp(-(np.maximum(dg-.8,0)/3.4)**2)*ss(16,21,ax_)*ss(.12,.35,dS_)*ss(.62,.25,dF_)*wg.clip(0,1); out=out*(1-wz[:,None]*np.array((.19,.37,.41)))
    kp=np.isin(lm,(1,2)).astype(F); dp=y-(651+.011*x**2); kp=np.maximum(kp,(lm==7)*ss(2,6,dp)); kp=np.maximum(kp,(np.abs(r-ML(x)-.3)<1.0)*(np.abs(x)<37)*(y<690)*.0)
    for s in(-1,1):
        u=(x-s*37.5)*s; top=220.5+lids.top(u); bot=220.5+lids.bot(u); op=np.maximum(np.maximum(top-r,r-bot),np.maximum(-17.4-u,u-18.0)); up=r<222+.05*u
        kp=np.maximum(kp,(y<706)*(np.abs(u)<30)*np.where(up,ss(1.9,1.1,op),ss(1.0,.3,op))*ss(17.4,15.5,u)*ss(-18.5,-16.8,u))
    out=out*(1-kp[:,None])+b*kp[:,None]; cav=(lm==7)*ss(7,30,dp); out=out*(1-cav[:,None]*np.array((.42,.50,.46)))
    for s in(-1,1):
        if s<0:
            aw=np.abs(QP[:,0]); er_=np.isin(lm,(5,6)); nx_=NP[:,0]*np.sign(QP[:,0]); tone=np.array((222,126,94),F)*(.60+.42*np.clip(.55*nx_-.35*NP[:,2]+.45*np.abs(NP[:,1])+.35,0,1)*ss(82,98,aw)+.10*ss(82,90,aw))[:,None]; bk=np.maximum(er_*1.,np.isin(lm,(3,4))*ss(.15,.55,NP[:,1])*ss(800,808,y)); out=out*(1-bk[:,None])+tone*bk[:,None]
            sku=(~np.isin(lm,(3,4,5,6)))&(aw>74)&(y>770)&(y<830)&(r>206)&(r<300); eo_=np.array([(603,560),(622,538),(660,526),(700,536),(733,573),(747,630),(737,690),(704,744),(655,784),(600,796),(561,786)],float)/4+np.array([630,90.]); mk=np.zeros((1024*2,1536*2),np.uint8); cv2.fillPoly(mk,[np.round(eo_*2).astype(np.int32)],1); dd=cv2.distanceTransform(1-mk,cv2.DIST_L2,5)/2; di=map_coordinates(dd,[np.clip(QP[:,2]*2,0,2047),np.clip(QP[:,1]*2,0,3071)],order=1); w_=sku*ss(7.5,2.5,di)*ss(772,790,y); pc=np.array([795.,256.]); dv=np.c_[QP[:,1],QP[:,2]]-pc; rho=np.hypot(*dv.T)+1e-6; an_=np.arctan2(dv[:,1],dv[:,0]); e2=eo_-pc; ea_=np.arctan2(e2[:,1],e2[:,0]); od_=np.argsort(ea_); Rb_=np.interp(an_,ea_[od_],np.hypot(*e2.T)[od_],period=2*np.pi); q_=pc+dv/rho[:,None]*np.maximum(rho,Rb_+7)[:,None]
            sm_=np.stack([map_coordinates(gl[...,2-c],[q_[:,1],q_[:,0]],order=1) for c in range(3)],1); out=out*(1-w_[:,None])+sm_*(1-.14*ss(6,0,di))[:,None]*w_[:,None]
        if s<0: lo=np.isin(lm,(3,4))*ss(281,285,r)*(y<776); lu=out@np.array([.299,.587,.114],F); dk=lo*ss(150,120,lu); out=out+(np.array((226,136,106),F)-out)*(.85*dk)[:,None]
        u=(x-s*37.5)*s; top=220.5+lids.top(u); fr=(y<700)*(np.abs(u)<19); wr=ss(8.5,5.5,top-r)*(top>r-1.5)*ss(-17,-11,u)*ss(17,11,u)*fr; out=out*(1-wr[:,None]*np.array((.0,.11,.20),F)); cr_=np.exp(-((top-r-4.2)/1.15)**2)*ss(-16,-9,u)*ss(15,9,u)*fr; out=out*(1-cr_[:,None]*np.array((.17,.27,.32),F)); la=np.exp(-((top-r-.7)/1.7)**2)*ss(-19,-14.5,u)*ss(18.5,14.5,u)*fr*(NP@np.array(vdir('F'))>.05); out=out+(np.array((58,32,25),F)-out)*(.45*la)[:,None]
        sh=np.exp(-(np.maximum(top-r-1,0)/3.2)**2)*(top>r)*ss(-20,-10,u)*ss(20,12,u)*fr; out=out*(1-.16*sh[:,None]*np.array((.8,1,1.1),F)); ez=np.exp(-(np.maximum(np.hypot(u/23,(r-219)/17)-.6,0)/.35)**2)*(y<722); out=out*(1+ez[:,None]*np.array((.035,.0,-.10),F))
    return out
CUR=''; AF=None
def run(n,T):
    global CUR,AF; CUR=n
    t0=time.time(); pitch=E0; hdp=n=='head'; T_={a:b for a,b in T.items() if n!='head' or a=='cabeca'}; Z={k:zbuf(T_,k,pitch) for k in 'FSB'}; src=source(n)
    if n in('shirt','jeans'):
        za=zbuf({a_:b_ for a_,b_ in T.items() if 'braco' in a_},'S',pitch)>-1e8; dz=cv2.distanceTransform((~za).astype(np.uint8),cv2.DIST_L2,5)/UP; dz[:,:560*UP]=99; dz[:,1010*UP:]=99; AF=ss(1,17,dz).astype(F)
    d=np.load(n+'_fin.npz'); v,f,uv,L=d['v'],d['f'],d['uv'],d['lab']; q=world(v); nv=np.zeros_like(q); fn_=np.cross(q[f[:,2]]-q[f[:,0]],q[f[:,3]]-q[f[:,1]])
    for k in range(4): np.add.at(nv,f[:,k],fn_)
    nv/=np.linalg.norm(nv,axis=1)[:,None]+1e-9
    if (nv*(q-q.mean(0))).sum()<0: nv=-nv
    base=cv2.imread(f'base_{n}_col.png'); N=base.shape[0]
    # vertex colours + diffusion for what no view sees
    C,W=project(q,nv,src,Z,pitch,n=='arm',hdp); ok=W>.45
    if n=='head': ok&=~((np.abs(np.abs(v[:,0])-42)<34)&(v[:,2]>174)&(v[:,2]<206)&(v[:,1]<735)&(C@np.array([.299,.587,.114],F)<150)); bad=np.unique(f[np.isin(L,(1,2,7))]); ok[bad]=False
    ed=np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)]); A=sp.coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(len(v),)*2).tocsr(); A=((A+A.T)>0).astype(float); D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)); A=D@A
    X=np.where(ok[:,None],C,C[ok].mean(0)); w=ok.astype(float); Y=X*w[:,None]; ww=w.copy()
    for it in range(400): Y=A@Y; ww=A@ww; t=(ww>1e-6)&(w==0)&(~ok); X[t]=Y[t]/ww[t][:,None]; Y=np.where(ok[:,None],X,Y); ww=np.where(ok,1,ww)
    Df=X
    for it in range(60): Df=np.where(ok[:,None],X,A@Df)
    o,m=rasta(uv,f,np.c_[q,nv],N); QP,NP=o[m][:,:3].astype(F),o[m][:,3:].astype(F); NP/=np.linalg.norm(NP,axis=1)[:,None]+1e-9
    lb=np.zeros((len(v),3))
    s_=np.stack([map_coordinates(cv2.GaussianBlur(base,(0,0),N/500)[...,2-c].astype(F),[np.clip((1-uv[...,1].ravel())*N-.5,0,N-1),np.clip(uv[...,0].ravel()*N-.5,0,N-1)],order=1) for c in range(3)],1).reshape(-1,4,3); cn=np.zeros(len(v))
    for k in range(4): np.add.at(lb,f[:,k],s_[:,k]); np.add.at(cn,f[:,k],1)
    lb/=cn[:,None]; o2,_=rasta(uv,f,np.c_[Df,lb],N); DF,LB=o2[m][:,:3],o2[m][:,3:]
    PC=np.zeros((len(QP),3),F); PW=np.zeros(len(QP),F)
    for a in range(0,len(QP),2000000): PC[a:a+2000000],PW[a:a+2000000]=project(QP[a:a+2000000],NP[a:a+2000000],src,Z,pitch,n=='arm',hdp)
    if n in('shirt','jeans'):
        sf=np.abs(NP[:,0]); g_=(sf>.75)&(PW>.5)&(QP[:,2]>(470 if n=='shirt' else 640)); g2=(PW>.6)&(QP[:,2]>(470 if n=='shirt' else 640))&(QP[:,2]<(600 if n=='shirt' else 800)); md=.25*np.median(PC[g_],0)+.75*np.median(PC[g2],0); nI=cv2.GaussianBlur(np.random.default_rng(7).normal(0,1,(N,N)).astype(F),(0,0),N/900); nI=(nI/nI.std())[m]; md=md*1.06*(1+.055*nI[:,None]); ws=(ss(.30,.60,sf)*ss(440,470,QP[:,2])*(np.sign(NP[:,0])==np.sign(QP[:,0]))*(ss(790,770,QP[:,2]) if n=='jeans' else 1))[:,None]; ws=ws if n=='jeans' else (ss(.18,.60,sf)*ss(440,470,QP[:,2])*(np.sign(NP[:,0])==np.sign(QP[:,0])))[:,None]
        if n=='shirt':   # cloth hidden by the arm: real cloth from the chest, same height, turned to the side
            u=305.5+(QP[:,1]-770)*.85; big=src[0]; g_l=cv2.GaussianBlur(big,(0,0),9*UP); T3=np.stack([samp(big[...,2-c],u,np.clip(QP[:,2],398,604)) for c in range(3)],1); L3=np.stack([samp(g_l[...,2-c],u,np.clip(QP[:,2],398,604)) for c in range(3)],1); md=np.median(PC[g2],0)*.97*np.clip(T3/np.maximum(L3,8),.6,1.5); del g_l,T3,L3
        DF=DF*(1-ws)+md*ws
    b=base[m][:,::-1].astype(F); K=np.clip((b.mean(1)+3)/(LB.mean(1)+3),.72,1.3)[:,None]; t=(ss(.02,.30,PW) if n=='arm' else ss(.02,.5 if n in('shirt','jeans') else .12,PW))[:,None]; K=1+(K-1)*(n!='head'); out=DF*K*(1-t)+PC*t
    if n=='head':
        gl=cv2.GaussianBlur(cv2.resize(src[0],(1536,1024),interpolation=cv2.INTER_AREA),(0,0),3.5); gS=src[0][:,560*UP:1010*UP].mean(2).astype(F); lo_=cv2.GaussianBlur(gS,(0,0),5*UP); rt_=np.clip(gS/np.maximum(lo_,1),.5,1.04); tn=np.median(src[0][228*UP:280*UP,820*UP:834*UP].reshape(-1,3),0)[::-1]; del src,Z,gS,lo_,PC,DF,LB,o,o2,K,t
        hv=((A@q-q)*nv).sum(1)
        for _ in range(2): hv=.4*hv+.6*(A@hv)
        z_=(np.abs(q[:,0])>22)&(np.abs(q[:,0])<40)&(q[:,2]>236)&(q[:,2]<266)&(q[:,1]<684); print('curv',np.percentile(hv[z_],[1,10,50,90,97,99.5]).round(3)); hv=hv/max(np.percentile(hv[z_],99),1e-6)
        o3,_=rasta(uv,f,np.c_[v,hv,hv,hv],N); V3=o3[m][:,:3]; CV=o3[m][:,3]; del o3; lm=np.full((N,N),255,np.uint8); pts=uv*[N,-N]+[0,N]-.5
        for i in range(len(f)): cv2.fillConvexPoly(lm,np.round(pts[i]).astype(np.int32),int(L[i]))
        un=lm==255; dd_,lb_=cv2.distanceTransformWithLabels(un.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); tb=np.zeros(lb_.max()+1,np.uint8); tb[lb_[~un]]=lm[~un]; lm=np.where(un&(dd_<6),tb[lb_],lm); print('sem rotulo',round((un&m).sum()/m.sum(),4)); del dd_,lb_,un
        lm=lm[m]; QP=QP.astype(F); NP=NP.astype(F); out=out.astype(F)
        for a in range(0,len(QP),1500000):
            s_=slice(a,a+1500000); out[s_]=headpost(QP[s_].astype(float),NP[s_].astype(float),out[s_].astype(float),b[s_],V3[s_,0].astype(float),V3[s_,1].astype(float),V3[s_,2].astype(float),lm[s_],gl,rt_,tn,CV[s_].astype(float))
    if n=='upper':
        lw=np.array([.299,.587,.114],F); lu=out@lw; k_=ss(926,931,QP[:,2]); out=out*(1-k_+k_*np.minimum(1,52/np.maximum(lu,1)))[:,None]
    if n=='arm':
        sd=(NP*vdir('S',0)).sum(1); gd=(PW>.6)&(sd>.3); k=np.median(PC[gd],0)/np.median(b[gd],0); nb=NP@np.array(vdir('B'),F); nf=NP@np.array(vdir('F'),F); fc_=np.maximum(np.maximum(nb,nf),sd); h=np.maximum(ss(.25,.02,PW)*.9,ss(.24,.04,fc_)*ss(470,500,QP[:,2]))[:,None]; wl=ss(640,648,QP[:,2])[:,None]; sk=(LB*(1-wl)+b*wl)*k*np.array((1.,.965,.95),F)*(.92+.08*ss(.0,.5,sd))[:,None]*(1-ss(676,704,QP[:,2])[:,None]*np.array((.10,.18,.22),F)); hh=(.62*ss(618,640,QP[:,2])*ss(.35,.0,sd))[:,None]; sk=sk*(1-hh)+DF*hh; lw=np.array([.299,.587,.114],F); lg=np.clip((sk@lw)*.97/np.maximum(out@lw,20),1,2.6)**(1.0*np.where(QP[:,2]>622,.75*ss(.45,.15,fc_),ss(622,600,QP[:,2])*ss(.92,.52,fc_)+(1-ss(622,600,QP[:,2]))*.75*ss(.45,.15,fc_))*ss(470,500,QP[:,2])*ss(.55,.25,sd)); h=np.maximum(h,(ss(1.12,1.55,lg)*.95)[:,None]); out=np.minimum(out*lg[:,None],252)*(1-h)+sk*h; dk=ss(610,626,QP[:,2])*ss(.86,.68,(out@lw)/np.maximum(sk@lw,1)); out=out+(sk*.93-out)*((.8*ss(.62,.35,fc_))*dk)[:,None]; pg=np.clip(((b*k)@lw)/np.maximum(out@lw,25),1,2.2)**(.62*ss(628,650,QP[:,2])*ss(.45,.05,sd)*ss(.85,.35,nf)); out=np.minimum(out*pg[:,None]*(1+(pg-1)[:,None]*np.array((-.05,.03,.07))),250); u_=ss(484,474,QP[:,2])[:,None]; out=out*(1-u_)+sk*u_*(.50+.50*ss(466,486,QP[:,2]))[:,None]
    I=np.zeros((N,N,3),F); I[m]=out[:,::-1]; mk=m.astype(F)
    for k in(3,3,5,7,11,15):
        w=cv2.blur(mk,(k,k)); bb=cv2.blur(I*mk[...,None],(k,k)); z=(mk==0)&(w>0); I[z]=bb[z]/w[z][:,None]; mk[z]=1
    cv2.imwrite(f'tex_{n}_col.png',np.clip(I,0,255).astype(np.uint8)); print('proj',n,round((PW>.3).mean(),2),round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    T=glb('../out/elemarzinho_jogo.glb')
    for n in sys.argv[1:]: run(n,T)
