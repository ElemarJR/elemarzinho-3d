import os; AQUI=os.path.dirname(os.path.abspath(__file__))
import numpy as np,cv2,ctypes,sys,time
from scipy.ndimage import map_coordinates,gaussian_filter
from head import ML
import lids
F=np.float32
lib=__import__('rapido').abrir('rast')
def raster(n,N):
    d=np.load(n+'_fin.npz'); v,f,uv=d['v'],d['f'],d['uv']
    nn=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); vn=np.zeros_like(v)
    for k in range(4): np.add.at(vn,f[:,k],nn)
    vn/=np.linalg.norm(vn,axis=1)[:,None]
    T=[];LB=[]
    for q in((0,1,2),(0,2,3)):
        T.append(np.concatenate([np.concatenate([uv[:,k],v[f[:,k]],vn[f[:,k]]],1)[:,None] for k in q],1))
    T=np.ascontiguousarray(np.concatenate(T).astype(F)); lab=np.r_[d['lab'],d['lab']]
    out=np.zeros((N,N,6),F);m=np.zeros((N,N),np.uint8)
    lib.rast(T.ctypes.data_as(ctypes.c_void_p),len(T),N,out.ctypes.data_as(ctypes.c_void_p),m.ctypes.data_as(ctypes.c_void_p))
    # label map
    L=np.full((N,N),255,np.uint8)
    pts=(uv*[N,-N]+[0,N]-.5)
    for i in range(len(f)): cv2.fillConvexPoly(L,np.round(pts[i]).astype(np.int32),int(d['lab'][i]))
    L=np.where((L==255)&(m>0),cv2.erode(L,np.ones((15,15),np.uint8)),L)
    a3=np.linalg.norm(nn,axis=1).sum()/2; w=uv; auv=np.abs(np.cross(np.c_[w[:,2]-w[:,0],np.zeros(len(w))],np.c_[w[:,3]-w[:,1],np.zeros(len(w))])[:,2]).sum()/2
    return out,m,L,np.sqrt(a3/auv)/N
rng=np.random.default_rng(7); NZ=rng.random((64,64,64)).astype(F)
def noise(p,scale,oc=1,st=(1,1,1),seed=0):
    o=np.zeros(len(p[0]),F);a=1;t=0
    for i in range(oc):
        c=np.stack([(q/(scale*s)+17.3*seed+5.1*i).astype(F) for q,s in zip(p,st)]); 
        c=np.mod(c,64); o+=a*map_coordinates(NZ,c,order=1,mode='grid-wrap',output=F); t+=a; a*=.5; scale/=2
    return o/t-.5
def noise2(U,V,su,sv,seed=0):
    c=np.stack([np.full(len(U),seed*3.7%64,F),np.mod(U/su,64).astype(F),np.mod(V/sv,64).astype(F)]); return map_coordinates(NZ,c,order=1,mode='grid-wrap',output=F)-.5
