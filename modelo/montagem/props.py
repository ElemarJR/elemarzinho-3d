"""glasses, eyes, laces -> explicit quad meshes (px coords)"""
from sdf import *
import pickle
def sweep(pts,prof,up,scale=None,closed=False,caps=True):
    """sweep 2D closed profile (n,2) along pts; frame: N=up-ish, B=T x N ; scale (m,2)"""
    pts=np.asarray(pts,float);m=len(pts);n=len(prof)
    T=np.gradient(pts,axis=0) if not closed else np.roll(pts,-1,0)-np.roll(pts,1,0); T/=np.linalg.norm(T,axis=1)[:,None]
    U=np.broadcast_to(np.asarray(up,float),(m,3)); N=U-(U*T).sum(1)[:,None]*T; N/=np.linalg.norm(N,axis=1)[:,None]; B=np.cross(T,N)
    sc=np.ones((m,2)) if scale is None else np.asarray(scale,float)
    V=pts[:,None]+B[:,None]*(prof[None,:,0:1]*sc[:,None,0:1])+N[:,None]*(prof[None,:,1:2]*sc[:,None,1:2])
    F_=[];M=m if closed else m-1
    for i in range(M):
        j=(i+1)%m
        for k in range(n): l=(k+1)%n; F_.append((i*n+k,i*n+l,j*n+l,j*n+k))
    V=V.reshape(-1,3)
    if caps and not closed:
        V=np.r_[V,[V[:n].mean(0)],[V[-n:].mean(0)]]; a=len(V)-2
        for k in range(n): l=(k+1)%n; F_+= [(a,l,k,k)[:3]]; F_+=[(a+1,(m-1)*n+k,(m-1)*n+l)]
    return V,F_
def rrect(w,h,r,k=4):
    o=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(k+1): t=np.deg2rad(a+90*i/k); o.append((cx+r*np.cos(t),cy+r*np.sin(t)))
    return np.array(o)
def closed_spline(p,n):
    p=np.array(p+[p[0]],float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.6)]
    c=CubicSpline(t,p,bc_type='periodic'); d=c(np.linspace(0,t[-1],4000)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(d,axis=0),axis=1))]
    return np.c_[[np.interp(np.linspace(0,L[-1],n,endpoint=False),L,d[:,i]) for i in(0,1)]].T
C=lambda q:[((x/4+185)-305.5,y/4+90) for x,y in q]
lens_in=C([(192,506),(199,480),(222,461),(264,451),(330,447),(384,455),(409,474),(419,507),(412,550),(392,592),(357,622),(305,634),(252,631),(216,612),(200,570)])
outL=C([(121,455),(124,441),(140,433),(200,428),(300,425),(385,430),(430,443),(482,451)])
outB=C([(482,506),(468,509),(456,520),(448,540),(440,570),(423,606),(386,641),(330,657),(270,658),(216,642),(184,610),(168,560),(157,518),(143,503),(126,497),(120,480)])
def wrapy(x,r): return 659.0+0.00225*x**2+0.035*(r-200)
def lens_ring(): return closed_spline(lens_in,72)
def temple(s):
    p=smooth_pts([(s*85.2,674.6,205.6),(s*89.6,683,206.4),(s*93.2,701,208.6),(s*94.0,735,213.0),(s*94.0,768,217.3),(s*92.6,786,220.4),(s*90.0,796,225),(s*86.5,802,232),(s*84.0,805,239)],44)
    t=np.linspace(0,1,44); hh=np.interp(t,[0,.1,.52,.62,.70,.82,1],[13.4,16.0,16.0,15.0,12.6,8.2,6.0]); th=np.interp(t,[0,.7,1],[5.0,4.2,4.0])
    prof=rrect(1,1,.16,4); v,f=sweep(p,prof,(0,0,1),np.c_[th,hh]); return v,f
