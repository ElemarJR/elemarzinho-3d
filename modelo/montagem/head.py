from sdf import *
import lids
def ML(x): x=np.abs(x); return 285.7+5.7*(1-np.clip(x/38,0,1)**2.5)
def build(h=1.0):
    X,Y,R,org,h=grid(-124,124,622,888,92,392,h)
    A=np.abs(X)
    # ---- cranium + face base (front rows)
    top=np.array([97.3,97.8,98.5,99.5,101,103,106,110,115,121,128,136,146,158,170,184])
    q=np.sqrt(np.maximum(1-((205-top)/107.8)**2,0)); cyt=np.interp(top,[98,160,200],[776,774.5,773.2])
    lo=[200,220,240,260,280,300,315,328,337,343]
    rows=np.r_[top,lo]
    hw=np.r_[93*q,[93,92.3,90,87,83,77.2,69.5,56,38.5,18]]
    yf=np.r_[cyt-105.7*q,[667.5,666.5,664.5,661.5,659,657,655.5,657,664,680]]
    yb=np.r_[cyt+105.7*q,[878.5,877,872,863,848,823.5,803,784,762,730]]
    pw=np.r_[2*np.ones(len(top)),[2.0,2.0,2.0,1.98,1.95,1.95,1.95,1.98,2,2]]
    yf=np.array(yf,float);yb=np.array(yb,float)
    f=loft(X,Y,R,h,rows,[0]*len(rows),hw,(yf+yb)/2,(yb-yf)/2,pw,sq=True)
    f=np.maximum(f,97.2-R)
    f=norm(f,h); f=gaussian_filter(f,2.0); w=np.clip((190-R)/30,0,1); f=f*(1-w)+ell(X,Y,R,(0,774.3,205),(92.6,105.4,107.4))*w; f=f.astype(F)
    f=smax(f,R-341.5,7)
    # cheeks wide on front: mild fullness
    f=smin(f,ell(X,Y,R,(46,708,275),(33,31,29)),18) ; f=smin(f,ell(X,Y,R,(-46,708,275),(33,31,29)),18)
    # chin
    f=smin(f,ell(X,Y,R,(0,672,319),(33,24,17.5)),20)
    # neck
    nk=np.maximum(287-R,loft(X,Y,R,h,[285,318,338,346,364,392],[0]*6,[43,43,43,43.5,45,49],[774,769,762.5,763,767.5,772],[34,38,46.5,45.5,42,46],2.1))
    f=smin(f,nk,9+11*np.clip((Y-745)/35,0,1))
    g=gaussian_filter(f,1.3); w=np.exp(-((R-341)/11)**4); f=(f*(1-w)+g*w).astype(F)
    # brow ridge
    for s in(-1,1):
        f=smin(f,tube(X,Y,R,smooth_pts([(s*14,679,191),(s*36,683,186.5),(s*50,691,189),(s*60,702,195)],10),2.6),18)
    # nose
    n=cap(X,Y,R,(0,672,206),(0,655,240),8.5,12.5)
    n=smin(n,ell(X,Y,R,(0,652.5,248.5),(18.0,17.5,16.8)),8)
    for s in(-1,1): n=smin(n,ell(X,Y,R,(s*17.6,660.5,255.6),(9.6,11.0,9.8)),4)
    f=smin(f,n,7)
    for s in(-1,1):
        f=smax(f,-ell(X,Y,R,(s*12.8,655.0,268.0),(5.0,5.6,3.4)),1.8)
        # alar crease
    front=np.clip((720-Y)/30,0,1)
    d=np.zeros_like(f)
    # nasolabial folds & cheek apples (front image px)
    for s in(-1,1):
        q=smooth_pts([(s*25.5,252),(s*29,262),(s*37,274),(s*42.5,284),(s*43,292)],24)
        dd=polyd(X[:,0,:],R[:,0,:],q)[:,None,:]
        # one-sided crease: cheek side bulges
        d+= -0.8*gauss(dd,2.4)
        d+= 1.0*gauss(np.hypot((X-s*49),(R-272)*1.0),14)
        # mouth corners
        d+= -2.6*gauss(np.hypot(X-s*38.5,(R-287)*1.2),4.5)
        d+= 1.0*gauss(np.hypot(X-s*46,(R-289)),6)
    d+=-2.6*np.clip((A-52)/14,0,1)*gauss(R-262,20)*np.clip((715-Y)/15,0,1)
    # lips
    xm=X[:,0,:];rm=R[:,0,:]
    ml=ML(xm)
    w=np.clip(1-(np.abs(xm)/38)**2.4,0,1)
    up=gauss(rm-(ml-3.2),3.4)*w*2.3; lo=gauss(rm-(ml+4.6),4.6)*np.clip(1-(np.abs(xm)/30)**2.4,0,1)*3.3
    cut=-gauss(rm-ml,1.5)*np.clip(1-(np.abs(xm)/40)**6,0,1)*2.6
    und=-gauss(rm-(ml+13.5),5)*gauss(xm,22)*2.4
    phil=-gauss(xm,3)*gauss(rm-277.5,6)*0.9+gauss(np.abs(xm)-5,2.4)*gauss(rm-278,6)*0.5
    d+=(up+lo+cut+und+phil)[:,None,:]
    d+=3.2*gauss(np.hypot(X*.8,(R-289)),27)  # muzzle fullness
    # forehead wrinkles
    for yy,am in ((156.5,0.25),(170.5,0.25)):
        c=yy+1.5+ -2.2*np.cos(np.abs(xm)/62*np.pi*1.5)*1.0 + (np.abs(xm)/62)**4*7
        gg=(-gauss(rm-c,1.7)+.6*gauss(rm-c-4,3.2)+.4*gauss(rm-c+4,3.2))*am*np.clip(1.25-(np.abs(xm)/66)**4,0,1)
        d+=gg[:,None,:]
    # glabella lines
    d+=(-0.12*gauss(np.abs(xm+1)-5,1.6)*gauss(rm-188,8))[:,None,:]
    f=(f-d*front).astype(F)
    # ---- eyes: sockets, lids
    for s in(-1,1):
        ex,ey,er=s*37.5,694.5,220.5; Rb=18.5
        f=smax(f,-ell(X,Y,R,(ex,672,221),(23,10,13)),12)
        ball=np.sqrt((X-ex)**2+(Y-ey)**2+(R-er)**2)
        lid=ball-(Rb+4.3)
        lid=np.maximum(lid,Y-ey-4)
        f=smin(f,lid,5)
        # almond opening
        u=(X-ex)*s; # + = outward
        t=np.clip((u+17.0)/34.0,0,1)      # 0 inner .. 1 outer
        top=er+lids.top(u)
        bot=er+lids.bot(u)
        op=np.maximum(np.maximum(top-R,R-bot),np.maximum(-17.4-u,u-18.0))
        op=np.maximum(op,Y-ey+0)
        f=smax(f,-op.astype(F),1.6)
        f=np.maximum(f,-(ball-(Rb+.75)))     # clearance for eyeball
        f=smin(f,ell(X,Y,R,(ex-s*20,684,212),(9,9,13)),9)
        f=np.maximum(f,-(ball-(Rb+.75))); f=smax(f,-op.astype(F),1.2)
        # upper lid crease and lower bag
        cr=smooth_pts([(ex-s*18,er+1),(ex-s*8,er-11.5),(ex+s*5,er-13.5),(ex+s*19,er-5)],20)
        dd=polyd(xm,rm,cr)[:,None,:]; f=f+.7*gauss(dd,1.5)*front
        bg=smooth_pts([(ex-s*17,er+9),(ex-s*3,er+15),(ex+s*15,er+11)],16)
        dd=polyd(xm,rm,bg)[:,None,:]; f=f+.55*gauss(dd,1.8)*front
        # crow's feet
        for a0,a1 in(((19,0),(27,-3)),((19,3),(28,3)),((18,6),(26,9))):
            dd=polyd(xm,rm,[(ex+s*a0[0],er+a0[1]),(ex+s*a1[0],er+a1[1])])[:,None,:]; f=f+.16*gauss(dd,1.2)*front
    # ---- mouth slit + cavity (closed again after retopo)
    mlg=ML(X); sl=np.maximum(np.abs(R-mlg)-1.75*np.clip((36.0-A)/5,0,1)**.5,np.maximum(A-35.5,Y-690))
    cav=ell(X,Y,R,(0,684,292.5),(31,21,11.5)); cav=np.maximum(cav,A-34)
    f=smax(f,-cav,1.0); f=smax(f,-sl.astype(F),.7)
    # ---- ears (traced from profile crop: px=x/4+630, row=y/4+90)
    P=lambda q:[(x/4+630,y/4+90) for x,y in q]
    for s in(-1,1):
        a=np.deg2rad(13); 
        # local: U along ear width (profile px scale), N outward normal
        y0=768.0; x0=s*89.2
        def L(pts,n=0.0):
            o=[]
            for i,(py,pr) in enumerate(pts):
                nn=(n[i] if np.ndim(n) else n)-max(pr-236,0)*.20
                u=(py-y0)/np.cos(a); o.append((x0+s*(u*np.sin(a)+nn*np.cos(a)),y0+u*np.cos(a)-nn*np.sin(a),pr))
            return o
        U=(X-x0)*s*np.sin(a)+(Y-y0)*np.cos(a); N=(X-x0)*s*np.cos(a)-(Y-y0)*np.sin(a)+np.maximum(R-236,0)*.20
        uu=lambda py:(py-y0)/np.cos(a)
        # plate
        e=np.sqrt(((U-uu(790.5)+(R-250)*.18)/22.5)**2+((R-251)/28.5)**2); 
        plate=np.maximum((e-1)*22,np.abs(N+1.6)-4.4)
        lob=ell(U,N,R,(uu(776.5),1.2,279.5),(9.6,5.4,8.2))
        E=smin(plate.astype(F),lob,8)
        hel=smooth_pts(P([(612,642),(600,594),(622,556),(666,545),(708,572),(728,628),(716,686),(682,730),(642,764),(604,777),(572,764)]),40)
        hn=np.interp(np.linspace(0,1,40),[0,.15,.5,.85,1],[1,4.6,5.6,4.6,2.8])
        E=smin(E,tube(X,Y,R,L(hel,hn),np.interp(np.linspace(0,1,40),[0,.2,.6,1],[2.6,4.4,4.6,4.8])),2.6)
        ah=smooth_pts(P([(655,590),(690,625),(690,675),(655,712),(610,722)]),24)
        E=smin(E,tube(X,Y,R,L(ah,3.9),np.linspace(2.4,3.6,24)),2.0)
        E=smax(E,-ell(U,N,R,(uu(783),5.5,256.5),(8.8,6.8,12.5)),1.8)      # concha
        E=smax(E,-ell(U,N,R,(uu(789.5),6,236),(4.6,4.6,7)),1.8)           # fossa
        E=smin(E,ell(U,N,R,(uu(773.5),3.5,254),(4.6,4.6,7.5)),3)        # tragus
        E=smin(E,ell(U,N,R,(uu(777),2.0,279),(9.2,5.4,8)),4)
        f=smin(f,E,4.5)
    gc=np.maximum(np.maximum(Y-(653.0+0.00225*X**2+0.035*(R-200)+9.2),R-257.5),np.maximum(np.maximum(22-A,A-76),193-R))
    f=smax(f,-gc.astype(F),11); g=gaussian_filter(gaussian_filter(f,4),4); w=np.exp(-((R-256)/13)**4)*np.clip((A-26)/6,0,1)*np.clip((712-Y)/10,0,1); f=(f*(1-w)+g*w).astype(F)
    f=np.maximum(f,R-388)
    return f.astype(F),org,h
if __name__=='__main__':
    import time;t=time.time()
    f,o,h=build(1.25); f=gaussian_filter(f,.55); v,t2=mesh(f,o,h); np.savez('head_raw.npz',v=v,t=t2); np.savez('head_sdf.npz',f=f,o=o,h=h)
    print(v.shape,t2.shape,time.time()-t)
