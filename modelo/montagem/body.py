from sdf import *
import sys
def shirt(h=1.1):
    X,Y,R,org,h=grid(-168,168,660,856,328,630,h); A=np.abs(X)
    rows=[332,340,346,350,354,358,363,370,380,400,420,440,460,480,500,520,540,560,580,600,612,622]
    hw=[34,42,49,54,61,72,80,86,90,92.5,92,91,90,89,88.5,90,90.5,91,93.5,96.5,97.5,97.5]
    yf=[748,738,731,728,725,722.5,719.5,716,711,699.5,690.5,686,683,679.5,677,675,674,674,675.5,676,677,678]
    yb=[800,808,813.5,816.5,818.5,820.5,822.5,825,829,834.5,835.5,836,836,835.5,835,832.5,832,832,836,839,840,840]
    yf=np.array(yf);yb=np.array(yb)
    f=loft(X,Y,R,h,rows,[0]*22,hw,(yf+yb)/2,(yb-yf)/2,[2.1]*7+[2.5]*15); f=np.maximum(f,335-R); f=norm(f,h); f=gaussian_filter(f,1.5)
    lim=np.interp(R[0,0,:],[428,440,494,512,520],[120,84.2,84.2,89.5,120]).astype(F); f=smax(f,(A-lim).astype(F),3.0)
    # sleeves: elliptic cones
    for s in(-1,1):
        a=np.array([s*80,774,396.]);b=np.array([s*118.5,777.5,475.]);d=b-a;L=np.linalg.norm(d);d/=L
        t=(X-a[0])*d[0]+(Y-a[1])*d[1]+(R-a[2])*d[2]
        e1=np.array([d[2],0,-d[0]]);  # in-plane perp (x,r)
        u=(X-a[0])*e1[0]+(R-a[2])*e1[2]; v=(Y-a[1])-t*d[1]
        tt=np.clip(t/L,-.4,1.1); ru=32.5+1.2*tt; rv=41+3.0*tt
        cone=(np.sqrt((u/ru)**2+(v/rv)**2)-1)*np.minimum(ru,rv)
        sph=(np.sqrt((u/ru)**2+(v/rv)**2+(np.minimum(t,0)/31)**2)-1)*32
        sl=np.where(t<0,sph,cone); 
        out=np.maximum(sl,t-L)
        out=out-(1.0*np.clip((t-L+13)/1.5,0,1)-.9*gauss(t-L+13,1.6))*(t<L)
        f=smin(f,smax(out,t-L,2),9)
        # hollow opening
        hol=np.maximum(cone+3.2,(L-26)-t); hol=np.maximum(hol,t-L-8); hol=np.maximum(hol,91.6-X*s)
        f=np.where(t>L-40,smax(f,-hol.astype(F),1.2),f)
    # armpit: a real slit between sleeve and body, so the cloth opens instead of stretching when the arm goes up
    top=437+.0022*(Y-775)**2
    sx=86.6; slit=smax(np.abs(A-sx)-1.9,(top-R).astype(F),1.5); slit=np.maximum(slit,R-500)
    f=smax(f,-slit.astype(F),1.0)
    # neck opening + ribbed collar (saddle-shaped edge measured on both views)
    rad=np.sqrt((X/46.3)**2+((Y-767)/44.0)**2); col=(rad-1)*45
    w=(R-PchipInterpolator([700,721,735,752,778,806,830],[377,373.5,362,353,344.5,340,338])(Y).astype(F))*.88
    ph=np.deg2rad(np.interp(Y,[720,768,810],[33,46,50])).astype(F); cp,sp=np.cos(ph),np.sin(ph)
    a_=col*cp+w*sp; b_=-col*sp+w*cp
    re=PchipInterpolator([700,721,735,752,778,806,830],[377,373.5,362,353,344.5,340,338])(Y); rl=re+np.where(col<10,.95*col+1.6,11.1+.25*(col-10))
    f=np.where(col<55,smax(f,((rl-R)*.75).astype(F),4),f)
    f=smax(f,-np.maximum(col+.2,w-13).astype(F),1.2)
    cd=np.sqrt(np.maximum(np.abs(a_-6.6)-4.8,0)**2+np.maximum(np.abs(b_-.9)-.9,0)**2)-2.1
    f=smin(f,cd.astype(F),.9)
    f=f-(.8*np.clip((R-602.5)/1.5,0,1)-.9*gauss(R-602.5,1.6)).astype(F)*(np.abs(X)<103)
    # body hem: hollow + band
    f=smax(f,R-617.5,2.5)
    inn=loft(X,Y,R,h,rows,[0]*22,np.array(hw)-3.6,(yf+yb)/2,(yb-yf)/2-3.6,2.5)
    f=smax(f,-np.maximum(inn,592-R).astype(F),1.2)
    return f.astype(F),org,h
FING=dict(  # centreline (front-view px, profile px, row), radius front/back direction, radius sideways: measured on the sheet
 Index=([(164.5,707.2,660),(168.6,705.6,676),(173.2,706,690),(181,708,699.5),(186.8,710.3,704.5)],[9.5,9.2,8.8,8.3,7.5],[7.4,6.9,6.9,6.8,6.4]),
 Middle=([(157.5,719.8,660),(158.8,719.6,678),(163,720.0,692),(170.3,722.3,702.5),(179,724.6,709),(183.8,725.4,711.4)],[9.6,9.0,8.6,8.1,7.6,7.1],[7.4,7.0,6.8,6.7,6.2,5.9]),
 Ring=([(156.5,735.0,660),(158.2,735.4,678),(162,736.0,691),(169.3,737.6,701),(179,739.2,707.4),(185,739.9,709.4)],[9.4,8.8,8.4,7.9,7.5,7.0],[7.4,6.9,6.6,6.5,6.2,5.9]),
 Pinky=([(156.0,750.4,660),(158,750.8,676),(161.5,750.9,687),(168.3,751.3,695.8),(176,751.7,702.3)],[8.6,7.9,7.4,7.0,6.5],[7.0,6.3,6.05,6.0,5.9]))
