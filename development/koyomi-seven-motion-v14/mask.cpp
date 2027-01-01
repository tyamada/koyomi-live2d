#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void filltri(double *v,int *t,int n,unsigned char* mask){
 for(int i=0;i<n;++i,t+=3){
  auto a=v+2*t[0],b=v+2*t[1],c=v+2*t[2];
  double x=a[0],y=a[1],u=b[0]-x,w=b[1]-y,r=c[0]-x,s=c[1]-y,d=u*s-w*r;
  if(d<=0)continue;
  int x0=max(0,int(ceil(min({x,b[0],c[0]})))),x1=min(361,int(floor(max({x,b[0],c[0]}))));
  int y0=max(0,int(ceil(min({y,b[1],c[1]})))),y1=min(542,int(floor(max({y,b[1],c[1]}))));
  for(int j=y0;j<=y1;++j)for(int k=x0;k<=x1;++k){
   double m=(k-x)*s-(j-y)*r,l=(j-y)*u-(k-x)*w;
   if(m>=0&&l>=0&&m+l<=d)mask[j*362+k]=1;
  }
 }
}
