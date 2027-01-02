#include <math.h>
#include <stdlib.h>
// z-buffer: v (nv,3) em pixels x,y,profundidade (maior=perto). grava indice e baricentricas
void rast(const double*v,const int*f,int nf,int W,int H,double*z,int*id,double*bc){
 for(int k=0;k<nf;k++){const double*a=v+3*f[3*k],*b=v+3*f[3*k+1],*c=v+3*f[3*k+2];
  double D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabs(D)<1e-12)continue;
  int x0=fmax(0,ceil(fmin(a[0],fmin(b[0],c[0]))-.5)),x1=fmin(W-1,floor(fmax(a[0],fmax(b[0],c[0]))-.5));
  int y0=fmax(0,ceil(fmin(a[1],fmin(b[1],c[1]))-.5)),y1=fmin(H-1,floor(fmax(a[1],fmax(b[1],c[1]))-.5));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double px=x+.5,py=y+.5;
   double u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D,w=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D,t=1-u-w;
   if(u<-1e-9||w<-1e-9||t<-1e-9)continue;double d=t*a[2]+u*b[2]+w*c[2];int i=y*W+x;
   if(d>z[i]){z[i]=d;id[i]=k;bc[3*i]=t;bc[3*i+1]=u;bc[3*i+2]=w;}}}}