def arm(h=.65):
    """image-right arm (+x)"""
    X,Y,R,org,h=grid(82,166,686,822,440,726,h)
    rows=[440,470,490,505,520,540,560,580,600,614,626,638,646,654,662,672]
    cx=305.5-np.array([190,188.5,188,186,181,176,173.3,170.5,168.5,167.5,168.5,170.0,168.8,166.0,163.6,162.8])
    hw=[24,27,28.3,29,29,29,28.6,25.6,21.6,19.6,20.2,22.4,21.6,19.0,16.6,15.4]
    cy=[777,778,778,778,776.5,771.5,766.5,760.5,753,747.8,742.2,737.5,735.6,733.4,731.6,730]
    hd=[28,32,33,31.5,31,32.2,32,30,27.5,25.6,25.4,27.2,29.0,30.2,30.4,29.4]
    f=loft(X,Y,R,h,rows,cx,hw,cy,hd,2.15); f=norm(f,h); f=smax(f,(R-671.5).astype(F),9)
    f=np.maximum(f,446-R); q=lambda x:305.5-x
    # heel of the hand, little-finger side
    f=smin(f,ell(X,Y,R,(q(166),748,652),(12.5,13.5,17)),6)
    def fcap(p,rx,ry):
        o=None
        for i in range(len(p)-1):
            s=.5*(rx[i]/ry[i]+rx[i+1]/ry[i+1]); a,b=p[i],p[i+1]; c=cap(X,Y*F(s),R,(q(a[0]),a[1]*s,a[2]),(q(b[0]),b[1]*s,b[2]),rx[i],rx[i+1])/F(.5*(1+s)); o=c if o is None else smin(o,c,1.2)
        return o
    fs=None
    for n,(p,rx,ry) in FING.items():
        k=fcap(p,rx,ry); fs=k if fs is None else np.minimum(fs,k)
    f=smin(f,fs,5.0)
    # thumb: fleshy base, then two phalanges
    th=cap(X,Y,R,(q(182),729,634),(q(188.5),714.5,652),12.5,9.6); f=smin(f,th,7)
    th=smin(cap(X,Y,R,(q(188.5),714,651),(q(191.6),707.6,669),9.2,7.9),cap(X,Y,R,(q(191.6),707.6,669),(q(192.4),705.6,680.6),8.0,7.7),2.0); f=smin(f,th,2.6)
    nl=ell(X,Y,R,(q(193.0),698.9,680.0),(4.4,1.2,4.8)); f=smin(f,nl,.6)
    return f.astype(F),org,h
def jeans(h=1.6):
    X,Y,R,org,h=grid(-112,112,672,848,572,922,h); A=np.abs(X); o=None
    rw=[576,600,620,640,660,676,690]
    hip=loft(X,Y,R,h,rw,[0]*7,[92,95,96.5,97,98.5,98.5,98],[757.5,758,759,757,754,752.5,752],[76,77,76.5,74.5,69,63.5,60],2.6)
    hip=smax(norm(hip,h),(R-682+.10*(np.abs(X)<0)).astype(F),12)
    rows=[600,620,640,660,680,700,720,740,760,780,800,820,840,860,880,900,916]
    c=305.5-np.array([262,259,257,255.5,255,253.8,252.7,252.3,250,247,245,244.5,243.5,242,240.7,239.2,238.5])
    w=[38,41,44,47,48,46.5,44.7,41.7,42,41,42,42.5,40.7,38.2,40.5,38.5,38.8]
    a=np.array([690,686,684,685,689,692,696,700,704,711,718,719.5,723,727,724,721,722]);b=np.array([828,829,828,821,815,814,813,810.5,812,815,820,822,822,819.5,819,821,820.5])
    for s in(-1,1):
        l=loft(X,Y,R,h,rows,s*c,w,(a+b)/2,(b-a)/2,2.3); l=norm(l,h)
        # hem slightly tilted (front higher)
        pl=R-(912+(Y-770)*.07)
        l=smax(l,pl,2.2)
        l=np.maximum(l,602-R)
        o=l if o is None else np.minimum(o,l)
    f=smin(hip,o,1+8*np.clip((R-650)/25,0,1)); f=gaussian_filter(f,.8)
    for s in(-1,1):
        l=loft(X,Y,R,h,rows,s*c,np.array(w)-3.4,(a+b)/2,(b-a)/2-3.4,2.3)
        f=smax(f,-np.maximum(l,884-R).astype(F),1.2)
    f=np.maximum(f,578-R)
    return f.astype(F),org,h
if __name__=='__main__':
    import time
    for n in sys.argv[1:]:
        t=time.time(); f,o,h=globals()[n](); f=gaussian_filter(f,.5); v,k=mesh(f,o,h); np.savez(n+'_raw.npz',v=v,t=k); np.savez(n+'_sdf.npz',f=f,o=o,h=h); print(n,v.shape,v.min(0),v.max(0),time.time()-t)
