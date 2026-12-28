from sdf import *
Hc=np.array([49.5,793.]);Tc=np.array([91.5,687.]);ax=Tc-Hc;Ls=np.linalg.norm(ax);ax/=Ls;pp=np.array([-ax[1],ax[0]])  # pp ~ +x lateral (outer)
def loc(X,Y): return (X-Hc[0])*ax[0]+(Y-Hc[1])*ax[1],(X-Hc[0])*pp[0]+(Y-Hc[1])*pp[1]
def wor(s,v): return Hc[0]+s*ax[0]+v*pp[0],Hc[1]+s*ax[1]+v*pp[1]
def outline(s,v):
    t=np.clip(s/Ls,0,1); r=28.5+(34-28.5)*t-2.2*np.sin(np.pi*np.clip(t*1.1,0,1))*(v<0)*.5
    return np.sqrt((s-t*Ls)**2+v**2)-r
def build(h=1.0):
    X,Y,R,org,h=grid(10,136,644,832,872,964,h); s,v=loc(X,Y); d=outline(s,v)
    # sole
    zc=948.2+np.clip((s-Ls-8)/28,0,1)**2*-1.6
    q=np.abs(R-zc)-11.6
    e=d+.0; r=3.2
    sole=np.sqrt(np.maximum(e+r,0)**2+np.maximum(q+r,0)**2)+np.minimum(np.maximum(e+r,q+r),0)-r
    sole=sole+.55*gauss(R-940.8,.9)+.3*gauss(R-955.8,.8)
    # upper: loft along s
    S=np.array([-27.5,-26.5,-24,-18,-8,5,22,40,58,72,84,96,110,124,136,143,146.2])
    S=S*(Ls+32.5)/146.2; S[:5]=[-27,-26,-23.5,-17,-8]
    H=np.array([4,12,18,22.5,25.5,30,43,51,47,39.5,32,26,22.5,20.0,16.5,10,1.5])
    W=np.array([3,9,15.5,22,25.2,26.0,25.8,26,27,28.6,30,31,30.8,27,18.5,9.5,2])
    ss=np.clip(s,S[0],S[-1]); Hh=np.sqrt(np.maximum(PchipInterpolator(S,H**2)(ss),1)); Ww=np.sqrt(np.maximum(PchipInterpolator(S,W**2)(ss),1)); 
    z=940-R; P=2.35; vv=np.abs(v)
    up=((vv/Ww)**P+(np.maximum(z,0)/Hh)**P)**(1/P)-1; up=(up*np.minimum(Ww,Hh)).astype(F)
    up=np.maximum(up,np.maximum(S[0]-s,s-S[-1])); up=norm(up,h); up=gaussian_filter(up,1.0); up=np.maximum(up,R-944)
    # panels: toe cap seam, eyestay raised
    m=(z>3)
    seam=polyd(s,vv,[(86,40),(88,26),(97,15),(100,0)])
    up=up+(.75*gauss(seam,.9)-.0)*m
    inside=np.clip((s-(98-0.020*vv**2))/1.5,0,1); up=up-.55*(1-inside)*m*0
    # eyestay: strip |v| in [8,20], s in [46,92]
    es=np.maximum(np.abs(vv-14.5)-6.5,np.maximum(40-s,s-92.5+.25*np.maximum(vv-14,0)**1.4)); up=up-(.95*np.clip(-es/1.1+.3,0,1))*np.clip((z-5)/2,0,1)
    tong=np.maximum(vv-7.5,np.maximum(40-s,s-90)); up=up+.7*np.clip(-tong/1.5,0,1)*m
    hs=polyd(s,z,[(2,46),(8,30),(20,16),(30,0)]); up=up+.6*gauss(hs,.9)*m
    f=smin(sole.astype(F),up,.9)
    lab=(up<sole)
    return f.astype(F),up.astype(F),sole.astype(F),org,h
def main():
    import time;t=time.time()
    f,up,sole,o,h=build(.9)
    for n,g in(('upper',up),('sole',sole)):
        g=gaussian_filter(g,.45); v,k=mesh(g,o,h); np.savez(f'{n}_raw.npz',v=v,t=k); np.savez(f'{n}_sdf.npz',f=g,o=o,h=h); print(n,v.shape,v.min(0),v.max(0))
    # laces/eyelets
    ups=gaussian_filter(up,.45)
    def top(s,v):
        x,y=wor(s,v); rr=np.arange(874,944,.4); p=np.c_[np.full(len(rr),x),np.full(len(rr),y),rr]; val=sample(ups,o,h,p); i=np.argmax(val<0); return np.array([x,y,rr[i]])
    L=[];E=[]
    st=[86,75.5,65,54.5]
    for i,s0 in enumerate(st):
        for sg in(-1,1):
            c=top(s0,sg*14.5); a=top(s0+2,sg*14.5)-top(s0-2,sg*14.5); b=top(s0,sg*14.5+2)-top(s0,sg*14.5-2); n=np.cross(a,b); n/=np.linalg.norm(n); n=n if n[2]<0 else -n; E.append((c,n))
        vs=np.linspace(-15.5,15.5,17); pts=np.array([top(s0,v)+[0,0,0] for v in vs]); pts[:,2]=np.minimum(pts[:,2],0.35*pts[:,2]+.65*np.interp(np.abs(vs),[0,9,15.5],[pts[3:14,2].min(),pts[3:14,2].min()+.3,pts[0,2]]))-1.3*np.clip(1-(np.abs(vs)/15.5)**6,0,1); pts[[0,-1],2]+=1.2
        L.append(pts)
    for i in range(3):
        for sg in(-1,1):
            tt=np.linspace(0,1,15); pts=np.array([top(st[i]+(st[i+1]-st[i])*q,sg*(-13+26*q)) for q in tt]); pts[:,2]+=-.2; L.append(pts)
    import pickle; pickle.dump((L,E),open('laces.pkl','wb')); print('laces',time.time()-t)
if __name__=='__main__': main()
