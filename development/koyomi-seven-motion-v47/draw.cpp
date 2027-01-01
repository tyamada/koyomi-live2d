#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
extern "C" void draw(unsigned char* img,int w,int h,double *p,int *t,int *parts,int n,int*colors){
 vector<float> depth(w*h,-1e6);
 for(int l=0;l<n;l++){
 double *a=p+t[l*3]*3,*b=p+t[l*3+1]*3,*c=p+t[l*3+2]*3;
 double x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],u=c[0]-a[0],v=c[1]-a[1],q=c[2]-a[2];
 double X=y*q-z*v,Y=z*u-x*q,Z=x*v-y*u;if(Z<1e-8)continue;
 double L=.62+.43*max(0.,(.78*Z-.43*X-.46*Y)/sqrt(X*X+Y*Y+Z*Z));
 int col=colors[parts[l]],r=min(255.,L*(col>>16)),g=min(255.,L*((col>>8)&255)),bl=min(255.,L*(col&255));
 int right=min(w-1,int(ceil(max({a[0],b[0],c[0]})))),bottom=min(h-1,int(ceil(max({a[1],b[1],c[1]}))));
 for(int j=max(0,int(min({a[1],b[1],c[1]})));j<=bottom;j++)
 for(int i=max(0,int(min({a[0],b[0],c[0]})));i<=right;i++){
 double A=((i-a[0])*v-(j-a[1])*u)/Z,B=((j-a[1])*x-(i-a[0])*y)/Z;
 if(A<0||B<0||A+B>1)continue;
 int k=j*w+i;double d=a[2]+A*z+B*q;
 if(d>depth[k]){depth[k]=d;img[3*k]=r;img[3*k+1]=g;img[3*k+2]=bl;}
 }}
 for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){
 int k=j*w+i;if(depth[k]<-1e5)continue;
 if(depth[k]-min({depth[k+1],depth[k-1],depth[k+w],depth[k-w]})>9)
 for(int m=0;m<3;m++)img[3*k+m]*=.56;
 }
}