g=lambda d,s:np.exp(-(d/s)**2)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Paint:
    def __init__(s,n,N):
        s.n,s.N=n,N; o,m,L,s.d=raster(n,N); s.m=m>0; s.x,s.y,s.r,s.nx,s.ny,s.nr=(o[...,i][s.m] for i in range(6)); s.L=L[s.m]; rr,cc=np.nonzero(s.m); s.U=(cc*s.d).astype(F); s.V=(rr*s.d).astype(F)
        k=len(s.x); s.c=np.zeros((k,3),F); s.h=np.zeros(k,F); s.ro=np.full(k,.5,F); print(n,N,'texel',s.d,k)
    def mix(s,w,col): s.c+=(np.array(col,F)-s.c)*np.clip(w,0,1)[:,None]
    def mul(s,k): s.c*=k[:,None].astype(F)
    def save(s,NN=None,nstr=1.0,q=93):
        N=s.N; C=np.zeros((N,N,3),np.uint8); C[s.m]=np.clip(s.c,0,255); H=np.zeros((N,N),F); H[s.m]=s.h; R=np.zeros((N,N),np.uint8); R[s.m]=np.clip(s.ro*255,8,255)
        mk=s.m.astype(np.uint8)
        # height pad then gradients
        def pad(I,it=5):
            m=mk.copy(); I=I.copy()
            for k in(3,3,5,7,11,15)[:it+1]:
                w=cv2.blur(m.astype(F),(k,k)); b=cv2.blur((I.astype(F)*(m[...,None] if I.ndim==3 else m)),(k,k)); z=(m==0)&(w>0); 
                I[z]=(b[z]/(w[z][:,None] if I.ndim==3 else w[z])); m[z]=1
            return I
        H=pad(H,2); gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8/s.d; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8/s.d
        e=cv2.erode(mk,np.ones((3,3),np.uint8)); gx*=e;gy*=e
        n=np.stack([-gx*nstr,gy*nstr,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=2)[...,None]; Nn=((n*.5+.5)*255).round().astype(np.uint8)
        C=pad(C);R=pad(R); w=lambda k,I:cv2.imwrite(f'tex_{s.n}_{k}.png',I)
        w('col',C[...,::-1]); NN=NN or N
        if NN!=N: Nn=cv2.resize(Nn,(NN,NN),interpolation=cv2.INTER_AREA)
        w('nrm',Nn[...,::-1]); w('rgh',cv2.resize(R,(2048,2048) if N>=2048 else (N,N),interpolation=cv2.INTER_AREA))
def pline(px,pr,pts):
    pts=np.array(pts,F); D=np.full(len(px),1e9,F); S=np.zeros(len(px),F); sg=np.zeros(len(px),F); L=0
    for a,b in zip(pts[:-1],pts[1:]):
        d=b-a; l=np.sqrt(d@d); t=np.clip(((px-a[0])*d[0]+(pr-a[1])*d[1])/(l*l+1e-9),0,1); q=np.hypot(px-a[0]-t*d[0],pr-a[1]-t*d[1]); u=q<D; D[u]=q[u]; S[u]=(L+t*l)[u]; L+=l
    return D,S
def spl(p,n=40):
    from sdf import smooth_pts
    return smooth_pts(p,n)
def stitches(P,D,S,w,col,per=3.4,ln=2.4,wd=.42,hgt=.35,groove=.25,cw=1.0):
    ph=np.abs(np.mod(S,per)-per/2); on=(1-ss(ln/2-.3,ln/2+.15,ph))*(1-ss(wd-.12,wd+.18,D))*w
    P.h+=(-groove*g(D,.9)*w).astype(F); P.h+=(on*hgt*np.sqrt(np.clip(1-(D/(wd+.2))**2,0,1))).astype(F); P.mul(1-.22*g(D,1.1)*w); P.mix(on*cw,col)
# ---------------------------------------------------------------- brows
def browmap(K=10):
    W,Hh=170*K,40*K; im=np.zeros((Hh,W),np.uint8); r=np.random.default_rng(3); im2=np.zeros((Hh,W),F)
    top=np.array([(19.5,189.5),(24,186.2),(31,184.8),(39,183.8),(47,182.9),(54,183.6),(61,187.0),(69,193.6),(76,199.5)]); bot=np.array([(19.5,196.5),(24,199.5),(31,200.4),(39,200.4),(47,200),(54,199.6),(61,199.6),(69,200.4),(76,202.4)])
    for sgn in(-1,1):
        for i in range(1900):
            t=r.random()**.92; q=r.random(); x=18.5+t*56; yt=np.interp(x,top[:,0],top[:,1]); yb=np.interp(x,bot[:,0],bot[:,1]); y=yt+(yb-yt)*q
            dy=np.interp(x+4,top[:,0],(top[:,1]+bot[:,1])/2)-np.interp(x,top[:,0],(top[:,1]+bot[:,1])/2)
            an=np.arctan2(dy,4); an+= (-(1-t)**2*1.05 if q>.25 else -(1-t)**2*.7) + (q-.5)*-.45*t + r.normal(0,.13)
            l=(4.2+2.6*r.random())*(1-.25*t); n=7; p=[]; 
            for k in range(n+1): u=k/n; a2=an+u*.30; p.append((x+l*u*np.cos(a2),y+l*u*np.sin(a2)))
            p=np.array(p); 
            for k in range(n): 
                th=max(1,int(round((1-.75*k/n)*4.0))); A,B=p[k],p[k+1]
                cv2.line(im,(int((sgn*A[0]+85)*K),int((A[1]-168)*K)),(int((sgn*B[0]+85)*K),int((B[1]-168)*K)),int(150+105*r.random()),th,cv2.LINE_AA)
    soft=cv2.GaussianBlur(im,(0,0),K*.9); return im,soft,K
def skin(P,extra=1):
    p=(P.x,P.y,P.r); P.c[:]=(236,168,140)
    P.mul(1+.055*noise(p,34,2,seed=1)+.05*noise(p,7,2,seed=2)); 
    red=np.clip(noise(p,16,2,seed=3)*1.6,0,1); P.mix(red*.22,(226,140,115)); P.mix(np.clip(-noise(p,20,2,seed=4)*1.5,0,1)*.16,(240,190,158))
    sp=noise(p,1.9,1,seed=5); P.mix(ss(.40,.47,sp)*.22,(190,118,92))
    po=noise(p,1.15,2,seed=6); P.h+=.085*po+.07*noise(p,3.0,1,seed=8); P.ro[:]=.56+.10*noise(p,5,2,seed=7)
def head(N=4096):
    P=Paint('head',N); skin(P); x,y,r,L=P.x,P.y,P.r,P.L; a=np.abs(x); fr=ss(735,705,y); lab=lambda *k:np.isin(L,k)
    P.mix(.26*g(np.hypot(a-54,(r-266)*1.0),30)*ss(730,690,y),(226,118,94)); P.mix(.25*g(np.hypot(x*.8,(r-251)),17)*ss(676,655,y),(226,124,98))
    P.mix(.3*g(np.hypot(x,(r-322)*1.2),17)*ss(690,670,y),(232,146,122))
    ang=np.deg2rad(13); U_=(a-89.2)*np.sin(ang)+(y-768)*np.cos(ang); N_=(a-89.2)*np.cos(ang)-(y-768)*np.sin(ang)+np.maximum(r-236,0)*.20; em=ss(-3,11,U_)*ss(-9,-2.5,N_)*ss(1.12,.95,np.sqrt(((U_-22)/30)**2+((r-254)/38)**2))
    P.mix(.62*em,(240,140,112)); P.mix(.80*g(np.hypot((y-783)*1.05,(r-256)*.75),10)*ss(-5,-2,N_)*(a>80),(168,66,46))
    # beard shadow
    jaw=ss(270,300,r+.30*(a-40)*(a>40))*ss(352,332,r)*ss(778,745,y)*(1-.6*g(np.hypot(x,r-305),9)); mu=np.clip(g(np.abs(x)-0,30)*g(r-277,8),0,1)*ss(690,665,y); bd=np.clip(jaw+mu*.7,0,1)
    P.mix(.14*bd,(168,128,112)); st=noise((x,y,r),.8,1,seed=9); P.mix(ss(.30,.42,st)*.09*bd,(120,84,72))
    P.mix(.20*ss(318,338,r)*ss(-.1,.55,P.nr)*ss(800,770,y),(196,120,96)); P.mix(.22*ss(336,346,r)*ss(372,350,r),(200,126,102))
    # eyes surroundings
    for s in(-1,1):
        ex,ey,er=s*37.5,694.5,220.5; u=(x-ex)*s; t=np.clip((u+17)/34,0,1); top=er+lids.top(u); bot=er+lids.bot(u)
        op=np.maximum(np.maximum(top-r,r-bot),np.maximum(-17.4-u,u-18.0)); D=np.hypot(u,(r-er)*1.25); w=(y<706)*(D<34)*(~lab(3,4,5,6))
        P.mix(.34*g(D,20)*w,(212,134,112)); P.mix(.16*g(np.hypot(u,r-(er+13)),11)*w,(196,120,108))
        P.mix(.6*ss(.6,-.3,op)*w,(168,96,78))
        upl=(r<er+1.5+.05*u); P.mix(.90*ss(2.0,.5,op)*ss(-4.5,-3.2,op)*upl*(r<er+lids.top(u)+4.5)*w*ss(-17,-10,u)*ss(17.2,15.5,u),(58,34,28)); P.mix(.36*ss(1.5,.3,op)*ss(-1.2,0,op)*(~upl)*w*ss(16,13,u),(110,66,56))
        P.ro[(op<.5)&w.astype(bool)]=.28
    P.mix(1.*lab(1,2),(186,104,92))
    for s in(-1,1):
        u=(x-s*37.5)*s; op=np.maximum(220.5+lids.top(u)-r,r-220.5-lids.bot(u)); P.mix(.95*lab(1,2)*(y<693)*(np.abs(u)<17.8)*(r<220.5+lids.top(u)+2.2)*ss(-3.5,-2.0,-np.abs(220.5+lids.top(u)-r)),(62,34,27))
    # lips
    ml=ML(x); q=np.clip(1-(a/38.5)**2.2,0,1); up=ml-(4.7*q**.75+.3-1.9*g(x,3.2)+1.5*g(a-7,4)); lo=ml+10.4*np.clip(1-(a/33.5)**2.3,0,1)**.8+.2
    lip=ss(-.9,.9,r-up)*ss(-1.1,1.1,lo-r)*ss(12,6,y-(651+.011*x**2))*(a<38.5); lc=noise((x,y,r),1.7,1,st=(.6,1,4),seed=11)
    P.mix(.58*lip,(222,122,108)); P.mix(.22*lip*g(r-(ml+4.6),3)*g(x,20),(232,146,130)); P.mul(1+.10*lc*lip); P.h+=.16*lc*lip; P.ro+=(.33-P.ro)*lip*.9
    P.mix(.55*g(r-ml,.8)*(a<39)*ss(684,670,y),(116,48,42)); dp=y-(651+.011*x**2); P.mix(ss(5,12,dp)*lab(7),(112,38,36)); P.ro[(L==7)&(dp>8)]=.3
    P.mix(.5*g(np.hypot(a-38.8,r-286.0),2.2)*ss(690,680,y),(150,78,64))
    # nostrils
    for s in(-1,1):
        D=np.sqrt(((x-s*12.6)/1.1)**2+(y-655.0)**2+((r-267.3)*1.25)**2); inn=ss(4.4,3.0,D)*(r>263)*(y<664); P.mix(.70*inn,(136,64,50)); P.mix(.25*g(D,9)*(r>255),(186,98,80))
    # detail transferred from the reference sheet (ratio image, low frequencies removed)
    ref=cv2.imread(AQUI+'/../ficha.png').astype(F); rb=cv2.bilateralFilter(ref,9,22,4); lo_=cv2.GaussianBlur(rb,(0,0),17); Dm=np.clip(rb/np.maximum(lo_,20),.45,1.3); Dm=cv2.resize(Dm,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[...,::-1]
    sm=lambda c:map_coordinates(Dm[...,c],[np.clip(r*2+.5,0,2046),np.clip((x+305.5)*2+.5,0,3070)],order=1); W_=ss(-.25,-.6,P.ny)*np.clip(ss(0,16,np.interp(r,[262,285,300,320],[64,58,48,46])-a)*ss(262,272,r)*ss(334,316,r)*.72+ss(78,50,a)*ss(120,150,r)*ss(180,164,r)*.5,0,1)*(L==9)
    DD=np.stack([sm(c) for c in range(3)],1); DD=np.where((r<200)[:,None],np.minimum(DD,1.03),DD); P.c*=1+(DD-1)*W_[:,None]
    # broad skin tone from the three views (low frequency only; frame, brow and ear filled in first)
    def lowtone(cx,r0,holes,flt):
        I=ref.astype(np.uint8).copy(); M_=np.zeros(I.shape[:2],np.uint8); sk=((ref[...,2]-ref[...,0]>38)&(ref[...,2]>110)).astype(np.uint8); sk=cv2.erode(sk,np.ones((5,5),np.uint8))
        x0,x1=cx; B=sk.copy(); B[:, :x0]=0; B[:,x1:]=0
        for (a0,b0,a1,b1) in holes: B[b0:b1,a0:a1]=0
        w=B.astype(F); num=ref*w[...,None]; o=None
        for s_ in (flt,22,60):
            W2=cv2.GaussianBlur(w,(0,0),s_); N2=cv2.GaussianBlur(num,(0,0),s_)/np.maximum(W2,1e-4)[...,None]; o=N2 if o is None else np.where((W0>.12)[...,None],o,N2); W0=W2 if s_==flt else np.maximum(W0,W2)
        return cv2.GaussianBlur(o,(0,0),3)
    TF=lowtone((205,400),0,[(205,182,400,260),(195,216,228,292),(382,216,416,292)],5); TS=lowtone((632,880),0,[(632,172,700,262),(690,180,800,232),(762,214,822,296),(632,236,690,300)],6); TB=lowtone((1128,1322),0,[(1100,196,1140,292),(1312,196,1350,292)],6)
    def tk(I,xx,rr): return np.stack([map_coordinates(I[...,k],[np.clip(rr,0,1023),np.clip(xx,0,1535)],order=1) for k in(2,1,0)],1)
    rp=r-9.0*np.clip((788-y)/140,0,1.05)*ss(118,192,r)
    TS=np.clip(TS*np.array([1.07,1.05,1.05],F),0,253); cF,cS,cB=tk(TF,np.clip(x+305.5,224,386),np.clip(r,106,372)),tk(TS,np.clip(y,662,866),np.clip(rp,108,352)),tk(TB,np.clip(1225-x,1142,1308),np.clip(r,106,336))
    wF=np.clip(-P.ny,0,1)**2; wB=np.clip(P.ny,0,1)**2; wS=P.nx**2+.02; topw=np.clip(-P.nr,0,1)**2*.5; wF=wF+topw*.4;wB=wB+topw*.2;wS=wS+topw*.4; sW=(wF+wS+wB)[:,None]; LT=(cF*wF[:,None]+cS*wS[:,None]+cB*wB[:,None])/sW
    own_=(~lab(1,2,7,8))*(1-.80*em); base_=np.array((236,168,140),F); K_=np.clip(P.c/base_,.6,1.25); P.c+=(LT*.97*(1+(K_-1)*.55)-P.c)*(.80*own_)[:,None]
    # painted volume from the sheet: projected skin tones, front-facing areas not hidden by the frame
    from props import lens_in,closed_spline
    pr=cv2.GaussianBlur(cv2.bilateralFilter(ref,9,18,4),(0,0),.8); lm=np.zeros((1024,1536),np.uint8)
    for sg in(-1,1): q_=closed_spline(lens_in,120)*[sg,1]+[305.5,0]; cv2.fillPoly(lm,[np.round(q_*16).astype(np.int32)],255,cv2.LINE_AA,4)
    lm=cv2.GaussianBlur(cv2.erode(lm,np.ones((13,13),np.uint8)),(0,0),2.5)/255.
    s2=lambda I:map_coordinates(I,[np.clip(r,0,1023),np.clip(x+305.5,0,1535)],order=1)
    PC=np.stack([s2(pr[...,k]) for k in(2,1,0)],1); face=ss(0,20,np.interp(r,[262,288,305,325,340],[72,66,56,44,36])-a)*ss(259,268,r)*ss(338,322,r)*ss(-.2,-.6,P.ny); fh=ss(84,45,a)*ss(118,160,r)*ss(180,162,r)*ss(-.2,-.6,P.ny); ln=ss(57,50,a)*s2(lm.astype(F))*ss(-.15,-.5,P.ny)*(y<712)
    eye_=np.ones(len(x),F)
    for sg in(-1,1):
        u=(x-sg*37.5)*sg; t=np.clip((u+17)/34,0,1); top_=220.5+lids.top(u); bot_=220.5+lids.bot(u); op=np.maximum(np.maximum(top_-r,r-bot_),np.maximum(-17.4-u,u-18.0)); eye_*=np.where(np.abs(u)<30,ss(.9,3.4,op),1)
    # knock down the sheet's specular hits before using it as colour
    lu=PC@np.array([.299,.587,.114],F); PC=PC*np.minimum(1,214/np.maximum(lu,1))[:,None]
    nose_=ss(0,3,np.interp(r,[216,222,231,241,250,258,268],[4,6,7.5,12,20,28,34])-a)*ss(216,224,r)*ss(274,262,r)*(y<682)
    w_=np.clip(face*.70+fh*.34+ln*eye_*.70+nose_*.85,0,1)*(np.isin(L,(9,7)))*(1-ss(3,9,y-(651+.011*x**2))*(L==7)); P.c+=(PC*.985-P.c)*w_[:,None]
    P.mix(.35*g(r-ml,.7)*(a<37)*ss(684,670,y),(96,40,36))
    fo=g(np.hypot(x/52,(r-155)/38),1)*ss(-.1,-.5,P.ny); P.c*=np.stack([1-.012*fo,1-.125*fo,1-.165*fo],1); P.c*=(1-.085*ss(12,86,x)*(~lab(1,2,7)))[:,None]; tr=g(np.hypot(x-62,(r-150)*.8),30)*fr; P.c*=np.stack([1+0*tr,1-.03*tr,1-.045*tr],1)
    P.mix(.74*g(np.hypot((x+3)/8.6,(r-109.5)/4.6),1)*(P.nr<0)*(y<775),(253,238,230)); P.mix(.10*g(np.hypot((x+3)/20,(r-111)/9),1)*(P.nr<.1)*(y<775),(255,226,208)); P.mix(.80*g(np.hypot((y-775)/13,(r-113)/6),1)*(a>28),(253,232,222))
    mt=noise((x,y,r),1.5,2,seed=21)*fr+.7*noise((x,y,r),3.6,2,seed=22); P.mul(1+.055*mt); P.h+=.05*mt
    P.mix(.58*g(np.hypot(x/24,(r-321)/11),1)*fr*(y<690),(240,166,140))
    del LT,K_,cF,cS,cB,PC,TF,TS,TB
    cs=np.exp(-(np.maximum(np.abs(r-324)-9,0)/9)**2)*ss(18,34,a)*ss(735,700,y)*np.abs(P.nx); P.mul(1+.16*cs); P.c=P.c.astype(F); P.h=P.h.astype(F); import gc; gc.collect()
    # expression marks traced on the sheet (x px, row): crisp ink + groove + lit lower lip
    fz=(ss(-.05,-.35,P.ny)*(np.isin(L,(9,7)))*(y<730)).astype(F)
    def mark(pts,wd,al,col,dep,ta=.22,hi=.0,n=60,ha=.30):
        q=(spl(pts,n)-np.array([305.5,0])).astype(F); mg=wd*9+2
        ii=np.nonzero((x>q[:,0].min()-mg)&(x<q[:,0].max()+mg)&(r>q[:,1].min()-mg)&(r<q[:,1].max()+mg)&(fz>0))[0]
        if not len(ii): return
        xx,rr=x[ii],r[ii]; D,S_=pline(xx,rr,q); T=np.linalg.norm(np.diff(q,axis=0),axis=1).sum(); u_=S_/T; w=fz[ii]*np.clip(np.minimum(u_,1-u_)/ta,0,1)**.7
        def mx(k,c): P.c[ii]+=((np.array(c,F)-P.c[ii])*np.clip(k,0,1)[:,None]).astype(F)
        k=np.exp(-(D/wd)**2)*w; mx(al*k,col); P.h[ii]-=(dep*k).astype(F); mx(ha*al*np.exp(-(D/(wd*3.2))**2)*w,col)
        if hi:
            D2,_=pline(xx,rr,(q+np.array([0,wd*1.9])).astype(F)); mx(hi*np.exp(-(D2/(wd*1.3))**2)*w,(255,214,190))
    WR=(186,104,80); DK=(120,58,46)
    fz0=fz; fz=(np.isin(L,(9,0))*(y<752)).astype(F); WF=(216,134,104)
    mark([(230,173.0),(236,168.2),(246,162.6),(262,156.8),(284,153.8),(305.5,155.0),(327,154.4),(348,157.6),(365,164.0),(374,169.2),(381,175.0)],1.05,.68,WF,.5,.30,.12)
    mark([(237,178.0),(244,173.4),(254,170.0),(270,167.4),(288,170.0),(305.5,171.9),(323,170.2),(341,169.2),(357,170.8),(367,174.2),(374,179.0)],1.05,.60,WF,.44,.26,.10)
    mark([(281,146.5),(305,145),(329,146.5)],.9,.07,WF,.06,.3)
    mark([(305.6,191),(306.2,185),(308,179)],.8,.10,WF,.08,.3)
    fz=fz0
    for s in(-1,1):
        X_=lambda a_:[(305.5+s*(305.5-q0),q1) for q0,q1 in a_]
        if s==1: X_=lambda a_:[(305.5+(305.5-q0),q1) for q0,q1 in a_]
        else: X_=lambda a_:a_
        le=g(np.maximum(np.hypot((x-s*37)/27,(r-221)/19)-.45,0),.5)*fz*(y<722)*ss(196,203,r); P.c*=np.stack([1-.045*le,1-.12*le,1-.17*le],1); P.mix(.74*g(np.maximum(np.hypot((x-s*36)/23,(r-206.5+.010*(x-s*36)**2)/5.0)-.25,0),.6)*ss(197.5,202,r)*ss(212,208.0,r-.022*(x-s*37)**2)*fz*(y<722),(164,96,68)); P.mix(.55*g(np.hypot((x-s*17.5)/6,(r-216)/11),1)*fz*(a>10),(158,88,62)); P.mix(.50*g(np.maximum(np.abs(x-s*37)-9,0),5)*g(r-(210.9+.022*(x-s*37)**2),1.4)*fz,(208,138,108))
        mark(X_([(244.7,219.3),(250.5,213),(258.8,209.2),(266.3,208.3),(273.8,209.8),(281.3,215.6),(284,221.5)]),1.42,1.0,(62,24,15),.9,.12,.10,ha=.16)
        mark(X_([(247,211.0),(256.3,205.6),(268.6,204.0),(279,207.5)]),.7,.34,WR,.25,.3)
        mark(X_([(252.5,236.0),(262,237.9),(271.3,235.8),(280.5,230.6)]),1.05,1.0,(140,66,48) if s==-1 else (130,58,42),.6,.22,.14)
        mark(X_([(256,241.0),(266,241.8),(276,239.0)]),.9,.44,(170,92,70),.25,.32)
        mark(X_([(238.5,227.0),(243.5,225.4),(249.0,223.4)]),1.5,.26,(168,92,68),.12,.34)
        mark(X_([(241.0,231.0),(245.5,228.4),(249.8,225.2)]),1.5,.24,(168,92,68),.12,.34)
        pass
        # upper lash line
        mark(X_([(249.8,222.6),(254.3,216.0),(258.6,213.4),(263,212.2),(266.3,211.9),(270.7,212.5),(275,214.5),(279.2,218.0),(285.2,225.6)]),1.25,.97,(58,30,24),.0,.10,ha=.10)
        mark(X_([(251.5,223.4),(257,227.2),(266,229.9),(275,228.6),(284,226.2)]),.5,.42,(128,66,56),.0,.2)
        # smile lines
        mark(X_([(280.5,262.4),(270.6,270.6),(261.4,277.4),(257.2,282.4),(258.8,289.0)] if s==1 else [(279.5,261.0),(268.8,268.2),(258.8,274.6),(254.4,279.6),(255.8,286.6)]),1.9,.74 if s==-1 else .86,(182,100,78),1.0,.20)
        # nose wing, nostril, tip
        mark(X_([(284.6,251.0),(281,254.6),(279.9,260.5),(282.5,265.2),(287.4,266.6)]),.85,.55,(156,70,54),.4,.2)
        mark(X_([(288.0,264.0),(291,262.2),(294.6,263.0),(297.2,265.4)]),.95,.95,(70,24,18),.4,.16)
    mark([(296.8,266.2),(300.4,269.1),(305.7,270.2),(311,269.1),(314.4,266.0)],.8,.66,(140,64,50),.3,.2)
    # mouth line and lower-lip light, chin dimple
    mark([(267.8,285.2),(270.6,287.6),(274.5,289.0),(287.2,290.4),(300.6,291.4),(305.5,291.0),(313.9,290.6),(327.3,290.0),(336.0,288.6),(339.4,287.2),(342.4,285.2)],.60,.92,(116,40,32),.0,.03)
    for xs in(268.4,341.8): D_=np.hypot(x+305.5-xs,(r-286)); P.mix(.46*np.exp(-(D_/1.7)**2)*fz,(110,46,38)); P.mix(.20*np.exp(-(D_/5)**2)*fz,(166,86,66))
    P.mix(.45*g(r-296.2,1.3)*g(x,9)*fz,(255,206,190))
    P.mix(.66*g(np.hypot((x+.8)/1.7,(r-246.5)/1.5),1)*fz,(255,240,230)); P.mix(.13*g(np.hypot(x/7,(r-248)/6),1)*fz,(255,214,194))
    mark([(284,306.8),(295,304.6),(305.5,304.0),(316,304.6),(327,306.8)],2.4,.34,(178,104,82),.2,.3)
    mark([(287,313.6),(296,310.9),(305.5,310.1),(315,310.9),(324,313.6)],.8,.34,WR,.25,.3,.30)
    # ear anatomy, traced on the profile (y px, row)
    er=np.isin(L,(3,4))*ss(-3.4,-1.6,N_); E_=lambda q:np.array([(q0/4+630,q1/4+90) for q0,q1 in q])
    def marks(pts,wd,al,col,dep,ta=.2):
        q=spl(E_(pts),50).astype(F); ii=np.nonzero(er>0)[0]; D,S_=pline(y[ii],r[ii],q); T=np.linalg.norm(np.diff(q,axis=0),axis=1).sum(); u_=S_/T; w=np.clip(np.minimum(u_,1-u_)/ta,0,1)**.7
        k=np.exp(-(D/wd)**2)*w; P.c[ii]+=((np.array(col,F)-P.c[ii])*(al*k)[:,None]).astype(F); P.h[ii]-=(dep*k).astype(F)
    eo=np.array([(603,560),(622,538),(660,526),(700,536),(733,573),(747,630),(737,690),(704,744),(655,784),(600,796),(561,786),(545,765),(549,737),(566,712),(560,672),(574,618)],F)/4+np.array([630,90],F)
    x0_,y0_=740,205; crop=ref[y0_:y0_+110,x0_:x0_+100]; cr3=cv2.resize(crop,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); mk_=np.zeros(cr3.shape[:2],np.uint8); cv2.fillPoly(mk_,[np.round((eo-[x0_,y0_])*4).astype(np.int32)],1)
    od=cv2.distanceTransform(1-mk_,cv2.DIST_L2,5)/4; yy_,xx_=np.mgrid[0:440,0:400]/4.; fb=((cr3[...,2]-cr3[...,0]<34)|(cr3[...,2]<95))&(yy_+y0_<232); fb=cv2.dilate(fb.astype(np.uint8),np.ones((13,13),np.uint8))*(mk_==0)
    fil=cv2.inpaint(np.clip(cr3,0,255).astype(np.uint8),fb.astype(np.uint8),6,cv2.INPAINT_TELEA).astype(F); fil=cv2.bilateralFilter(fil,7,14,4); mk2=cv2.erode(mk_,np.ones((5,5),np.uint8)); fil2=cv2.inpaint(fil.clip(0,255).astype(np.uint8),(1-mk2).astype(np.uint8),6,cv2.INPAINT_TELEA).astype(F); wr=(ss(772,781,xx_+x0_)*ss(272,262,yy_+y0_))[...,None]; fil=fil*(1-wr)+fil2*wr; wm=ss(9,2.5,od)*(1-.9*cv2.GaussianBlur(fb.astype(F),(0,0),4))
    yl=y-3.4*ss(77,84,a)*ss(758,768,y)*ss(802,782,y)*ss(260,276,r)*ss(312,298,r); co2=[np.clip((r-y0_)*4+1.5,0,439),np.clip((yl-x0_)*4+1.5,0,399)]
    PE=np.stack([map_coordinates(fil[...,k],co2,order=1) for k in(2,1,0)],1); er2=map_coordinates(wm.astype(F),co2,order=1)*(a>66)*(r>206)*(r<312)*(y>742)*(y<838)*ss(-.75,-.35,P.nx*np.sign(x)+.3*(a>90)); er2=np.where(np.isin(L,(3,4,5,6)),er2,er2*np.maximum(ss(8,0,U_),ss(806,796,y)*(r>255))*ss(2.2,.3,map_coordinates(od.astype(F),co2,order=1))); P.c+=((PE*1.03-P.c)*(.95*er2)[:,None]).astype(F); del PE,fil,cr3; ef=ss(-6,-4,N_)*ss(-6,2,U_)*(r>210)*(r<298)*(a>84)*ss(.25,.75,-P.ny); P.c*=np.stack([1-.13*ef,1-.27*ef,1-.31*ef],1)
    cr_=ss(3.2,1.2,np.abs(r-ml))*(a<41)*ss(700,690,y); P.ro+=(.97-P.ro)*np.maximum(cr_,lab(7)*(dp<9)); P.mul(1-.20*ss(1.4,.2,np.abs(r-ml-.2))*ss(38,27,a)*ss(700,690,y))
    # brows
    im,soft,K=browmap(); cu=(x+85)*K; cr=(r-168)*K; ok=(y<722)&(cr>0)&(cr<40*K-1)&(a<84); S=lambda I:np.where(ok,map_coordinates(I.astype(F),[np.clip(cr,0,400-1),np.clip(cu,0,1699)],order=1),0)/255
    tw_=ss(55,62,a); b=(.6-.6*tw_)*S(im)+(.4+.6*tw_)*S(soft); bs=S(soft); lum=cv2.GaussianBlur(ref,(0,0),.6)@np.array([.114,.587,.299],F); al=np.clip((176-lum)/88,0,1); up4=lambda I:cv2.resize(I,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); al=up4(al); rc=up4(np.clip(ref,0,255))[...,::-1]
    co_=[np.clip(r*4+1.5,0,4090),np.clip((x+305.5)*4+1.5,0,6140)]; A_=np.clip(map_coordinates(al,co_,order=1),0,1)*(y<722)*(a>17)*ss(66,61,a-1.5*(x>0))*(r>177)
    t_=ss(191.5,195.5,r); RC=np.stack([map_coordinates(rc[...,k],co_,order=1) for k in range(3)],1); own=np.array((104,70,54),F)
    bb=np.clip(A_*(1-t_),0,1); C_=RC*(1-t_)[:,None]+own*t_[:,None]; C_=C_*(1.10-.42*(b-.35))[:,None]
    k_=np.clip(bb*(.80+.35*b),0,1)[:,None]; P.c+=(C_-P.c)*k_; P.h+=(.45*b*bb).astype(F); P.ro+=(.62-P.ro)*np.clip(bb,0,1)
    tp=np.array([(52,188),(58,189.4),(62,192.6),(65,196.8),(67,201.5)],F); tw=np.array([5.,4.7,3.5,2.3,1.0]); q=spl(tp,40).astype(F); ii=np.nonzero((a>50)&(a<72)&(r>178)&(r<206)&(y<735)&np.isin(L,(0,9)))[0]
    aa_=a[ii]+2.4*(x[ii]>0)*ss(52,62,a[ii]); D,S_=pline(aa_,r[ii],q); T=np.linalg.norm(np.diff(q,axis=0),axis=1).sum(); hw=np.interp(S_/T,np.linspace(0,1,5),tw); st=noise((a[ii]*.55+r[ii]*.75,(r[ii]*.55-a[ii]*.75)*1.0,y[ii]*0),1.5,2,st=(.28,1.6,1),seed=31)
    k=ss(hw+.7+.5*st,hw-.7,D)*ss(57.5,63,aa_)*np.clip(.80+.6*st,0,1); P.c[ii]+=((np.array((103,66,46),F)*(1+.45*st)[:,None]-P.c[ii])*k[:,None]).astype(F)
    # oily zones
    P.ro-=.02*g(np.hypot(x,r-150),45)*fr+.12*g(np.hypot(x,r-245),14)*ss(680,660,y)
    P.save(NN=4096,nstr=1.0)
def arm(N=2048):
    P=Paint('arm',N); skin(P); x,y,r=P.x,P.y,P.r
    P.mix(.30*ss(655,700,r),(226,138,114)); P.mix(.35*g(r-674,7)*(P.nx>.2),(222,126,104)); P.mix(.35*g(np.hypot(y-790,r-522),16),(222,130,108)); P.mix(.3*(P.L==2),(230,146,124))
    P.mix(.35*ss(698,716,r),(228,134,112))
    # wrist creases + knuckle lines
    for rr in(622.5,626.5): 
        w=g(r-(rr+.02*(y-745)**2/20+1.2*noise((x,y,r),14,1,seed=5)),.7)*.5; P.h-=.35*w; P.mul(1-.10*w)
    # nails: thumb (faces front), fingers (outer-lower side at tips)
    nx0,nr0=110.3,678.6; q=np.sqrt(((x-nx0)/4.5)**2+((r-nr0)/5.4)**2); w=(y<703.5)*(P.ny<-.45); P.mix(.8*ss(1.05,.92,q)*w,(243,190,170)); P.mix(.5*ss(.62,.78,(r-nr0)/5.4)*ss(1.05,.92,q)*w,(252,226,212)); P.mix(.45*g(q-1.05,.09)*w,(178,98,82)); P.ro+=(.26-P.ro)*ss(1.05,.92,q)*w; P.h-=.3*g(q-1.05,.08)*w
    P.save()
def shirt(N=4096):
    P=Paint('shirt',N); x,y,r,L=P.x,P.y,P.r,P.L; a=np.abs(x); p=(x,y,r); U,V=P.U,P.V
    P.c[:]=(80,80,88); f1=noise2(U,V,5.5,.55,1);f2=noise2(U,V,.6,2.2,2);f3=noise2(U,V,1.7,.35,3); P.mul(1+.13*f1+.09*f2+.10*f3+.07*noise(p,26,2,seed=2)); P.mix(ss(.34,.46,f1)*.18,(118,118,126)); P.mix(ss(.34,.46,-f3)*.15,(48,48,54)); P.ro[:]=.88
    # jersey knit
    pu=1.35;pv=1.05; cu=np.mod(U/pu,1)-.5; vv=np.mod(V/pv+np.abs(cu)*1.1,1)-.5; k=np.cos(vv*2*np.pi)*.5*np.clip(1-(np.abs(cu)*2)**4,0,1)-.7*g(np.abs(cu)-.5,.12); P.h+=.12*k.astype(F); P.mul(1+.07*k)
    ST=(112,112,120)
    # body hem
    body=np.isin(L,(1,2)); s=np.where(y<760,x,220-x)
    stitches(P,np.abs(r-601.0),s*1.0,body*1.,ST,per=3.0,ln=2.2); P.mul(1-.35*g(r-603.2,.7)*body); 
    # sleeves
    for sg in(-1,1):
        A=np.array([80.,774,396]);B=np.array([118.5,777.5,475]);d=B-A;Ln=np.linalg.norm(d);d/=Ln; t=(sg*x-A[0])*d[0]+(y-A[1])*d[1]+(r-A[2])*d[2]; u=(sg*x-A[0])*d[2]-(r-A[2])*d[0]; vv_=(y-A[1])-t*d[1]; an=np.arctan2(vv_,u)*38; w=(L==(3 if sg<0 else 4))*1.
        stitches(P,np.abs(t-(Ln-14.6)),an,w,ST,per=3.0,ln=2.2); P.mul(1-.35*g(t-(Ln-12.4),.7)*w)
    # armhole seam
    arm_=np.interp(r,[345,365,380,400,430,460,480,500],[104,103,101,97,92,89.5,88.5,88]); w=np.isin(L,(1,2,3,4))*ss(486,476,r)*(r>352); D=np.abs(a-arm_)*.97; P.h-=.12*g(D,1.1)*w; P.mul(1-.55*g(D,.8)*w)
    w=np.isin(L,(1,2))*(a<101)*(a>48)*(r<392); P.h-=.5*g(y-773,.75)*w; P.mul(1-.5*g(y-773,.8)*w)
    # collar ribs + seam
    c5=np.isin(L,(5,6)); th=np.arctan2((y-767)/44.,x/46.3)*52; P.h+=.20*np.sin(th/1.05*2*np.pi/1.55)*c5; P.mul(1+.05*np.sin(th/1.05*2*np.pi/1.55)*c5)
    from scipy.interpolate import PchipInterpolator
    rad=np.sqrt((x/46.3)**2+((y-767)/44.)**2); col=(rad-1)*45; re=PchipInterpolator([690,721,735,752,778,806,840],[379,373.5,362,353,344.5,340,338])(np.clip(y,690,840)).astype(F); ph=np.deg2rad(np.interp(y,[720,768,810],[33,46,50])); aa=col*np.cos(ph)+(r-re)*.88*np.sin(ph)
    w=np.isin(L,(1,2,5))*(r<396)*(a<62); P.mul(1-.45*g(aa-13.6,1.0)*w); bb_=-col*np.sin(ph)+(r-re)*.88*np.cos(ph); stitches(P,np.abs(aa-16.0),th*1.25,w*ss(60,48,a)*ss(6,3,np.abs(bb_))*ss(775,755,y),ST,per=3.0,ln=2.2)
    P.mul(1-.45*np.isin(L,(6,7,8,9,10))); P.save(NN=4096)
def jeans(N=4096):
    P=Paint('jeans',N); x,y,r,L=P.x,P.y,P.r,P.L; a=np.abs(x); p=(x,y,r); U,V=P.U,P.V
    P.c[:]=(38,48,79)
    cx=np.interp(r,[600,680,740,800,860,912],[48,51,53.5,60.5,63.5,66]); yc=np.interp(r,[600,660,700,760,800,860,912],[757,753,753,758,769,775,771]); outer=a>cx; fr=(y<yc)
    # fades
    fade=.55*g(np.hypot((a-cx)*1.1,(r-725)*.5),30)*fr+.40*g(np.hypot((a-cx)*1.1,(r-805)*.8),30)*fr+.35*g(np.hypot((a-cx+2)*1.0,(r-650)*.8),26)*(~fr)+.25*g(np.hypot((a-cx),(r-790)*.5),26)*(~fr); P.mix(.45*fade,(78,96,136))
    from folds import np as _n; fo=np.load('folds.npz'); S=lambda n,xx:map_coordinates(fo[n],[r-fo[n+'r'][0],xx-fo[n+'x'][0]],order=1,mode='constant'); hh=np.where(fr,S('jF',np.clip(x,-90,90)),S('jB',np.clip(-x,-90,90))); P.mix(np.clip(hh/4,0,1)*.32,(86,106,148)); P.mul(1-np.clip(-hh/5,0,1)*.28)
    # twill
    tw=np.sin(2*np.pi*(U*.78+V*.62)/1.18); br=noise2(U,V,.55,.55,1); sl=noise2(U,V,.75,14,2); s2=noise2(U,V,11,.7,4); P.mul(1+.13*tw+.18*br+.20*sl+.07*s2+.10*noise(p,22,2,seed=3)); P.mix(ss(.55,1,tw+br*.8)*.12,(132,150,186)); P.h+=(.11*tw+.07*br+.05*sl).astype(F); P.ro[:]=.84
    ST=(188,124,66); main=L<4
    hr=912+(y-770)*.07; th=np.arctan2(y-yc,a-cx)*42*np.sign(x)
    stitches(P,np.abs(r-(hr-10.5)),th,main*1.,ST); P.h+=.55*ss(hr-12.4,hr-11.6,r)*main; P.mul(1-.3*g(r-(hr-12.2),.6)*main); P.mix(.35*g(r-(hr-.6),1.0)*main,(120,140,180))
    # outseam / inseam
    D=np.abs(y-yc); w=main*(r<hr-1); P.h-=.12*g(D,1.1)*w; P.mul(1-.45*g(D,.8)*w); P.mix(.16*g(y-yc-2.4,1.6)*w*outer,(120,140,180))
    stitches(P,np.abs(y-yc-1.6),r*1.,w*outer*1.,ST); stitches(P,np.abs(y-yc-5.0),r*1.+1.3,w*outer*1.,ST)
    # centre seam
    w=main*(r<690)*(a<9)*((np.abs(P.ny)>.25)|(r>672)); P.h-=.6*g(x,.75)*w; P.mul(1-.45*g(x,.8)*w); 
    for o in(1.7,4.4): stitches(P,np.abs(x-o),r*1.,w*(~fr if o>4 else 1)*(r<676)*1.,ST)
    # fly
    f=main*fr*(np.abs(P.ny)>.3)*1.; fl=[(17.5,600)]+[(17.5,632),(16.6,640),(13.5,647),(8.5,651.5),(2.2,654)]; 
    for o in(0,2.6):
        q=np.array(fl,float); q[:,0]-=o*np.r_[1,1,.95,.75,.45,0]; q[:,1]-=o*np.r_[0,0,.3,.65,.9,1]; q=np.r_[q[:1],spl(q[1:],30)]; D,S_=pline(x,r,q); stitches(P,D,S_,f*(x>1),ST)
    D,S_=pline(x,r,[(5,654),(5,660)]); 
    # front pockets
    for o in(0,2.8):
        q=spl([(66-o*.6,598+0),(68-o*.7,612+o*.3),(75-o*.6,622+o*.8),(86,628.5+o),(99,631+o)],30); D,S_=pline(a,r,q); stitches(P,D,S_,main*fr*(a>50)*1.,ST)
    q=spl([(66,597),(68.7,611),(75.6,620.8),(86.4,627),(99,629.4)],30); D,_=pline(a,r,q); P.h-=.8*g(D,.7)*main*fr*(a>50); P.mul(1-.5*g(D,.8)*main*fr*(a>50))
    # back pockets
    b=main*(~fr)*(P.ny>.2)*1.; pk=np.array([(27.5,612),(88,612),(87.5,661),(57.5,673.5),(28,661),(27.5,612)],float); inp=cv2.pointPolygonTest
    D,S_=pline(a,r,pk); C_=pk[:-1].mean(0); 
    poly=pk[:-1]; ins=np.ones(len(x),bool)
    for i in range(5): e0,e1=poly[i],poly[(i+1)%5]; ins&=((e1[0]-e0[0])*(r-e0[1])-(e1[1]-e0[1])*(a-e0[0]))>0
    P.h+=(1.0*ss(0,.9,np.where(ins,D,0)))*b; P.mul(1-.42*g(np.where(ins,0,D),1.2)*b*(~ins)); P.mix(.22*g(D,1.0)*b*ins,(120,140,180))
    for o in(1.8,4.6):
        q=(poly-[57.7,645])*(1-o/np.array([30.,27.]))+[57.7,645]; q=np.r_[q,q[:1]]; D,S_=pline(a,r,q); stitches(P,D,S_,b*(r>614),ST)
    P.mul(1-.45*(L>=4)); P.save(NN=4096)
def upper(N=2048):
    from shoe import loc
    P=Paint('upper',N); x,y,r=P.x,P.y,P.r; p=(x,y,r); s,v=loc(x,y); a=np.abs(v); z=940-r
    P.c[:]=(33,33,36); P.mul(1+.12*noise(p,14,2,seed=2)); n1=noise(p,1.6,2,seed=4); n2=noise(p,.8,1,seed=6); P.h+=.10*n1+.05*n2; P.ro[:]=.44+.14*noise(p,9,2,seed=7); P.mix(np.clip(noise(p,5,2,seed=9)-.12,0,1)*.4,(62,62,66)); ST=(74,74,80); top=(P.nr<.4)*1.
    D,S=pline(s,a,[(84,40),(86,26),(94.6,15),(97.4,0)]); stitches(P,D,S,top*(z>4),ST,per=2.6,ln=1.8,wd=.33,hgt=.25)
    D,S=pline(s,a,[(40,22.6),(80,22.6),(90,18.2),(94,12)]); stitches(P,D,S,top*(z>8)*(s<96),ST,per=2.6,ln=1.8,wd=.33,hgt=.25)
    D,S=pline(s,a,[(40,9.6),(90,9.6)]); stitches(P,D,S,top*(z>8),ST,per=2.6,ln=1.8,wd=.33,hgt=.25)
    D,S=pline(s,z,[(0.4,44),(6.2,30),(18.5,16.5),(29,0)]); stitches(P,D,S,top*(np.abs(P.nr)<.7)*(a>12),ST,per=2.6,ln=1.8,wd=.33,hgt=.25)
    P.save()
def sole(N=2048):
    from shoe import loc
    P=Paint('sole',N); x,y,r=P.x,P.y,P.r; p=(x,y,r); s,v=loc(x,y); P.c[:]=(236,230,223); P.mul(1+.03*noise(p,12,2,seed=2)); P.ro[:]=.52+.1*noise(p,6,2,seed=3); P.mix(np.clip(noise(p,9,3,seed=4)*1.2,0,1)*.16*ss(946,958,r),(170,156,142)); P.mul(1-.14*g(r-940.8,.9)-.10*g(r-955.8,.8)); P.h+=.05*noise(p,1.2,2,seed=5)
    b=P.L==(2 if (P.nr[P.L==1].mean() if (P.L==1).any() else 0)<0 else 1); tr=np.sin(s*2*np.pi/6+1.6*np.sin(v/5.)); P.h+=1.0*ss(-.3,.3,tr)*b; P.mix(.35*b,(196,188,180)); P.save()
def eye(N=1024): cv2.imwrite('tex_eye_col.png',np.hstack([eye1(-1,N),eye1(1,N)]))
def eye1(sd,N):
    c=(np.arange(N)+.5)/N*2-1; X,Y=np.meshgrid(c,c); q=np.hypot(X,Y)*np.pi; an=np.arctan2(Y,X); ti=np.arcsin(8.9/18.2); tp=np.arcsin(3.5/18.2); o=np.ones((N,N,3),F)*(206,187,181)
    def mix(w,col): o[...]=o+(np.array(col,F)-o)*np.clip(w,0,1)[...,None]
    r=np.random.default_rng(5); mix(.5*ss(ti*1.35,1.6,q),(226,176,166))
    fib=np.zeros((720,),F); th=(an+np.pi)/(2*np.pi)*720; f1=np.interp(th,np.arange(720),cv2.GaussianBlur(r.random((1,720)).astype(F),(0,0),1.0)[0]*2-1); f2=np.interp(th,np.arange(720),cv2.GaussianBlur(r.random((1,720)).astype(F),(0,0),3)[0]*2-1)
    k=(q-tp)/(ti-tp); I=np.ones((N,N,3),F)*(98,62,40); I*= (1+.26*f1*ss(0,.3,k)+.42*f2)[...,None]; I+= (np.array((132,86,54),F)-I)*(.50*g(k-.33,.20))[...,None]; I+= (np.array((28,18,14),F)-I)*(ss(.60,.92,k)*.94)[...,None]; I*=(1-.42*ss(.3,-.6,-Y*np.pi/ti*-1))[...,None]
    w=ss(ti*1.045,ti*.965,q); o=o*(1-w[...,None])+I*w[...,None]; mix_=ss(tp*1.10,tp*.93,q); o=o*(1-mix_[...,None])+np.array((8,8,10),F)*mix_[...,None]
    az_=-sd*np.arcsin(np.clip(X/np.maximum(np.hypot(X,Y),1e-6)*np.sin(np.minimum(q,np.pi/2)),-1,1)); o*=1-ss(.44,.8,np.abs(az_))[...,None]*np.array((0,.15,.19),F)*ss(-.3,.3,az_)[...,None]+0*o; el=np.arcsin(np.clip(-Y/np.maximum(np.hypot(X,Y),1e-6)*np.sin(np.minimum(q,np.pi/2)),-1,1)); o*=(1-.60*ss(.08,.50,el)-.14*ss(.2,.6,-el)-.55*ss(.46,.92,az_)-.30*ss(.50,.95,-az_))[...,None]
    hx,hy=(c+0),0; px_=X*np.pi*18.2; py_=Y*np.pi*18.2; hl=ss(1.25,.8,np.hypot((px_+.6)/1.75,(py_+3.0)/1.35)); o=o*(1-hl[...,None])+np.array((255,255,255),F)*hl[...,None]
    return np.clip(o,0,255).astype(np.uint8)[...,::-1]
if __name__=='__main__':
    for n in sys.argv[1:]: t=time.time(); globals()[n](); print(n,round(time.time()-t,1),'s')
